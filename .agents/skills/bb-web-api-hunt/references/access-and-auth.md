# Chuyên đề 1: Kiểm định Kiểm soát Truy cập (Access Control / IDOR) & Xác thực (Auth / OAuth / JWT)

## 1. Access Control (BOLA / IDOR / BFLA / Mass Assignment)

### Điểm cần rà soát
- **Phân quyền cấp đối tượng (Horizontal — BOLA/IDOR)**: Dùng phiên của Account A truy cập tài nguyên thuộc Account B trên cả URL path, JSON body, query string, batch endpoint (`ids=...`), tham số lồng nhau (`/orgs/{org}/items/{id}`), GraphQL `node(id)` và API phiên bản cũ (`/api/v1/` song song `/api/v2/`).
- **Phân quyền theo phương thức (Method Consistency)**: Kiểm tra tính đồng nhất giữa `GET`, `POST`, `PUT`, `PATCH`, `DELETE` trên cùng tài nguyên (nhiều hệ thống chỉ chặn `GET` nhưng thiếu kiểm tra quyền sở hữu ở `PUT`/`DELETE`).
- **Phân quyền cấp chức năng (Vertical — BFLA)**: Xác minh người dùng thường không gọi được endpoint quản trị hoặc xuất dữ liệu toàn hệ thống; kiểm tra các header giả định tin cậy (`X-User-Id`, `X-Tenant-Id`) có bị server tin tưởng trực tiếp hay không.
- **Mass Assignment**: Kiểm tra xem trường nhạy cảm (`role`, `isAdmin`, `planTier`, `verified`) gửi kèm trong payload cập nhật hồ sơ có bị ánh xạ thẳng vào model dữ liệu hay đã được allowlist chặt.

### Tiêu chí xác nhận & Khắc phục
- **Xác nhận**: Phải thấy dữ liệu thực sự thuộc Account B (hoặc trạng thái đối tượng của Account B bị thay đổi) trong phản hồi, không chỉ dựa vào mã HTTP `200`.
- **Khắc phục chuẩn**: Luôn lấy `actorId`/`tenantId` từ phiên đã xác thực ở server và kiểm tra quyền sở hữu tại tầng dịch vụ/truy vấn dữ liệu; tách biệt DTO đầu vào với thực thể lưu trữ.

## 2. Xác thực, Phiên làm việc, OAuth/OIDC & JWT

### Điểm cần rà soát
- **Thứ tự tầng Middleware (Layer-Ordering Trap)**: Kiểm tra endpoint bằng body hợp lệ tối thiểu `{}` để phân biệt lỗi từ tầng parser (`400`) với thiếu xác thực thực sự (`401`/`403`).
- **OAuth 2.0 / OIDC**:
  - Xác minh tham số `state` chống CSRF và `PKCE` (`code_challenge`) được kiểm tra bắt buộc ở phía máy chủ.
  - Kiểm tra khớp chính xác (exact-match) cho `redirect_uri` — không chấp nhận wildcard lỏng lẻo, đường dẫn tương đối hoặc tiền tố tên miền khác.
  - Kiểm tra rò rỉ token trong luồng implicit hoặc lịch sử trình duyệt/Referer.
- **JWT & Token Cryptography**:
  - Xác minh server khóa cứng danh sách thuật toán ký hợp lệ (từ chối thuật toán rỗng `none` và tránh nhầm lẫn khóa bất đối xứng/đối xứng).
  - Kiểm tra đầy đủ `iss`, `aud`, `exp`, `nbf` và quy trình vô hiệu hóa token sau khi đổi mật khẩu hoặc thu hồi phiên.
- **MFA & Khôi phục mật khẩu**:
  - Kiểm tra luồng đặt lại mật khẩu có giới hạn thời gian tồn tại token ngắn, dùng một lần, giới hạn số lần thử và không bị lệ thuộc header phía client khi tạo đường dẫn đặt lại.
  - Xác minh không thể bỏ qua bước MFA bằng cách truy cập trực tiếp API hậu đăng nhập với phiên tạm thời.
