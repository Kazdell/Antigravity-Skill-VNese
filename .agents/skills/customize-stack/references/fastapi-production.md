# FastAPI Production Rules (Preset Reference)

> Nạp file này từ [`/customize-stack`](../SKILL.md) khi dự án sử dụng **FastAPI + SQLAlchemy 2.0 Async + Pydantic v2 + Alembic** (chắt lọc từ `17tayyy/fastapi-production-rules`, tổng quát hóa để áp dụng mọi dự án production).

---

## 1. Toolchain & Cấu Trúc Thư Mục

- **Stack khuyến nghị**: Python 3.12+/3.13+, `uv` (commit `uv.lock`), `ruff` (lint + format với các tập luật `E W F I N UP B S T20 FAST ASYNC DTZ SIM C4 PT PTH PERF RUF TID`), type-checker (`ty` hoặc `mypy --strict`), `pytest`.
- **Verification 1 lần ở cuối**: `uv run ruff check . && uv run pytest -k "<scoped_test>" -q`.
- **Cấu trúc theo domain (vertical slices)**:
  ```text
  app/
  ├── main.py          # create_app(): factory, lifespan, pure-ASGI middleware, handlers, routers
  ├── api.py           # api_router = APIRouter(prefix="/api/v1")
  ├── core/            # config (Settings), db/, http/ (exceptions, pagination, responses), logging/, security/
  ├── health/          # /health/live, /health/ready (ngoài /api/v1)
  └── <domain>/        # router.py (HTTP only), service.py (no FastAPI imports), model.py, schemas.py, tasks.py
  migrations/          # Alembic
  tests/               # phản chiếu cấu trúc app/
  ```
- **Chống Over-Engineering**: Dùng hàm `async` thuần, gọi SQLAlchemy trực tiếp, inject qua `Annotated` dependencies. Không dựng lớp Repository thừa bọc trên ORM, không abstract base service/CRUD generic khi chưa có nhu cầu lặp lại >= 3 lần.

---

## 2. Kiến Trúc Tầng, Transaction & Dependency Injection

1. **Router $\rightarrow$ Service $\rightarrow$ Model**:
   - `router.py` chỉ khai báo HTTP input, gọi **đúng 1 hàm service**, và bọc typed response.
   - `service.py` chứa toàn bộ nghiệp vụ và **tuyệt đối không import** `fastapi`, `starlette`, `HTTPException`, `Request`, hay `Depends` (để tái sử dụng cho worker/CLI/test).
2. **1 Transaction cho mỗi Use Case**:
   - Hàm service cấp ngoài sở hữu transaction và gọi `await db.commit()` **đúng 1 lần ở cuối**; helper nội bộ chỉ `add()` / `flush()`.
   - Đẩy job nền hoặc gửi email **SAU `commit()`**. Không gọi HTTP ra ngoài trong khi đang giữ row lock.
3. **Dependencies với `Annotated`**:
   - Khai báo mỗi dependency 1 lần dạng type alias (`DbSession = Annotated[AsyncSession, Depends(get_db)]`, `CurrentUser`, `CurrentAdmin`, `HttpClient`). Cấm viết `x: T = Depends(...)` hoặc dùng `...` làm default.
   - Đặt `prefix`, `tags` và guard chung trên `APIRouter(...)` thay vì đặt trong `include_router()`.
4. **Domain Exceptions & 1 Error Shape**:
   - Service ném subclass của `AppError` (`NotFoundError` 404, `UnauthorizedError` 401, `ForbiddenError` 403, `ConflictError` 409, `InvalidInputError` 422, `RateLimitError` 429, `ServiceUnavailableError` 503).
   - Global handler gom mọi lỗi về 1 khuôn duy nhất (kèm `request_id`, không echo giá trị `input` trong lỗi validation để tránh lộ mật khẩu, không rò SQL/stack trace).

---

## 3. Pydantic v2, Pagination & Multi-Tenancy

1. **3 Schema tách biệt (`XCreate`, `XUpdate`, `XRead`)**:
   - Input kế thừa `ConfigDict(extra="forbid", str_strip_whitespace=True)` — mọi `str` có `max_length`, mọi số có biên; **cấm** đưa trường server sở hữu (`id`, `organization_id`, `role`, `created_by`) vào input schema (chống Mass Assignment).
   - Output kế thừa `ConfigDict(from_attributes=True)` — luôn khai báo return type trên endpoint; **cấm** trả ORM object, raw `dict`, hay các trường bí mật (`password_hash`, `token_hash`).
   - `PATCH` dùng `model_dump(exclude_unset=True)`; tiền tệ dùng `Decimal` hoặc integer cents; `DELETE` trả `204` với `None`.
2. **Pagination Ổn Định**:
   - Mọi list endpoint đều phân trang, giới hạn cứng `limit` (`le=100`), và luôn `ORDER BY` kèm tie-breaker duy nhất (VD: `created_at.desc(), id.desc()`). Bảng lớn dùng cursor/keyset pagination; sort/filter chỉ qua allowlist `StrEnum`.
3. **Multi-Tenancy & Chống IDOR**:
   - Mọi truy vấn dữ liệu thuộc tenant (read/update/delete/count/join) **bắt buộc lọc theo `organization_id`** lấy từ user đã xác thực (cấm dùng `db.get(Model, id)` không scope).
   - Tài nguyên thuộc tenant khác trả **`404`**, không trả `403` (tránh lộ sự tồn tại). Cache key, đường dẫn file và `UniqueConstraint` đều gắn `organization_id`.

