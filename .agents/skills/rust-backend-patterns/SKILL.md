---
name: rust-backend-patterns
description: "Rust Backend production (Axum + Tower, Actix-web 4, SQLx/SeaORM, utoipa OpenAPI) & tích hợp FE TS."
---

# Rust Backend Patterns (Axum, Actix-web & JS/TS Web Bridge)

*(Xem thêm [`rust-async-patterns`](../rust-async-patterns/SKILL.md), [`customize-stack/references/rust-production.md`](../customize-stack/references/rust-production.md), [`fullstack-api-bridge`](../fullstack-api-bridge/SKILL.md)).*

## 1. Stack Mặc Định
- **Web**: Axum 0.7/0.8 + Tower (ưu tiên) hoặc Actix-web 4.
- **DB**: SQLx 0.8 (`query_as!` compile-time) hoặc SeaORM.
- **OpenAPI & Error**: `utoipa` -> `openapi-typescript`/`orval`; `thiserror` (`AppError` -> 1 JSON Error Envelope qua `IntoResponse`/`ResponseError`, `anyhow` chỉ cho `main`/CLI).

## 2. Nguyên Tắc Cốt Lõi
1. `Handler -> Service -> Repository`: Service không phụ thuộc kiểu HTTP (`HeaderMap`/`Json`/`IntoResponse`).
2. **Cấm `unwrap()`/`expect()`** trong nghiệp vụ -> dùng `?` + `AppError`.
3. **Không block Tokio**: Argon2/nén/ảnh/PDF/sync I/O bọc trong `tokio::task::spawn_blocking`.
4. **Biên `serde` ↔ JS**: `#[serde(rename_all = "camelCase")]`; `i64`/`u64` & `rust_decimal::Decimal` serialize thành **`string`** (tránh mất độ chính xác > `2^53 - 1`).
5. **SQLx & Pool**: Query tham số hóa, config `max_connections` + `acquire_timeout`, paging ổn định (`ORDER BY created_at DESC, id DESC`).

## 3. References & Lệnh Kiểm Chứng
- [axum-tower-patterns.md](./references/axum-tower-patterns.md) | [actix-web-patterns.md](./references/actix-web-patterns.md) | [data-sqlx-patterns.md](./references/data-sqlx-patterns.md) | [rust-js-bridge.md](./references/rust-js-bridge.md)
- Check cuối: `cargo clippy --all-targets -- -D warnings -W clippy::unwrap_used -W clippy::expect_used` | Test: `cargo test <filter> -- --nocapture`
