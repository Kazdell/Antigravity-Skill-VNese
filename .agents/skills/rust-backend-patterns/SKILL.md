---
name: rust-backend-patterns
description: >-
  Thiết kế và xây dựng Backend API production bằng Rust với Axum (+ Tower),
  Actix-web 4, SQLx / SeaORM, OpenAPI (utoipa) và cầu nối chuẩn hóa sang
  Web Frontend JavaScript/TypeScript (Vite/React, Next.js, Angular). Kích hoạt
  khi viết REST/SSE API bằng Rust, cấu hình middleware, truy vấn DB, xử lý lỗi
  HTTP hoặc tích hợp Rust BE với FE JS/TS.
---

# Rust Backend Patterns (Axum, Actix-web & JS/TS Web Bridge)

Bộ chuẩn thực chiến xây dựng dịch vụ Backend bằng Rust và kết nối an toàn kiểu với Frontend Web (Vite/React, Next.js, Angular).

> **Quan hệ với các skill khác**:
> - Concurrency nền tảng (Tokio runtime, `JoinSet`, channels, `CancellationToken`, `TaskTracker`, `spawn_blocking`): xem [`rust-async-patterns`](../rust-async-patterns/SKILL.md).
> - Cấu hình bộ quy tắc dự án Rust (Clippy lints, workspace layout, production checklist): xem [`customize-stack/references/rust-production.md`](../customize-stack/references/rust-production.md).
> - Hợp đồng Fullstack FE $\leftrightarrow$ BE (pagination, anti double-toast, zero-touch cutover): xem [`fullstack-api-bridge`](../fullstack-api-bridge/SKILL.md).

---

## 1. Ma Trận Chọn Nhanh Stack

| Thành phần | Lựa chọn mặc định (Khuyến nghị) | Phương án thay thế | Khi nào đổi |
|---|---|---|---|
| **Web Framework** | **Axum (0.7 / 0.8) + Tower** | **Actix-web 4** | Chọn **Axum** khi muốn hệ sinh thái Tower middleware, future `Send` tự nhiên, API tối giản, test bằng `oneshot`. Chọn **Actix-web** khi cần thread-per-core throughput tối đa hoặc team đã quen `web::Data` / `actix-web`. |
| **Database Layer** | **SQLx (0.8)** | **SeaORM** / **Diesel** | **SQLx** viết SQL thuần, async, kiểm tra cú pháp SQL & kiểu dữ liệu lúc biên dịch (`query_as!`) — nhẹ, không ma thuật ẩn. Chọn **SeaORM** nếu dự án cần ORM/ActiveRecord và query builder động nhiều. |
| **OpenAPI & Type-Sharing** | **`utoipa`** (`utoipa-axum` / `utoipa-actix-web`) | **`ts-rs`** / **`aide`** | Dùng `utoipa` sinh OpenAPI 3.1 $\rightarrow$ tự sinh TS client cho Vite/React/Next/Angular (`openapi-typescript` hoặc `orval`). |
| **Error Handling** | **`thiserror`** (Domain/HTTP Error) | `anyhow` (chỉ ở `main`/CLI/worker) | Mọi lỗi tầng API map về **1 JSON Error Envelope duy nhất** qua `IntoResponse` (Axum) hoặc `ResponseError` (Actix-web). |
| **Web Frontend** | **Vite + React (TS)** | **Next.js** / **Angular** | **Vite + React**: SPA/Dashboard nội bộ, deploy tĩnh tách rời Rust API. **Next.js**: cần SSR/SEO. **Angular**: hệ thống Enterprise form lớn, bảng biểu dày đặc. |

---

## 2. Nguyên Tắc Cốt Lõi (Áp Dụng Mọi Framework)

1. **Tách Tầng Gọn (Handler $\rightarrow$ Service $\rightarrow$ Repository/Query)**:
   - Handler chỉ trích xuất request (Path/Query/Json/Auth), validate tại biên, gọi đúng 1 hàm Service và map `Result<T, AppError>` thành HTTP response.
   - Tầng Service **không phụ thuộc** kiểu HTTP của Axum hay Actix-web (`HeaderMap`, `HttpRequest`, `Json`, `IntoResponse`) để tái sử dụng cho worker/CLI/unit test.
2. **Cấm `unwrap()` / `expect()` trong Code Nghiệp Vụ**:
   - Mọi lỗi phát sinh đi qua `?` và chuyển thành `AppError`. Không để một request lỗi làm panic cả worker thread.
3. **Không Block Tokio Event Loop**:
   - Hash mật khẩu (`argon2`), nén file, xử lý ảnh/PDF hoặc gọi thư viện đồng bộ **bắt buộc** bọc trong `tokio::task::spawn_blocking`.
4. **An Toàn Biên Rust (`serde`) $\leftrightarrow$ JavaScript**:
   - DTO dùng `#[serde(rename_all = "camelCase")]`.
   - `i64` / `u64` (Snowflake ID) và `rust_decimal::Decimal` (tiền tệ) **phải serialize thành chuỗi (`string`)** qua JSON để không mất chính xác với giới hạn `Number.MAX_SAFE_INTEGER` ($2^{53}-1$) của JavaScript.
5. **100% SQL Tham Số Hóa & Kiểm Soát Pool**:
   - Dùng `sqlx::query_as!` hoặc bind parameters (`$1`, `$2`), cấu hình `max_connections` + `acquire_timeout`, và viết câu truy vấn phân trang ổn định (`ORDER BY created_at DESC, id DESC`).

---

## 3. Tài Liệu Chuyên Sâu (Đọc Theo Nhiệm Vụ)

| Tài liệu | Nội dung chính | Khi nào đọc |
|---|---|---|
| [`references/axum-tower-patterns.md`](./references/axum-tower-patterns.md) | Router (lưu ý `0.7` vs `0.8` path param), `State` + `FromRef`, `ValidatedJson`, `IntoResponse`, Tower middleware, `utoipa`, SSE, `oneshot` test | Xây dựng hoặc sửa backend dùng **Axum + Tower** |
| [`references/actix-web-patterns.md`](./references/actix-web-patterns.md) | `App::new`, `web::Data` (tránh double `Arc`), `ResponseError`, `from_fn` middleware, `PayloadConfig`, `utoipa-actix-web`, `init_service` test | Xây dựng hoặc sửa backend dùng **Actix-web 4** |
| [`references/data-sqlx-patterns.md`](./references/data-sqlx-patterns.md) | Giải thích SQLx vs ORM, `PgPool`, `query_as!`, migration `sqlx-cli`, transaction, chống N+1, `Decimal`, `spawn_blocking`, `#[sqlx::test]` | Làm việc với Database (**SQLx / Postgres**) & Auth hash |
| [`references/rust-js-bridge.md`](./references/rust-js-bridge.md) | Đồng bộ OpenAPI $\rightarrow$ TS (`utoipa` + `openapi-typescript`/`ts-rs`), bẫy `serde` (`i64`/`Decimal`/`Enum`/`PATCH null`), CORS/Cookies, Proxy cho Vite/Next/Angular | Tích hợp **Rust BE $\leftrightarrow$ JS/TS Web FE** |

---

## 4. Lệnh Kiểm Chứng Nhanh

- Kiểm tra biên dịch & lint khắt khe (1 lần sau khi sửa cụm file):
  ```powershell
  cargo clippy --all-targets -- -D warnings -W clippy::unwrap_used -W clippy::expect_used
  ```
- Chạy test có chọn lọc:
  ```powershell
  cargo test <test_name_filter> -- --nocapture
  ```
