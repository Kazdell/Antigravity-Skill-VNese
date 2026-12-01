---
name: api-contract
description: >-
  Quản trị vòng đời hợp đồng REST API khép kín gồm 3 chế độ: generate (sinh
  OpenAPI 3.1, RFC 7807 error shape và TypeScript types từ yêu cầu/code),
  validate (cổng Read-Only bắt spec drift, breaking changes và schema mismatch),
  và sync-docs (parse routes/middleware/schemas thật để sinh API reference khớp
  100% mã nguồn).
---

# /api-contract — REST API Contract Generator, Validator & Doc Builder

Quy trình hợp nhất quản lý **Single Source of Truth** cho hợp đồng API, ngăn lệch spec giữa Backend, Frontend và tài liệu.

---

## 1. Chọn Đúng Chế Độ Trước Khi Hành Động

| Chế độ | Quyền sửa file | Khi nào dùng | Đầu ra chuẩn |
| --- | --- | --- | --- |
| **`generate`** | Được tạo/sửa file spec/contract | Thiết kế mới endpoint hoặc chốt hợp đồng `#1 Boundary Contract` trước khi code song song BE + FE. | `openapi.yaml` (OpenAPI 3.1) hoặc `docs/api-contract.md` + TypeScript DTO interfaces. |
| **`validate`** *(Mặc định khi review)* | **100% READ-ONLY** | Kiểm định PR/CI, kiểm tra spec drift giữa OpenAPI và code thật, hoặc bắt breaking changes giữa 2 phiên bản API. | Báo cáo `PASS` / `FAIL` kèm bảng `Breaking / Drift / Lint` theo `file:dòng` (không sửa source code). |
| **`sync-docs`** | Chỉ sửa file docs/spec | Dự án đã có routes/controllers thật và cần sinh hoặc đồng bộ lại API reference docs khớp 100% code. | OpenAPI spec / API Reference Markdown có đủ auth, headers, query/body, status codes, ví dụ thật. |

> **Phân ranh giới rõ với các skill liên quan:**
> - Cần quyết định phong cách kiến trúc (REST vs GraphQL vs tRPC, versioning strategy) → [../api-design-principles/SKILL.md](../api-design-principles/SKILL.md) & [../api-patterns/SKILL.md](../api-patterns/SKILL.md).
> - Cần cắt chuyển FE từ `MockApi` sang `HttpApi` không chạm UI, chống double-toast → [../fullstack-api-bridge/SKILL.md](../fullstack-api-bridge/SKILL.md).
> - Cần viết README/doc comments tổng quát → [../document/SKILL.md](../document/SKILL.md).
> - Cần quét OWASP / review diff toàn repo → [../audit/SKILL.md](../audit/SKILL.md).

---

## 2. Chế Độ `generate` — Sinh Hợp Đồng REST & OpenAPI 3.1

1. **Thu thập ngữ cảnh thật**: Đọc route/DTO hiện có (nếu mở rộng API sẵn có) để kế thừa đúng prefix (`/api/v1/...`), envelope wrapper, auth scheme và định dạng phân trang của dự án.
2. **Quy chuẩn REST bất biến**:
   - **URL**: danh từ số nhiều, `kebab-case` (`/api/v1/order-items/{itemId}`); hành động phi-CRUD đặt dạng sub-resource verb (`POST /api/v1/orders/{orderId}/approve`).
   - **Status Codes**: `200` (GET/PUT/PATCH), `201` (POST create + `Location` hoặc `IdResponse`), `202` (async job), `204` (DELETE, không có body), `400`/`422` (validation), `401` (unauthenticated), `403` (forbidden), `404` (not found / cross-tenant), `409` (conflict/duplicate/idempotency mismatch), `429` (rate limit).
   - **Chuẩn Lỗi Thống Nhất (RFC 7807 Problem Details hoặc Envelope dự án)**: Luôn khai báo rõ `type`/`code`, `title`/`message`, `status`, `requestId`/`correlationId`, và `errors[]` (field-level validation); **cấm** rò rỉ stack trace, SQL hay giá trị bí mật trong payload lỗi.
   - **Kiểu Dữ Liệu Biên An Toàn**:
     - ID định danh: `string` (`uuid` / opaque ID), không giả định integer tự tăng nếu dùng UUID.
     - Tiền tệ / tài chính: `string` decimal hoặc integer minor units (khớp `BigDecimal`/`Decimal`), **cấm** `float` nhị phân.
     - Thời gian: phân biệt rõ `date` (`yyyy-MM-dd`) vs `date-time` (ISO-8601 có múi giờ/UTC).
     - Pagination: bắt buộc có `limit` trần cứng (`le=100`), thứ tự sắp xếp ổn định (unique tie-breaker), và metadata rõ ràng (`items`/`data`, `total` hoặc `nextCursor`).
     - Mass-Assignment Guard: Request schema **tuyệt đối không** chứa trường do server kiểm soát (`id`, `ownerId`, `tenantId`, `role`, `createdAt`).