---

## 4. SQLAlchemy 2.0 Async, Integrity & Migrations

- **Async Session bắt buộc**: `async_sessionmaker(engine, expire_on_commit=False, autoflush=False)` (tránh `MissingGreenlet` sau commit), engine bật `pool_pre_ping=True` + `statement_timeout`.
- **Chặn N+1 tại gốc**: Mọi relationship khai báo `lazy="raise"` và tải tường minh bằng `selectinload` (collection) hoặc `joinedload` (many-to-one).
- **Timestamp & Naming**: `Base` định nghĩa `naming_convention` chuẩn cho constraint và map `Mapped[datetime]` sang `TIMESTAMPTZ`; luôn dùng `datetime.now(UTC)`, cấm `utcnow()`.
- **DB đảm bảo toàn vẹn**:
  - Chống race condition bằng `UniqueConstraint` + bắt `IntegrityError` (không check-then-insert).
  - Cập nhật số dư/counter bằng atomic guarded `UPDATE ... WHERE credits >= cost` (không read-modify-write trần), dùng `with_for_update()` hoặc `version_id_col` (optimistic locking $\rightarrow$ 409) khi cần.
- **Alembic Migrations**: Luôn đọc lại migration autogenerate (tránh đổi tên thành drop+add); cấm sửa migration đã chạy; chạy migration như bước deploy độc lập (không chạy khi app startup); tuân thủ *Expand $\rightarrow$ Migrate $\rightarrow$ Contract* và dùng `CREATE INDEX CONCURRENTLY` cho bảng lớn.

---

## 5. Bảo Mật, Async, Streaming, Background Worker & Testing

- **Config & App Factory**: `Settings(BaseSettings)` dùng `SecretStr` không default cho bí mật; dùng `lifespan` (cấm `@app.on_event`) để quản lý shared `httpx.AsyncClient` / Redis / `engine.dispose()`; middleware viết dạng **pure ASGI** (cấm `BaseHTTPMiddleware` vì phá `contextvars` và streaming).
- **Auth & HTTP Security**:
  - Mật khẩu hash Argon2 (`pwdlib`, chạy trong `asyncio.to_thread`), chống user enumeration bằng dummy hash timing.
  - Access JWT (PyJWT, TTL ngắn ~15 phút, pin rõ `algorithms=[...]`, chỉ nhận qua `Authorization: Bearer`); luôn xác thực trạng thái `is_active` và role từ DB.
  - Refresh token dạng opaque hash SHA-256 + rotation theo `family_id` (tái sử dụng token đã thu hồi $\rightarrow$ thu hồi cả family), lưu cookie `HttpOnly; Secure; SameSite=Strict`.
  - Rate limit lưu trên **Redis** (không dùng in-memory khi chạy multi-worker); không kết hợp `allow_origins=["*"]` với credentials; kiểm tra SSRF (`https` + IP public + no redirects) cho URL người dùng gửi; validate upload bằng **magic bytes + extension + đọc tối đa `MAX + 1` bytes** và lưu theo key ngẫu nhiên `org_id/uuid`.
- **Async & Streaming**:
  - Trong `async def`, cấm gọi blocking I/O (`requests`, `time.sleep`, đọc file đồng bộ) — bọc `asyncio.to_thread`; dùng 1 `httpx.AsyncClient` dùng chung có timeout; **cấm** chia sẻ cùng 1 `AsyncSession` giữa nhiều coroutine trong `asyncio.gather`/`TaskGroup`; cấm fire-and-forget `asyncio.create_task` trong request.
  - Dùng async worker chuyên dụng (như ArdiQ/broker async, idempotent qua `task_id`, truyền primitive/UUID string, luôn đặt `timeout`, dùng transactional outbox cho sự kiện không được mất).
  - SSE dùng native streaming của FastAPI (`EventSourceResponse` / `yield` thay vì tự nối chuỗi `data: ...`); `commit()` giải phóng kết nối DB trước khi mở stream dài; dọn dẹp khi client ngắt bằng `anyio.CancelScope(shield=True)`.
- **Structured Logging & Health**: Dùng `structlog` (`domain.action` + key-value, cấm f-string/print/log PII hoặc body); tách `/health/live` (không phụ thuộc ngoài) và `/health/ready` (kiểm tra DB/Redis, trả 503 khi lỗi).
- **Testing**: Chạy trên **Postgres/Redis thật (testcontainers)** với rollback savepoint cho từng test (cấm thay bằng SQLite); test mọi endpoint đủ `happy path`, `401`, `403`, **`404` cross-tenant**, `422` (kể cả unknown fields), `409`; viết architecture test chặn service import FastAPI và chặn route quên auth dependency.

---

## 6. FastAPI Gotchas Hay Dính

1. **Thứ tự route**: Khai báo `/items/export` trước `/items/{item_id}` (nếu không `"export"` bị parse thành ID $\rightarrow$ 422).
2. **Runtime annotations**: Không đặt kiểu dùng trong chữ ký endpoint/dependency bên trong `if TYPE_CHECKING:`.
3. **List query params**: Phải khai báo `tags: Annotated[list[str], Query()]` (nếu thiếu `Query()`, FastAPI đọc từ body).
4. **Trailing slash**: Khai báo thống nhất không có `/` cuối (dùng `""` trong router có prefix) để tránh redirect `307`.
5. **Decorator rate-limit trên `yield` endpoint**: Không dùng decorator `slowapi` trên streaming endpoint — dùng dependency rate-limit thay thế.
