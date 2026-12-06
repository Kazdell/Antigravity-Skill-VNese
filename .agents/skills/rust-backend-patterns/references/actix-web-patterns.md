# Actix-web 4 Production Patterns

> Hướng dẫn thực chiến cho **Actix-web 4.x**: mô hình thread-per-core, `web::Data`, `ResponseError`, middleware `from_fn`, cấu hình an toàn và kiểm thử `init_service`.

---

## 1. Kiến Trúc & Bẫy `web::Data<T>` vs `HttpServer`

1. **Thread-per-core (`HttpServer::new` closure)**:
   - Closure truyền vào `HttpServer::new(move || App::new()...)` chạy **mỗi worker thread một lần** (mặc định bằng số CPU cores).
   - Mọi resource dùng chung giữa các worker (`PgPool`, `reqwest::Client`, `AppConfig`, `RedisPool`) **phải khởi tạo bên ngoài closure**, bọc trong `web::Data::new(...)`, rồi `.clone()` đưa vào bên trong closure.
2. **Tránh Double `Arc`**:
   - `web::Data<T>` bản thân nó đã là `Arc<T>`. Không viết `web::Data::new(Arc::new(state))` — viết `web::Data::new(state)` rồi lấy `state: web::Data<AppState>` trong handler.
3. **Chia nhóm route sạch với `web::scope` và `ServiceConfig`**:

```rust
use actix_web::{web, HttpServer, App};

pub fn configure_routes(cfg: &mut web::ServiceConfig) {
    cfg.service(
        web::scope("/api/v1")
            .configure(users_routes)
            .configure(orders_routes),
    );
}

fn users_routes(cfg: &mut web::ServiceConfig) {
    cfg.service(
        web::scope("/users")
            .route("", web::get().to(list_users).post(create_user))
            .route("/{id}", web::get().to(get_user).delete(delete_user)),
    );
}
```

---

## 2. Xử Lý Lỗi Chuẩn (`impl ResponseError`)

Actix-web tự động chuyển mọi `Result<impl Responder, AppError>` thành HTTP response khi `AppError` implement `actix_web::ResponseError`:

```rust
use actix_web::{http::StatusCode, HttpResponse, ResponseError};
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
    #[error("Validation failed: {0}")]
    Validation(String),
    #[error("Database error")]
    Database(#[from] sqlx::Error),
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ErrorEnvelope {
    code: &'static str,
    message: String,
}

impl ResponseError for AppError {
    fn status_code(&self) -> StatusCode {
        match self {
            Self::NotFound => StatusCode::NOT_FOUND,
            Self::Unauthorized => StatusCode::UNAUTHORIZED,
            Self::Forbidden => StatusCode::FORBIDDEN,
            Self::Conflict(_) => StatusCode::CONFLICT,
            Self::Validation(_) => StatusCode::UNPROCESSABLE_ENTITY,
            Self::Database(err) => {
                if let Some(db_err) = err.as_database_error() {
                    if db_err.code().as_deref() == Some("23505") {
                        return StatusCode::CONFLICT;
                    }
                }
                StatusCode::INTERNAL_SERVER_ERROR
            }
        }
    }

    fn error_response(&self) -> HttpResponse {
        let status = self.status_code();
        let (code, message) = match self {
            Self::Database(err) if status == StatusCode::INTERNAL_SERVER_ERROR => {
                tracing::error!(error = ?err, "Unhandled database error");
                ("INTERNAL_ERROR", "Internal server error".to_string())
            }
            Self::Database(_) => ("DUPLICATE_RESOURCE", "Resource already exists".to_string()),
            Self::NotFound => ("NOT_FOUND", self.to_string()),
            Self::Unauthorized => ("UNAUTHORIZED", self.to_string()),
            Self::Forbidden => ("FORBIDDEN", self.to_string()),
            Self::Conflict(msg) => ("CONFLICT", msg.clone()),
            Self::Validation(msg) => ("VALIDATION_ERROR", msg.clone()),
        };
        HttpResponse::build(status).json(ErrorEnvelope { code, message })
    }
}
```

---

## 3. Extractor Validation, Payload Limit & Custom JSON Error

Mặc định Actix-web trả lỗi `text/plain` khi `web::Json` parse thất bại — cần override `JsonConfig::error_handler` để JS/TS frontend luôn nhận **1 khuôn JSON thống nhất**:

```rust
use actix_web::{error, web, HttpResponse};

pub fn json_config() -> web::JsonConfig {
    web::JsonConfig::default()
        .limit(1024 * 1024) // 1 MiB max JSON body (anti-OOM)
        .error_handler(|err, _req| {
            let msg = err.to_string();
            let resp = HttpResponse::BadRequest().json(serde_json::json!({
                "code": "INVALID_JSON",
                "message": msg
            }));
            error::InternalError::from_response(err, resp).into()
        })
}
```

---

## 4. Middleware Hiện Đại (`actix_web::middleware::from_fn`)

Thay vì viết boilerplate `Service` + `Transform` dài dòng, Actix-web 4.5+ hỗ trợ `from_fn` gọn nhẹ giống Axum:

```rust
use actix_web::{
    body::MessageBody,
    dev::{ServiceRequest, ServiceResponse},
    middleware::Next,
    Error, HttpMessage,
};

pub async fn require_auth(
    req: ServiceRequest,
    next: Next<impl MessageBody>,
) -> Result<ServiceResponse<impl MessageBody>, Error> {
    let token = req
        .headers()
        .get("Authorization")
        .and_then(|v| v.to_str().ok())
        .and_then(|s| s.strip_prefix("Bearer "));

    let claims = verify_jwt(token).map_err(|_| AppError::Unauthorized)?;
    req.extensions_mut().insert(claims);
    next.call(req).await
}
```

- **Thứ tự `.wrap(...)` trong Actix-web**: Giống Axum, `.wrap(A).wrap(B)` chạy `B` trước rồi mới vào `A`. Đặt `Logger` / `TracingLogger` và `Cors` ở `.wrap(...)` ngoài cùng (cuối chuỗi khai báo).

---

## 5. Graceful Shutdown & Testing (`init_service`)

- **Shutdown**:
  ```rust
  HttpServer::new(move || App::new().app_data(data.clone()).configure(configure_routes))
      .shutdown_timeout(15) // wait up to 15s for in-flight requests
      .bind(("0.0.0.0", port))?
      .run()
      .await
  ```
- **Testing HTTP Handler**:

```rust
use actix_web::{http::StatusCode, test, web, App};

#[actix_web::test]
async fn test_health_endpoint() {
    let app = test::init_service(
        App::new().route("/health/live", web::get().to(|| async { "ok" })),
    )
    .await;

    let req = test::TestRequest::get().uri("/health/live").to_request();
    let resp = test::call_service(&app, req).await;
    assert_eq!(resp.status(), StatusCode::OK);
}
```

> **Lưu ý Actix-web**: Handler trong Actix-web có thể giữ kiểu `!Send` (VD `Rc`), nhưng nếu bạn `tokio::spawn` tác vụ nền bên trong handler thì future spawn ra **vẫn phải là `Send + 'static`**. Ngoài ra dùng `actix_web::web::block` hoặc `tokio::task::spawn_blocking` khi chạy tác vụ CPU/blocking I/O.
