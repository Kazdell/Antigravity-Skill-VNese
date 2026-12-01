# Chuyên đề 2: Kiểm định Input Validation (Injection / File Upload) & Bảo mật Client-Side

## 1. Input Validation, Injection & Xử lý Tệp (File Handling)

### Điểm cần rà soát
- **Truy vấn dữ liệu (SQL / NoSQL / LDAP)**: Kiểm tra các tham số tìm kiếm, sắp xếp (`sort`, `orderBy`), lọc động có dùng truy vấn tham số hóa (Parameterized Query / Prepared Statement) và danh sách cột cho phép (allowlist) hay đang ghép chuỗi trực tiếp.
- **Template & XML (SSTI / XXE)**: Kiểm tra tính năng biên tập mẫu (email template, báo cáo, wiki) có chạy trong sandbox không thực thi biểu thức phía server; kiểm tra trình phân tích XML/SVG/DOCX đã tắt DTD và External Entities chưa.
- **Đường dẫn & Tải tệp lên (Path Traversal / File Upload)**:
  - Xác minh tên tệp tải lên được chuẩn hóa, đổi tên thành định danh ngẫu nhiên (UUID) và lưu ngoài thư mục thực thi web (webroot).
  - Kiểm tra xác thực đồng thời phần mở rộng (allowlist), nội dung thực tế (magic bytes / giải mã ảnh lại) và giới hạn kích thước; kiểm tra xử lý tệp nén (ZIP) chống ghi đè đường dẫn cha (Zip Slip).
  - Kiểm tra phản hồi tải xuống có gắn `Content-Disposition: attachment` và `X-Content-Type-Options: nosniff` (đặc biệt với SVG/HTML).
- **Tuần tự hóa (Deserialization)**: Rà soát các định dạng nhị phân hoặc chuỗi tuần tự hóa chấp nhận từ client có áp dụng kiểm tra kiểu nghiêm ngặt (allowlist class) hay không.

### Nguyên tắc xác minh an toàn
- Sử dụng phản hồi vô hại (ví dụ kiểm tra lỗi cú pháp/biểu thức số học đơn giản hoặc cấu hình đối chứng trên tài khoản kiểm thử) để chứng minh thiếu kiểm soát đầu vào; tuyệt đối không trích xuất dữ liệu người dùng thật hoặc sửa đổi cấu hình hệ thống.

## 2. Bảo mật Phía Trình Duyệt (Client-Side: XSS / CSRF / CORS / Open Redirect)

### Điểm cần rà soát
- **Cross-Site Scripting (Stored / Reflected / DOM)**:
  - Rà soát điểm phản xạ dữ liệu người dùng vào HTML, thuộc tính URL (`href`, `src`), ngữ cảnh JavaScript và các sink DOM không an toàn (`innerHTML`, `dangerouslySetInnerHTML`, `document.write`).
  - Áp dụng **Marker Discipline** (chuỗi ngẫu nhiên ≥ 8 ký tự, so sánh với baseline trước khi kết luận phản xạ).
  - Rà soát sự kiện `window.addEventListener("message", ...)` có kiểm tra chặt `event.origin` hay không.
- **CSRF & Chính sách Cookie**:
  - Kiểm tra các thao tác thay đổi trạng thái quan trọng (đổi email, phân quyền, giao dịch) có dùng anti-CSRF token gắn theo phiên, kiểm tra `Origin`/`Referer` và thuộc tính `SameSite` phù hợp hay không.
- **CORS (Cross-Origin Resource Sharing)**:
  - Kiểm tra phản hồi với header `Origin` lạ có phản xạ tùy ý kèm `Access-Control-Allow-Credentials: true` trên endpoint trả dữ liệu riêng tư hay không (wildcard `*` không kèm credentials trên dữ liệu công khai là hành vi bình thường).
- **Chuyển hướng mở (Open Redirect)**:
  - Kiểm tra các tham số điều hướng (`next`, `returnUrl`, `redirect`) có giới hạn trong danh sách đường dẫn tương đối hoặc tên miền nội bộ đáng tin cậy hay không; lưu ý Open Redirect đứng đơn lẻ cần ghép chuỗi (ví dụ với OAuth) mới có giá trị báo cáo Bug Bounty.
