---
name: fullstack-api-bridge
description: >-
  Khớp nối hợp đồng tích hợp Fullstack giữa Backend REST API và Frontend
  (Response wrapper, Pagination, IdResponse, File Transfer, ErrorCode, ánh xạ kiểu
  biên và chuyển đổi MockApi sang HttpApi không chạm UI, chống double-toast).
---

# /fullstack-api-bridge — Fullstack BE ↔ FE Contract & Cutover Bridge

Quy trình chuẩn để đồng bộ hợp đồng API giữa Backend và Frontend, đặc biệt khi chuyển màn hình từ `MockApi` sang `HttpApi` thật hoặc khi chạy Native Swarm phát triển BE + FE song song.

---

## 1. Ma Trận Đối Chiếu Hợp Đồng 5 Điểm (Contract Checklist)

Trước khi viết code `HttpApi` ở FE (hoặc trước khi chốt `#1 Boundary Contract` trong Swarm), đối chiếu trực tiếp Controller/DTO thật hoặc OpenAPI spec của Backend ở đủ 5 điểm sau *(dùng [../api-contract/SKILL.md](../api-contract/SKILL.md) khi cần sinh OpenAPI 3.1 / TypeScript DTO mới hoặc kiểm định breaking changes / spec drift)*:

| Hạng mục | Điều cần xác minh ở Backend | Ánh xạ chuẩn ở Frontend |
| --- | --- | --- |
| **1. Envelope / Wrapper** | Response bọc dạng `{ code, message, correlationId, data, timestamp }` hay trả payload trần? | Interceptor/Http helper bóc `data` thống nhất ở tầng `core/http`, không bóc thủ công lặp lại ở từng Feature API. |
| **2. Pagination & Sort** | Index trang bắt đầu từ **`0` hay `1`**? Tên tham số (`page`/`pageNo`, `size`/`elementPerPage`, `sort`) và cấu trúc trả về (`items`/`elementList`, `totalElements`, `totalPages`)? | Chuẩn hóa adapter phân trang 1 lần giữa UI paginator (thường 1-based hoặc offset) và API query; whitelist tên cột sort khớp BE. |
| **3. Write Operations** | `POST`/`PUT`/`DELETE`/action trả về **ID-only (`IdResponse { id, createdAt, updatedAt }`)** hay full DTO? | Nếu BE chỉ trả `IdResponse`, FE reload resource / gọi `GET /{id}` khi cần chi tiết mới — không giả định response chứa đủ mọi field. |
| **4. File Upload / Download** | Upload trả về `fileId` (Zero-Trust Storage) hay URL? Download trả **Presigned URL** hay **Binary Stream** (`Content-Disposition`, `Blob`)? | Chỉ lưu/gửi `fileId` giữa FE và BE (cấm lưu raw storage URL vào DB); dùng `responseType: 'blob'` và đọc filename từ header khi stream. |
| **5. Error Contract** | Lỗi nghiệp vụ trả HTTP status nào (`400`/`403`/`404`/`409`/`422`) và body gì (`errorCode`, `message`, `fieldErrors`, `correlationId`)? | Phân định rõ lỗi nào để Global Interceptor tự hiện toast, lỗi nào cần bắt cục bộ để hiển thị inline trên form/dialog. |

---

## 2. Ánh Xạ Kiểu Dữ Liệu Biên Nhạy Cảm (Boundary Type Mapping)

Kiểm tra kỹ các kiểu dễ gây lệch ngầm giữa BE và FE:
- **`UUID` / ID định danh**: Truyền dạng `string` bất biến; không ép thành `number`.
- **Tiền tệ & Số thập phân chính xác (`BigDecimal` / `Decimal`)**: Cẩn trọng giới hạn chính xác `2^53 - 1` của JavaScript `number`; luôn thống nhất format chuỗi/số ở JSON, quy tắc làm tròn và pipe/formatter hiển thị locale thống nhất (tránh tự format rải rác).
- **Ngày (`LocalDate`) vs Thời điểm (`OffsetDateTime` / `Instant`)**:
  - Ngày không có giờ: truyền chuỗi chuẩn ISO `yyyy-MM-dd` (tránh chuyển qua `Date` local gây lệch ±1 ngày theo múi giờ).
  - Thời điểm có giờ: truyền ISO-8601 có offset/UTC (`2026-11-30T09:00:00+07:00` hoặc `...Z`).
- **Enum & Nullable Fields**: Khớp chính xác giá trị chuỗi Enum (UPPER_SNAKE vs camelCase) và phân biệt rõ `null` vs `undefined` vs `""` khi gửi query filter hoặc payload cập nhật.

---

## 3. Chiến Lược Cắt Chuyển Không Chạm UI (Zero-Touch Cutover)

1. **Giữ bất biến tầng trừu tượng**:
   - Duy trì luồng `Component -> Facade -> Abstract XxxApi -> XxxMockApi | XxxHttpApi`.
   - File `*.http-api.ts` triển khai đúng chữ ký của `abstract XxxApi` (chỉ đặt mapper chuyển đổi DTO BE $\leftrightarrow$ ViewModel FE bên trong `http/`), bảo đảm **0 dòng thay đổi ở Component và Facade**.
   - Tuyệt đối không import từ thư mục `mock/` sang `http/`, `facade`, hay `pages/`.
2. **Chống Double-Toast (Bắt buộc)**:
   - Khi ứng dụng có Global HTTP Exception Interceptor tự động hiện toast lỗi, mọi request cần tự bắt `errorCode` để hiện thông báo inline hoặc xử lý tùy biến **bắt buộc** gắn ngữ cảnh tắt toast mặc định (VD: `context: silentHttpErrors([400, 409, 422])`).
   - Không để cùng 1 lỗi HTTP vừa bật toast toàn cục vừa bật toast/alert cục bộ.
3. **Chuyển đổi tại 1 điểm duy nhất**:
   - Đổi binding từ `XxxMockApi` sang `XxxHttpApi` tại đúng 1 file đăng ký trung tâm (VD: `api.providers.ts`), kiểm tra base URL trong `environment*.ts`.
4. **Kiểm chứng sau cắt chuyển**:
   - Chạy linter/typecheck của FE (theo quy định dự án) và đối chiếu từng payload thực tế (Request Params, Request Body, Response JSON, Error Path) qua Network tab hoặc API contract test.
