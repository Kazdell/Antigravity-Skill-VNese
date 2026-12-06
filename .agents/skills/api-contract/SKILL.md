---
name: api-contract
description: "[generate | validate | sync-docs] Quản trị hợp đồng REST: OpenAPI 3.1, TS types, bắt spec drift & breaking."
---

# /api-contract — REST API Contract Generator, Validator & Doc Builder

| Chế độ | Quyền sửa | Khi dùng |
|---|---|---|
| `generate` | Tạo/sửa spec/contract | Thiết kế endpoint mới hoặc chốt `#1 Boundary Contract` -> `openapi.yaml` / `docs/api-contract.md` + TS DTOs. |
| `validate` *(mặc định)* | **100% Read-Only** | Kiểm PR/CI, spec drift, breaking changes -> báo `PASS/FAIL` theo `file:dòng`. |
| `sync-docs` | Chỉ sửa docs/spec | Sinh/đồng bộ API Reference khớp 100% routes/schemas thật. |

*(Ranh giới: REST/GraphQL strategy -> `api-design-principles` / `api-patterns`; cắt Mock->Http FE -> `fullstack-api-bridge`; README -> `document`; security/diff toàn repo -> `audit`.)*

## 1. `generate` — OpenAPI 3.1 & TS DTOs
- Kế thừa prefix (`/api/v1/...`), wrapper, auth & pagination sẵn có của dự án.
- **URL & Status**: Danh từ số nhiều `kebab-case`, phi-CRUD dùng `POST /orders/{id}/approve`. Status: `200`, `201` (+`Location`/`IdResponse`), `202`, `204`, `400`/`422`, `401`, `403`, `404`, `409`, `429`.
- **Error (RFC 7807 / Envelope)**: `type`/`code`, `title`/`message`, `status`, `requestId`/`correlationId`, `errors[]`; cấm leak stack trace/SQL/secret.
- **Boundary Types**: ID `string` (UUID/opaque); tiền tệ `string` decimal hoặc minor units (`BigDecimal`/`Decimal`, cấm `float`); `date` (`yyyy-MM-dd`) vs `date-time` (ISO-8601 UTC); pagination có `limit <= 100`, stable sort tie-breaker; Request schema cấm chứa server-controlled fields (`id`, `ownerId`, `tenantId`, `role`, `createdAt`).

## 2. `validate` — Read-Only (4 Trục)
- **Breaking (`[BREAKING]` chặn merge trừ khi tăng `/v2`)**: Xóa endpoint, đổi method/path param; thêm `required` vào Request; xóa Response field hay đổi kiểu; thu hẹp input `enum` / mở rộng output `enum` thiếu fallback; đổi `200`/`201`/`204`, shape lỗi/envelope/pagination; tăng scope auth khiến caller cũ fail.
- **Drift (`[DRIFT]`)**: Đọc trực tiếp Controller/Router/DTO -> bắt route thiếu, sai `camelCase`/`snake_case`, sai `nullable`/`required`, sai status thực tế (`401/403/404/409/422`).
- **Hygiene (`[LINT]`)**: Khai báo `security`, chuỗi có `maxLength`, list có `maxItems`/paging, ẩn trường nhạy cảm, `Idempotency-Key` cho thao tác tiền/tạo quan trọng.
- **Offline CLI (nếu repo có sẵn)**: Chạy read-only `spectral lint` / `oasdiff breaking` / `redocly lint` / `schemathesis` và trích output thật.
- **Báo cáo**: Header `PASS|FAIL` + counts + bảng `Mức độ | Phân loại | Endpoint/Schema | file:dòng | Mô tả & Khắc phục`.

## 3. `sync-docs` — Zero-Guessing Từ Code Thật
- Truy vết chuỗi `Prefix -> Auth Guard -> Rate Limit -> Handler -> Request DTO -> Service Errors -> Response`.
- Gom theo Domain/Tag (Method+Path, Auth/Roles, Headers, Params, Body ràng buộc, Response 2xx/4xx/5xx thật). Gateway/proxy ngoài repo không thấy trong code ghi `[External / Unverified in repo]`.