3. **Xuất đồng bộ 2 mặt (khi làm Fullstack)**:
   - Xuất khối OpenAPI 3.1 (hoặc bảng endpoint chuẩn trong `docs/api-contract.md`) kèm TypeScript Request/Response interfaces tương ứng để FE dùng trực tiếp.

---

## 3. Chế Độ `validate` — Cổng Kiểm Định Contract & Breaking Changes (Read-Only)

Kiểm tra tuần tự 4 trục và **không sửa mã nguồn**:

### Trục A — Breaking Change Detection (So sánh `old spec` vs `new spec` hoặc `git diff`)
Đánh dấu **`[BREAKING]`** (chặn merge nếu chưa tăng major version `/v2`) khi phát hiện:
- Xóa endpoint, đổi HTTP method hoặc đổi path parameter.
- Thêm field `required` mới vào Request Body / Query / Header.
- Xóa field khỏi Response Body hoặc đổi kiểu dữ liệu (`string` $\leftrightarrow$ `number`, object $\leftrightarrow$ array).
- Thu hẹp giá trị `enum` đầu vào hoặc mở rộng giá trị `enum` đầu ra mà client không xử lý fallback.
- Đổi status code thành công (`200` $\leftrightarrow$ `201`/`204`), đổi shape lỗi hoặc đổi envelope/pagination key.
- Thay đổi yêu cầu xác thực/scope làm từ chối caller hợp lệ cũ.

### Trục B — Spec Drift (Đối chiếu OpenAPI Spec vs Code Thật)
- Đọc trực tiếp Controller/Router, Request DTO, Response DTO và Validator trong repo.
- Bắt mọi lệch pha: route tồn tại trong code nhưng thiếu trong spec (hoặc ngược lại), sai tên trường (`camelCase` vs `snake_case`), sai `nullable`/`required`, sai HTTP status trả về thực tế, thiếu `401/403/404/409/422` mà code thực sự ném ra.

### Trục C — Schema & Security Hygiene
- Mọi endpoint không công khai đều khai báo `security` scheme (Bearer/API Key/OAuth2).
- Mọi chuỗi đầu vào có `maxLength`, mọi danh sách có `maxItems`/phân trang, không trả trường nhạy cảm (`passwordHash`, `secret`, `tokenHash`) trong Response schema.
- Các thao tác ghi không idempotent có hỗ trợ `Idempotency-Key` (khi thuộc luồng tiền/tạo tài nguyên quan trọng).

### Trục D — Tích hợp công cụ Offline (nếu dự án có sẵn)
- Nếu repo có CLI contract tools, chạy lệnh read-only sẵn có (VD: `spectral lint`, `oasdiff breaking`, `redocly lint`, `schemathesis` trên staging/mock) và trích dẫn trực tiếp output thực tế; không tự cài công cụ nặng trái phép.

### Khuôn Xuất Báo Cáo `validate`
```markdown
## API Contract Validation Report — [PASS | FAIL]
- Scope: `<spec_path>` vs `<code_or_base_ref>`
- Breaking Changes: `<count>` | Spec Drifts: `<count>` | Lint/Hygiene Warnings: `<count>`

| Mức độ | Phân loại | Endpoint / Schema | Vị trí (`file:dòng`) | Mô tả lệch & Cách khắc phục |
| --- | --- | --- | --- | --- |
| 🔴 `[BREAKING]` | Response field removed | `GET /api/v1/orders` | `OrderDto.java:42` | ... |
| 🟠 `[DRIFT]` | Status code mismatch | `POST /api/v1/users` | `openapi.yaml:118` | ... |
| 🟡 `[LINT]` | Missing `maxLength` | `CreateUserRequest.name` | `schemas.py:19` | ... |
```

---

## 4. Chế Độ `sync-docs` — Trích Xuất & Đồng Bộ API Docs Từ Mã Nguồn Thật

1. **Quét trực tiếp nguồn sự thật (0% suy diễn)**:
   - Xác định bảng định tuyến (Spring `@RestController`, FastAPI `APIRouter`, Express/NestJS/Fastify routers, Go/Gin/Chi, .NET Controllers, Rust Axum/Actix).
   - Truy vết đủ chuỗi: `Prefix/Mount -> Middleware/Auth Guard -> Rate Limit -> Route Handler -> Request Validator/DTO -> Service Errors -> Response Serializer`.
2. **Tổng hợp tài liệu chuẩn**:
   - Gom nhóm theo Domain/Tag, ghi rõ: Method + Full Path, Auth & Required Roles/Scopes, Headers, Path/Query Params, Request Body (kèm kiểu + ràng buộc min/max/enum), Response ví dụ thật (2xx + các 4xx/5xx mà handler/global exception handler thực sự phát sinh).
3. **Đánh dấu vùng chưa xác định**:
   - Nếu middleware/gateway ngoài repo (API Gateway, Nginx, Auth Proxy) xử lý một phần header/rate-limit mà không thấy trong mã nguồn, ghi rõ `[External / Unverified in repo]` thay vì bịa.
