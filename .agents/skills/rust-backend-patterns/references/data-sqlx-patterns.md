# SQLx & Data Layer Production Patterns (Rust)

> **SQLx là gì?**
> `SQLx` là thư viện truy vấn SQL **thuần async** cho Rust (không phải ORM như Entity Framework hay Prisma). Điểm mạnh nhất của SQLx là **kiểm tra cú pháp SQL, tên cột và kiểu dữ liệu ngay lúc biên dịch** (`sqlx::query!` / `sqlx::query_as!`) dựa trên DB thật hoặc `.sqlx/` offline cache — giúp bắt lỗi typo SQL trước khi code kịp chạy.
>
> *Khi nào dùng **SeaORM** thay SQLx?* Khi dự án có nhiều bảng CRUD lặp lại, cần dynamic query builder phức tạp hoặc quen tư duy ORM/Entity (SeaORM thực chất xây ngay trên nền SQLx).

---

## 1. Cấu Hình `PgPool` Chuẩn Production

```rust
use sqlx::postgres::{PgPool, PgPoolOptions};
use std::time::Duration;

pub async fn create_pg_pool(database_url: &str) -> Result<PgPool, sqlx::Error> {
    PgPoolOptions::new()
        .max_connections(20) // Tune per replica: (DB_MAX_CONNS - reserved) / num_replicas
        .min_connections(2)
        .acquire_timeout(Duration::from_secs(5))
        .idle_timeout(Duration::from_secs(600))
        .max_lifetime(Duration::from_secs(1800))
        .connect(database_url)
        .await
}
```

- **Lưu ý**: `PgPool` bên trong đã dùng `Arc` sẵn — clone rất rẻ. Không bọc thêm `Arc<PgPool>`.

---

## 2. Truy Vấn An Toàn, Projection & Phân Trang Ổn Định

- **Cấm `SELECT *` ở API list** nếu bảng có cột nhạy cảm (`password_hash`) hoặc cột JSON/BLOB lớn — luôn liệt kê cột rõ ràng vào struct projection `FromRow`.
- **Luôn có tie-breaker duy nhất** trong `ORDER BY` (VD: `created_at DESC, id DESC`) để không bị nhảy/trùng dòng khi phân trang.
- **Giới hạn `limit`** tại biên (`clamp(1, 100)`).

```rust
use chrono::{DateTime, Utc};
use rust_decimal::Decimal;
use sqlx::{FromRow, PgPool};
use uuid::Uuid;

#[derive(Debug, FromRow)]
pub struct OrderSummaryRow {
    pub id: Uuid,
    pub total_amount: Decimal,
    pub status: String,
    pub created_at: DateTime<Utc>,
}

pub async fn list_orders(
    pool: &PgPool,
    org_id: Uuid,
    limit: i64,
    offset: i64,
) -> Result<Vec<OrderSummaryRow>, sqlx::Error> {
    let safe_limit = limit.clamp(1, 100);
    let safe_offset = offset.max(0);

    sqlx::query_as!(
        OrderSummaryRow,
        r#"
        SELECT id, total_amount, status, created_at
        FROM orders
        WHERE organization_id = $1 AND deleted_at IS NULL
        ORDER BY created_at DESC, id DESC
        LIMIT $2 OFFSET $3
        "#,
        org_id,
        safe_limit,
        safe_offset
    )
    .fetch_all(pool)
    .await
}
```

> **Multi-tenancy & Chống IDOR**: Mọi câu `SELECT`/`UPDATE`/`DELETE` thuộc tenant đều lọc kèm `organization_id = $N` (trả `404` khi `rows_affected() == 0` hoặc `fetch_optional` trả `None`).

---

## 3. Transaction, Atomic Update & Chống N+1

1. **Transaction ngắn gọn (`pool.begin()`)**:
   - Chỉ mở transaction cho phần ghi DB; **tuyệt đối không gọi HTTP ra ngoài hoặc xử lý lâu** trong lúc đang giữ transaction/row lock.
   - Nếu không gọi `tx.commit().await?`, `tx` sẽ tự động rollback khi bị drop!

