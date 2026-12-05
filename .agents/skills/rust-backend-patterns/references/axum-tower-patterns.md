# Axum + Tower Production Patterns

> Hướng dẫn thực chiến cho **Axum 0.7 / 0.8** kết hợp hệ sinh thái **Tower / Tower-HTTP**.

---

## 1. Lưu Ý Phiên Bản Axum 0.7 vs 0.8 (Rất Hay Nhầm)

| Điểm khác biệt | Axum 0.7 | Axum 0.8 (Mới nhất) |
|---|---|---|
| **Path parameter** | `"/users/:id"` và `"/files/*path"` | `"/users/{id}"` và `"/files/{*path}"` |
| **Async trait** | Dùng `#[async_trait]` cho `FromRequest` / `FromRequestParts` | Hỗ trợ native RPITIT (bỏ `#[async_trait]` trên custom extractor) |
| **Optional extractor** | Trả `Option<T>` | Trả `Option<T>` với `OptionalFromRequestParts` |

> **Luôn kiểm tra `Cargo.toml` trước khi viết route**: Nếu thấy `axum = "0.8"` mà viết `/:id` sẽ panic lúc khởi động router!

---

## 2. Cấu Trúc State & Tách Sub-State (`FromRef`)

Tránh truyền nguyên một `AppState` khổng lồ vào mọi module nếu không cần thiết; dùng `FromRef` để handler chỉ nhận đúng phần mình cần:

```rust
use axum::extract::FromRef;
use sqlx::PgPool;
use std::sync::Arc;

#[derive(Clone)]
pub struct AppState {
    pub db: PgPool, // PgPool already wraps Arc internally; do NOT wrap Arc<PgPool>
    pub config: Arc<AppConfig>,
    pub http: reqwest::Client, // reqwest::Client also uses Arc internally
}

impl FromRef<AppState> for PgPool {
    fn from_ref(state: &AppState) -> Self {
        state.db.clone()
    }
}

impl FromRef<AppState> for Arc<AppConfig> {
    fn from_ref(state: &AppState) -> Self {
        Arc::clone(&state.config)
    }
}
```

---

## 3. Thứ Tự Extractor & Custom `ValidatedJson<T>`

1. **Quy tắc vàng**: Extractor tiêu thụ request body (`Json`, `Bytes`, `String`, `Multipart`) **chỉ được có tối đa 1 cái** và **bắt buộc đứng cuối cùng** trong danh sách tham số handler.
2. **Custom Extractor kết hợp Validation (`validator`)**:

```rust
use axum::{
    extract::{rejection::JsonRejection, FromRequest, Request},
    Json,
};
use serde::de::DeserializeOwned;
use validator::Validate;

pub struct ValidatedJson<T>(pub T);

impl<S, T> FromRequest<S> for ValidatedJson<T>
where
    S: Send + Sync,
    T: DeserializeOwned + Validate,
    Json<T>: FromRequest<S, Rejection = JsonRejection>,
{
    type Rejection = AppError;

    async fn from_request(req: Request, state: &S) -> Result<Self, Self::Rejection> {
        let Json(value) = Json::<T>::from_request(req, state)
            .await
            .map_err(|err| AppError::BadRequest(err.body_text()))?;

        value.validate().map_err(AppError::Validation)?;
        Ok(Self(value))
    }
}
```

---

## 4. Chuẩn Hóa Lỗi Qua `IntoResponse` (`AppError`)

Tuyệt đối không trả raw `sqlx::Error` hay chuỗi lỗi nội bộ ra HTTP response; log chi tiết ở server kèm `request_id` và trả JSON đồng nhất cho FE:

