# Chuyên đề 3: SSRF / HTTP Cache, Logic Nghiệp vụ / Đồng thời & Cloud / CI-CD

## 1. Outbound Requests (SSRF), Reverse Proxy & Cache Integrity

- **Kiểm soát yêu cầu ra ngoài (SSRF)**:
  - Rà soát tính năng nhận URL từ người dùng (webhook, nhập tài liệu/ảnh từ liên kết, trình tạo PDF, trình xem trước liên kết).
  - Kiểm tra hệ thống có phân giải DNS trước khi kết nối, chặn dải IP nội bộ/loopback/link-local (cả IPv4 và IPv6), chặn chuyển hướng HTTP sang địa chỉ nội bộ và chỉ cho phép giao thức `http`/`https` hay không.
  - *Tiêu chuẩn xác minh*: Chỉ báo cáo khi chứng minh được truy cập dịch vụ nội bộ hoặc phản hồi dữ liệu thực tế; phản hồi DNS đơn lẻ không đủ điều kiện nộp độc lập.
- **Tính nhất quán Proxy & Cache (Cache Poisoning / Web Cache Deception / Request Parsing)**:
  - Kiểm tra các header không nằm trong khóa cache (unkeyed headers như `X-Forwarded-Host`, `X-Original-URL`) có ảnh hưởng đến phản hồi được lưu đệm hay không (áp dụng **Marker Discipline** và chỉ kiểm thử trên tham số tách biệt cache-buster để tránh ảnh hưởng người dùng khác).
  - Kiểm tra cấu hình CDN có vô tình lưu đệm phản hồi chứa dữ liệu riêng tư khi thêm phần mở rộng tĩnh (Web Cache Deception) hay không.
  - Kiểm tra quy tắc phân tích `Content-Length` / `Transfer-Encoding` nhất quán giữa tầng Reverse Proxy và máy chủ ứng dụng.

## 2. Logic Nghiệp vụ (Business Logic) & Điều kiện Tranh chấp (Race Conditions)

- **Toàn vẹn quy trình (Workflow & State Machine)**:
  - Kiểm tra khả năng nhảy bước trong quy trình nhiều bước (đặt hàng, xác nhận thanh toán, nâng/hạ gói dịch vụ, phê duyệt).
  - Kiểm tra biên giá trị số học: số lượng âm, tràn số, làm tròn tiền tệ, mã giảm giá áp dụng trùng lặp, hoặc duy trì đặc quyền sau khi hạ cấp tài khoản.
- **Xử lý đồng thời (Race Condition / TOCTOU)**:
  - Tập trung vào các thao tác có giới hạn số lần dùng (mã khuyến mãi dùng một lần, hoàn tiền, rút số dư, xác nhận mã OTP).
  - *Khắc phục chuẩn*: Dùng khóa bi quan/lạc quan ở cơ sở dữ liệu (`SELECT ... FOR UPDATE`, unique constraint, ràng buộc điều kiện `WHERE balance >= amount`) kết hợp khóa `Idempotency-Key`.

## 3. Cấu hình Đám mây (Cloud) & Đường ống CI/CD

- **Lưu trữ & Quyền đám mây**: Kiểm tra quyền đọc/liệt kê công khai không chủ đích trên bucket lưu trữ (S3/GCS/Azure Blob), quy tắc bảo mật cơ sở dữ liệu phía client (Firebase/Supabase) và nguyên tắc đặc quyền tối thiểu của vai trò IAM (IMDSv2 bắt buộc trên hạ tầng EC2).
- **CI/CD (GitHub Actions / GitLab CI)**: Rà soát workflow chạy trên sự kiện `pull_request_target` có kiểm tra xuất xứ nhánh trước khi checkout mã không tin cậy hay không, tránh nội suy trực tiếp tiêu đề PR/tên nhánh vào lệnh shell, không in bí mật ra log và giới hạn quyền `GITHUB_TOKEN` tối thiểu.
- **Bản ghi DNS (Subdomain Takeover)**: Phát hiện bản ghi CNAME trỏ tới dịch vụ đám mây đã ngừng sử dụng nhưng còn tồn tại DNS; xác minh trạng thái lỗi dịch vụ đích mà không chiếm dụng trái phép tài sản sản xuất.
