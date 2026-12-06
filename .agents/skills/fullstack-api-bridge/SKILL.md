---
name: fullstack-api-bridge
description: "Khớp nối hợp đồng REST BE-FE (wrapper, pagination, ErrorCode, file) & cắt MockApi -> HttpApi không chạm UI."
---

# /fullstack-api-bridge — Fullstack BE ↔ FE Contract & Cutover

## 1. Contract Checklist 5 Điểm (Đối chiếu Controller/DTO hoặc `api-contract`)
1. **Envelope**: Xác minh response bọc `{ code, message, correlationId, data, timestamp }` hay trần -> bóc 1 lần tại `core/http` interceptor/helper.
2. **Pagination & Sort**: Index `0` hay `1`, tên params (`page`/`size`/`sort`) & key kết quả (`items`/`totalElements`) -> chuẩn hóa adapter 1 lần, sort khớp whitelist BE.
3. **Write Ops**: Trả `IdResponse` hay full DTO -> nếu ID-only, FE tự reload/`GET /{id}`.
4. **File Transfer**: Upload trả `fileId` (Zero-Trust Storage, cấm lưu raw URL); download trả Presigned URL hoặc Binary Stream (`responseType: 'blob'` + filename từ `Content-Disposition`).
5. **Error Contract**: HTTP status (`400/403/404/409/422`) & body (`errorCode`, `message`, `fieldErrors`, `correlationId`) -> phân định lỗi global toast vs inline form.

## 2. Boundary Type Mapping
- `UUID`/ID dùng `string`; tiền tệ (`BigDecimal`/`Decimal`) cẩn thận giới hạn `2^53 - 1` của JS `number`, thống nhất format/rounding.
- `LocalDate` dùng `yyyy-MM-dd` (tránh `Date` local lệch ngày); `OffsetDateTime`/`Instant` dùng ISO-8601 có offset/`Z`.
- Khớp đúng Enum case (`UPPER_SNAKE` vs `camelCase`) và phân biệt `null` / `undefined` / `""`.

## 3. Zero-Touch Cutover (`MockApi` -> `HttpApi`)
1. Giữ nguyên `Component -> Facade -> Abstract XxxApi -> XxxMockApi | XxxHttpApi`; mapper đặt trong `http/`, **0 dòng sửa Component/Facade**, cấm import từ `mock/`.
2. **Anti Double-Toast**: Request tự bắt `errorCode` inline bắt buộc gắn cờ tắt global toast (VD: `context: silentHttpErrors([400, 409, 422])`).
3. Đổi binding tại **1 file duy nhất** (`api.providers.ts`), kiểm base URL trong `environment*.ts`, và verify Request/Response/Error qua Network hoặc contract test.
