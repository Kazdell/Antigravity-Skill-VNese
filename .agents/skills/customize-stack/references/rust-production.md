# Rust Production Rules (Preset Reference)

> Nạp file này từ [`/customize-stack`](../SKILL.md) khi dự án sử dụng **Rust Backend (Axum / Actix-web + SQLx / Tokio)**. Kết hợp cùng [`rust-backend-patterns`](../../rust-backend-patterns/SKILL.md) và [`rust-async-patterns`](../../rust-async-patterns/SKILL.md).

---

## 1. Toolchain, Workspace & Clippy Lints Bắt Buộc

- **Toolchain**: Rust stable mới nhất (`rust-toolchain.toml`), commit `Cargo.lock` đối với binary/service (không commit `Cargo.lock` chỉ áp dụng cho library crate).
- **Verification 1 lần ở cuối**:
  ```powershell
  cargo clippy --workspace --all-targets -- -D warnings -W clippy::unwrap_used -W clippy::expect_used -W clippy::panic
  cargo test <scoped_filter> -- --nocapture
  ```
- **Cấu hình `[workspace.lints]` trong `Cargo.toml` gốc**:
  ```toml
  [workspace.lints.rust]
  unsafe_code = "forbid"

  [workspace.lints.clippy]
  unwrap_used = "deny"
  expect_used = "deny"
  panic = "deny"
  todo = "warn"
  dbg_macro = "warn"
  ```
  *(Trong `#[cfg(test)]` hoặc `tests/` có thể cho phép `#[allow(clippy::unwrap_used)]` nếu thật cần, nhưng ưu tiên `.expect("context")` trong test).*
- **Kiến trúc thư mục theo Feature (Vertical Slices)**:
  ```text
  crates/ (hoặc src/)
  ├── main.rs            # Nạp config, init tracing, PgPool, chạy server + graceful shutdown
  ├── config.rs          # Typed AppConfig (envy / figment / dotenvy), SecretString (secrecy)
  ├── error.rs           # AppError (thiserror) -> IntoResponse / ResponseError
  ├── db/                # PgPool setup, health check query
  ├── middleware/        # Auth extractor/guard, request_id, rate limit
  └── features/
      └── <domain>/
          ├── mod.rs
          ├── routes.rs  # HTTP handlers mỏng (extractor -> 1 service call -> Json)
          ├── dto.rs     # Request/Response DTOs (serde camelCase, validator, utoipa)
          ├── service.rs # Nghiệp vụ thuần (KHÔNG import axum/actix_web HTTP types)
          └── repo.rs    # SQLx queries / transactions
  migrations/            # sqlx-cli migrations (bất biến sau khi đã chạy)
  tests/                 # Integration tests (#[sqlx::test], oneshot / init_service)
  ```

---

## 2. Clean Code, Ownership & Zero-Cost Discipline

1. **Mượn trước, Clone sau**: Tham số hàm ưu tiên `&str`, `&[T]`, `Uuid` (Copy) thay vì `String` hoặc `.clone()` vô tội vạ. Chỉ `Arc` cho shared state thực sự.
2. **Newtype Pattern cho ID & Dữ liệu Nhạy Cảm**:
   - Dùng `struct UserId(Uuid);` khi hệ thống có nhiều loại ID dễ truyền nhầm tham số.
   - Dùng crate `secrecy` (`SecretString`) cho password, JWT secret, API keys và **cấm derive `Debug` thô** trên struct chứa bí mật (hoặc implement `Debug` ẩn giá trị `[REDACTED]`).
3. **Không `unwrap()` / `expect()` / `indexing arr[i]` Mù**:
   - Dùng `.get(i)` thay cho `arr[i]`; dùng `?`, `.ok_or(AppError::...)`, hoặc `match` triệt để.
4. **Injectable Clock & Deterministic IDs**:
   - Trong domain/service cần test thời gian, truyền `now: DateTime<Utc>` hoặc trait `Clock` thay vì gọi `Utc::now()` rải rác. UUID dùng `Uuid::now_v7()` (tối ưu B-Tree index Postgres hơn v4 ngẫu nhiên).