```rust
use axum::{
    http::StatusCode,
    response::{IntoResponse, Response},
    Json,
};
use serde::Serialize;
use thiserror::Error;

#[derive(Debug, Error)]
pub enum AppError {
    #[error("Resource not found")]
    NotFound,
    #[error("Unauthorized")]
    Unauthorized,
    #[error("Forbidden")]
    Forbidden,
    #[error("Conflict: {0}")]
    Conflict(String),
    #[error("Bad request: {0}")]
    BadRequest(String),
    #[error("Validation failed")]
    Validation(#[from] validator::ValidationErrors),
    #[error("Database error")]
    Database(#[from] sqlx::Error),
    #[error("Internal error")]
    Internal(#[source] anyhow::Error),
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ErrorEnvelope {
    code: &'static str,
    message: String,
}

impl IntoResponse for AppError {
    fn into_response(self) -> Response {
        let (status, code, message) = match &self {
            Self::NotFound => (StatusCode::NOT_FOUND, "NOT_FOUND", self.to_string()),
            Self::Unauthorized => (StatusCode::UNAUTHORIZED, "UNAUTHORIZED", self.to_string()),
            Self::Forbidden => (StatusCode::FORBIDDEN, "FORBIDDEN", self.to_string()),
            Self::Conflict(msg) => (StatusCode::CONFLICT, "CONFLICT", msg.clone()),
            Self::BadRequest(msg) => (StatusCode::BAD_REQUEST, "BAD_REQUEST", msg.clone()),
            Self::Validation(errs) => (
                StatusCode::UNPROCESSABLE_ENTITY,
                "VALIDATION_ERROR",
                errs.to_string(),
            ),
            Self::Database(err) => {
                // Map unique violation (23505) to 409; hide internal DB details
                if let Some(db_err) = err.as_database_error() {
                    if db_err.code().as_deref() == Some("23505") {
                        return (
                            StatusCode::CONFLICT,
                            Json(ErrorEnvelope {
                                code: "DUPLICATE_RESOURCE",
                                message: "Resource already exists".to_string(),
                            }),
                        )
                            .into_response();
                    }
                }
                tracing::error!(error = ?err, "Unhandled database error");
                (
                    StatusCode::INTERNAL_SERVER_ERROR,
                    "INTERNAL_ERROR",
                    "Internal server error".to_string(),
                )
            }
            Self::Internal(err) => {
                tracing::error!(error = ?err, "Unhandled internal error");
                (
                    StatusCode::INTERNAL_SERVER_ERROR,
                    "INTERNAL_ERROR",
                    "Internal server error".to_string(),
                )
            }
        };

        (status, Json(ErrorEnvelope { code, message })).into_response()
    }
}
```

---

## 5. Tower Middleware Stack & Thứ Tự Layer

Trong Axum/Tower, `.layer(...)` bọc theo thứ tự **ngoài vào trong từ dưới lên trên** (hoặc dùng `tower::ServiceBuilder` để đọc **từ trên xuống dưới** — khuyến nghị dùng `ServiceBuilder`):

```rust
use axum::{routing::get, Router};
use std::time::Duration;
use tower::ServiceBuilder;
use tower_http::{
    cors::CorsLayer,
    limit::RequestBodyLimitLayer,
    request_id::{MakeRequestUuid, PropagateRequestIdLayer, SetRequestIdLayer},
    timeout::TimeoutLayer,
    trace::TraceLayer,
};

pub fn build_router(state: AppState, cors: CorsLayer) -> Router {
    let middleware_stack = ServiceBuilder::new()
        .layer(SetRequestIdLayer::x_request_id(MakeRequestUuid))
        .layer(TraceLayer::new_for_http())
        .layer(PropagateRequestIdLayer::x_request_id())
        .layer(TimeoutLayer::new(Duration::from_secs(30)))
        .layer(RequestBodyLimitLayer::new(2 * 1024 * 1024)) // 2 MiB default cap
        .layer(cors);

    Router::new()
        .route("/health/live", get(|| async { "ok" }))
        .nest("/api/v1", api_routes(state.clone()))
        .layer(middleware_stack)
        .with_state(state)
}
```

- **Auth Middleware với State**: Dùng `axum::middleware::from_fn_with_state(state, require_auth)` và chèn `CurrentUser` vào `req.extensions_mut().insert(user)` hoặc tạo `impl FromRequestParts<AppState> for CurrentUser` (cách `FromRequestParts` giúp handler không chạy middleware ở route public và vẫn clean).

---

## 6. Graceful Shutdown & Integration Test Không Cần Port

```rust
pub async fn serve(listener: tokio::net::TcpListener, app: Router) -> std::io::Result<()> {
    axum::serve(listener, app)
        .with_graceful_shutdown(shutdown_signal())
        .await
}

async fn shutdown_signal() {
    let ctrl_c = async {
        let _ = tokio::signal::ctrl_c().await;
    };
    #[cfg(unix)]
    let terminate = async {
        if let Ok(mut sig) = tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate()) {
            sig.recv().await;
        }
    };
    #[cfg(not(unix))]
    let terminate = std::future::pending::<()>();

    tokio::select! {
        _ = ctrl_c => {},
        _ = terminate => {},
    }
}
```

- **Testing không cần mở socket TCP thật**: Dùng `tower::ServiceExt::oneshot`:

```rust
use axum::{body::Body, http::{Request, StatusCode}};
use tower::ServiceExt;

#[tokio::test]
async fn health_live_returns_ok() {
    let app = build_test_router().await;
    let res = app
        .oneshot(Request::builder().uri("/health/live").body(Body::empty()).unwrap_or_default())
        .await
        .expect("oneshot failed");
    assert_eq!(res.status(), StatusCode::OK);
}
```
*(Trong test có thể dùng `.expect(...)` có thông điệp rõ ràng; trong code nghiệp vụ thì tuyệt đối không).*
