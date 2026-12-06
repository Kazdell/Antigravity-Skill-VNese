# Cầu Nối Rust Backend $\leftrightarrow$ Web JavaScript / TypeScript

> Áp dụng khi kết hợp **Rust (Axum / Actix-web)** ở Backend với **Vite + React**, **Next.js** hoặc **Angular** ở Frontend.

---

## 1. Chọn Kiến Trúc Frontend Phù Hợp Với Rust API

| Stack Web FE | Khi nào phù hợp nhất | Cách ghép nối với Rust BE |
|---|---|---|
| **Vite + React (TS)** | Dashboard, SaaS app, Admin portal, Web app không cần SEO nặng | React build tĩnh (`dist/`), chạy dev qua `vite.config.ts` proxy `/api` $\rightarrow$ Rust port; production phục vụ qua Nginx/CDN hoặc nhúng vào Rust (`rust-embed` / `ServeDir`). |
| **Next.js (App Router)** | Landing + Web app cần SSR/SEO tốt | Next.js gọi Rust API từ Server Components / Route Handlers (nội bộ) hoặc client `fetch`; tách domain `api.domain.com` hoặc reverse proxy `/api/*` $\rightarrow$ Rust. |
| **Angular 19–21 (Signals)** | Hệ thống Enterprise nhiều form, bảng phức tạp, phân quyền chặt | Dùng `proxy.conf.json` khi dev; giữ bất biến tầng `Facade -> Abstract Api -> HttpApi` (xem [`fullstack-api-bridge`](../../fullstack-api-bridge/SKILL.md)). |

---

## 2. Đồng Bộ Hợp Đồng & Sinh TypeScript Tự Động (Zero Drift)

Không chép tay `interface UserDto` ở JS/TS dễ lệch với struct Rust. Có 2 cách chuẩn:

### Cách A: OpenAPI 3.1 (`utoipa`) $\rightarrow$ TypeScript SDK / Types *(Khuyên dùng)*
1. Rust annotate struct/handler bằng `utoipa::ToSchema` & `#[utoipa::path(...)]`, export endpoint `/api-docs/openapi.json` (chỉ bật ở dev hoặc internal).
2. Ở thư mục Web FE, chạy 1 lệnh mỗi khi BE đổi DTO:
   ```powershell
   npx openapi-typescript http://127.0.0.1:8080/api-docs/openapi.json -o src/shared/api/schema.d.ts
   ```
   *(Hoặc dùng `orval` để tự sinh luôn hàm `fetch` / TanStack Query hooks / Angular HttpClient services).*

### Cách B: Export Struct Trực Tiếp (`ts-rs`)
- Dùng cho dự án monorepo nhỏ chưa muốn dựng OpenAPI: gắn `#[derive(TS)] #[ts(export)]` trên DTO Rust để `cargo test` tự xuất file `.ts` sang thư mục `frontend/src/types/`.

---

## 3. 5 Bẫy Serialization `serde` $\leftrightarrow$ JavaScript Phải Chặn Từ Đầu

1. **Bẫy `Number.MAX_SAFE_INTEGER` ($2^{53}-1$) với `i64`/`u64` và `Decimal`**:
   - JavaScript chỉ biểu diễn chính xác số nguyên tới `9,007,199,254,740,991`. Nếu Rust trả ID `i64` (Snowflake ID) hay tiền tệ `Decimal` dạng JSON number, JS sẽ làm tròn sai số ở chữ số cuối!
   - **Quy tắc**: Dùng `Uuid` (string) cho ID hoặc gắn `serde_with::DisplayFromStr` cho `i64`/`u64`; bật feature `serde-with-str` cho `rust_decimal::Decimal` để luôn truyền dạng chuỗi `"125000.50"`.
2. **Naming Convention (`camelCase` vs `snake_case`)**:
   - Mọi Request/Response DTO ở biên API gắn `#[serde(rename_all = "camelCase")]` (khớp chuẩn JS/TS) và `#[serde(deny_unknown_fields)]` cho input nhạy cảm để phát hiện sai tên field sớm.
3. **Enum Representation**:
   - Mặc định `serde` serialize enum có payload dạng `{"Active": {"since": "..."}}` (externally tagged), rất khó viết type-guard ở TypeScript.
   - **Quy tắc**:
     - Enum đơn giản: `#[serde(rename_all = "SCREAMING_SNAKE_CASE")]`.
     - Enum có dữ liệu (sum type): `#[serde(tag = "type", content = "payload", rename_all = "camelCase")]` $\rightarrow$ khớp 100% Discriminated Union trong TypeScript!
4. **`PATCH` Phân Biệt "Không Gửi" (`undefined`) vs "Xóa Thành `null`"** :
   - Dùng `Option<Option<T>>` kết hợp `serde_with::rust::double_option`:
     - Field vắng mặt trong JSON $\rightarrow$ `None` (giữ nguyên giá trị DB).
     - Field là `null` trong JSON $\rightarrow$ `Some(None)` (set cột DB về `NULL`).
     - Field có giá trị $\rightarrow$ `Some(Some(val))`.
5. **Datetime & Timezone**:
   - Dùng `chrono::DateTime<Utc>` hoặc `time::OffsetDateTime` (chuỗi ISO-8601 `...Z`) cho thời điểm; dùng `chrono::NaiveDate` (`"2026-12-05"`) cho ngày sinh/ngày chứng từ (tránh FE parse qua `new Date()` gây lệch $\pm 1$ ngày theo múi giờ).

---

## 4. CORS, Auth & Dev Proxy (Không Lỗi Trình Duyệt)

1. **CORS An Toàn**:
   - Nếu FE dùng cookie (`credentials: 'include'`) hoặc `Authorization` header: **Cấm** cấu hình `Allow-Origin: *` đi kèm `allow_credentials(true)` (trình duyệt sẽ chặn ngay). Phải khai báo rõ origin allowlist (`http://localhost:5173`, `https://app.example.com`) từ biến môi trường.
2. **Dev Proxy Khuyên Dùng (Tránh Hẳn CORS Khi Local Dev)**:
   - **Vite (`vite.config.ts`)**:
     ```ts
     server: {
       proxy: {
         '/api': { target: 'http://127.0.0.1:8080', changeOrigin: true },
       },
     }
     ```
   - **Angular (`proxy.conf.json`)**: map `"/api": { "target": "http://127.0.0.1:8080", "secure": false }`.
   - **Next.js (`next.config.ts`)**: `rewrites` `/api/v1/:path*` $\rightarrow$ `http://127.0.0.1:8080/api/v1/:path*`.
3. **Auth Strategy**:
   - **SPA tách rời / Enterprise**: `HttpOnly; Secure; SameSite=Lax` (hoặc `Strict`) cookie cho Refresh Token (chống XSS đọc token) + Access JWT ngắn hạn (10–15 phút) trong memory hoặc cookie + bảo vệ CSRF khi dùng cookie cho state-changing requests.
4. **Streaming / SSE (ví dụ Chat AI, Tiến Trình Job)**:
   - Axum `axum::response::Sse` (hoặc Actix-web stream) trả `Content-Type: text/event-stream`; nếu gọi `POST` cần streaming từ JS, dùng `@microsoft/fetch-event-source` hoặc `fetch()` đọc `response.body.getReader()` thay vì `EventSource` (vốn chỉ hỗ trợ `GET`).