---

## 3. Async, Concurrency & Performance Traps

1. **Cấm Blocking Trong Async Runtime**:
   - Cấm `std::thread::sleep`, `std::fs::*`, `reqwest::blocking`, hash mật khẩu (`argon2`/`bcrypt`), nén ZIP hoặc xử lý ảnh trực tiếp trên Tokio worker $\rightarrow$ bọc `tokio::task::spawn_blocking`.
2. **Không Giữ Lock Qua `.await`**:
   - Tuyệt đối không giữ `std::sync::MutexGuard` qua `.await` (làm block thread/deadlock). Nếu dữ liệu chỉ đọc-ghi đồng bộ nhanh trong memory, dùng `std::sync::Mutex` / `parking_lot::Mutex` trong block `{ ... }` ngắn rồi `drop` trước `.await` — không cần `tokio::sync::Mutex`.
   - Chỉ dùng `tokio::sync::Mutex` khi bắt buộc phải giữ lock xuyên qua I/O `.await`.
3. **Bounded Concurrency & Backpressure**:
   - Dùng `mpsc::channel(cap)` (luôn có giới hạn `cap`, cấm `unbounded_channel` cho traffic người dùng) và `Semaphore` / `buffer_unordered(limit)` khi gọi dịch vụ ngoài.
   - Mọi outbound HTTP client (`reqwest::Client`) **bắt buộc** dùng chung 1 instance (không tạo `Client::new()` trong handler) và đặt `.timeout(...)` + `.connect_timeout(...)`.
4. **Graceful Shutdown Chuẩn**:
   - Kết hợp `CancellationToken` + `tokio_util::task::TaskTracker` để chờ background tasks hoàn tất sạch sẽ trước khi thoát process (không dùng `sleep(5s)` đoán mò).

---

## 4. Security, Database & API Contract

- **Boundary Validation**: Validate ngay ở DTO đầu vào (`validator` crate: độ dài chuỗi, email, khoảng số, enum) + giới hạn kích thước body (`RequestBodyLimitLayer` / `PayloadConfig`).
- **SQLx & Multi-tenancy**: 100% dùng `sqlx::query!` / `query_as!` hoặc query builder có bind parameter; mọi truy vấn tenant đều lọc `organization_id` lấy từ `CurrentUser` (trả `404` khi không khớp tenant).
- **Money & Precision**: Dùng `rust_decimal::Decimal` (`NUMERIC(19,4)`) và serialize thành `string` khi trả JSON sang JavaScript.
- **Structured Logging (`tracing`)**:
  - Dùng `tracing::{info, warn, error}` với structured fields (`tracing::info!(user_id = %user.id, "order.created")`), hỗ trợ `tracing-subscriber` JSON formatter ở production; cấm log password, token, PII.
- **Health Endpoints**: Tách `/health/live` (luôn `200` khi process sống) và `/health/ready` (chạy `SELECT 1` trên `PgPool`, trả `503` khi DB mất kết nối).

---

## 5. Rust Backend Gotchas Hay Dính

1. **Axum 0.7 vs 0.8**: Path parameter đổi từ `/:id` (0.7) sang `/{id}` (0.8) — kiểm tra `Cargo.toml` trước khi sửa route.
2. **Axum Extractor Order**: `Json<T>` / `Multipart` / `Bytes` tiêu thụ body nên luôn phải là tham số **cuối cùng** của handler.
3. **Actix-web Double-Arc**: `web::Data<T>` đã bọc `Arc` sẵn — không bọc `web::Data<Arc<T>>`.
4. **JavaScript `2^53 - 1` Precision Loss**: `i64`/`u64`/`Decimal` gửi qua JSON dạng số sẽ bị làm tròn sai ở JS/TS — serialize sang `string`.
5. **SQLx Offline Build**: Nhớ chạy `cargo sqlx prepare --workspace` sau khi thay đổi query nếu CI/Docker build không có DB thật.