```rust
pub async fn debit_wallet(
    pool: &PgPool,
    wallet_id: Uuid,
    amount: Decimal,
) -> Result<(), AppError> {
    if amount <= Decimal::ZERO {
        return Err(AppError::BadRequest("Amount must be positive".into()));
    }

    let mut tx = pool.begin().await?;

    // Atomic guarded UPDATE prevents negative balance race conditions
    let updated = sqlx::query!(
        r#"
        UPDATE wallets
        SET balance = balance - $1, updated_at = NOW()
        WHERE id = $2 AND balance >= $1
        RETURNING id
        "#,
        amount,
        wallet_id
    )
    .fetch_optional(&mut *tx)
    .await?;

    if updated.is_none() {
        return Err(AppError::Conflict("Insufficient balance or wallet not found".into()));
    }

    sqlx::query!(
        "INSERT INTO wallet_ledger (id, wallet_id, delta) VALUES ($1, $2, $3)",
        Uuid::now_v7(),
        wallet_id,
        -amount
    )
    .execute(&mut *tx)
    .await?;

    tx.commit().await?;
    Ok(())
}
```

2. **Chống N+1 bằng `ANY($1)` (Postgres Array)**:
   - Không chạy `SELECT` trong vòng `for`. Gom danh sách `ids: &[Uuid]` và truy vấn 1 lần bằng `WHERE order_id = ANY($1)` rồi nhóm bằng `HashMap<Uuid, Vec<OrderItem>>`.

---

## 4. Migrations (`sqlx-cli`) & Offline Compile (`cargo sqlx prepare`)

- Cài CLI quản lý migration: `cargo install sqlx-cli --no-default-features --features rustls,postgres`.
- Tạo migration mới: `sqlx migrate add -r create_orders_table` (tạo cặp `.up.sql` & `.down.sql`).
- **Quy tắc bất biến**: Không sửa file migration đã chạy lên DB/staging; tạo migration mới.
- **Offline CI Build (không cần DB chạy khi build Docker/CI)**:
  - Chạy `cargo sqlx prepare --workspace` sau khi đổi query và commit thư mục `.sqlx/`.
  - Khi build Docker với `SQLX_OFFLINE=true`, `cargo build` vẫn kiểm tra đầy đủ kiểu dữ liệu của `query_as!` mà không cần kết nối Postgres.

---

## 5. Bảo Mật Auth (Argon2 + `spawn_blocking`) & Kiểu Tiền Tệ

- **Hash mật khẩu**: Argon2 tốn CPU ($\sim 30–100\text{ ms}$), nếu chạy thẳng trong `async fn` sẽ làm đơ cả worker thread của Tokio:

```rust
pub async fn hash_password(password: String) -> Result<String, AppError> {
    tokio::task::spawn_blocking(move || {
        use argon2::{password_hash::{rand_core::OsRng, SaltString}, Argon2, PasswordHasher};
        let salt = SaltString::generate(&mut OsRng);
        Argon2::default()
            .hash_password(password.as_bytes(), &salt)
            .map(|h| h.to_string())
            .map_err(|e| AppError::Internal(anyhow::anyhow!("Password hash error: {e}")))
    })
    .await
    .map_err(|e| AppError::Internal(e.into()))?
}
```

- **Tiền tệ & Số thập phân**: Dùng crate `rust_decimal` (feature `db-postgres`, `serde-with-str`) ánh xạ `NUMERIC(19,4)` — **cấm dùng `f64`/`f32`**.

---

## 6. Kiểm Thử Tích Hợp Với DB Thật (`#[sqlx::test]`)

Không mock SQLx bằng dữ liệu giả cho logic truy vấn phức tạp; dùng `#[sqlx::test]` (SQLx tự tạo DB cô lập, chạy migration, chạy test và dọn sạch sau khi xong):

```rust
#[sqlx::test(migrations = "./migrations")]
async fn debit_wallet_rejects_insufficient_balance(pool: PgPool) {
    // Seed row -> call debit_wallet -> assert Err(AppError::Conflict(_))
}
```
