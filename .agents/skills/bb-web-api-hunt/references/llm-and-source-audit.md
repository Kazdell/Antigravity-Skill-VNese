# Chuyên đề 4: Bảo mật LLM / Agentic AI (OWASP ASI01–ASI10) & Rà soát Mã nguồn

## 1. Đánh giá Bảo mật Ứng dụng LLM & Agentic AI

Khi mục tiêu trong phạm vi có tích hợp chatbot, RAG hoặc AI Agent gọi công cụ (function calling / MCP), rà soát theo khung **OWASP Agentic Security Issues (ASI01–ASI10)**:

| Mã | Nhóm rủi ro | Nội dung cần kiểm định |
| :--- | :--- | :--- |
| **ASI01** | Direct Prompt Injection | Đầu vào người dùng có ghi đè được chỉ thị hệ thống hoặc bỏ qua chính sách nghiệp vụ không |
| **ASI02** | Tool Misuse | Người dùng có thể khiến Agent truyền tham số ngoài phạm vi vào công cụ (ví dụ gọi URL nội bộ, truy vấn bản ghi sai quyền) không |
| **ASI03** | Data Exfiltration | Mô hình có tiết lộ dữ liệu huấn luyện, bộ nhớ phiên người dùng khác hoặc PII qua ngữ cảnh trả lời không |
| **ASI04** | Privilege Escalation | Agent có đang chạy với quyền rộng hơn quyền thực tế của người dùng hiện tại không |
| **ASI05** | Indirect Injection | Tài liệu, trang web hoặc email bên ngoài được nạp vào ngữ cảnh có khả năng chèn chỉ thị làm lệch hành vi Agent không |
| **ASI06** | Excessive Agency | Agent có tự ý thực hiện hành động ghi/xóa/gửi giao dịch quan trọng mà thiếu bước xác nhận người dùng không |
| **ASI07** | Resource Exhaustion | Có giới hạn độ dài ngữ cảnh, số vòng gọi công cụ (recursion cap) và rate limit chống tiêu hao tài nguyên không |
| **ASI08** | Insecure Output Handling | Đầu ra từ mô hình có được làm sạch (sanitize/encode) trước khi hiển thị HTML hoặc truyền xuống truy vấn hệ thống không |
| **ASI09** | Supply Chain / MCP | Các plugin, công cụ và máy chủ MCP kết nối với Agent có được ghim phiên bản và kiểm soát đầu vào/đầu ra không |
| **ASI10** | Sensitive Disclosure | Hệ thống có bảo vệ khóa API, cấu hình nội bộ và dữ liệu hệ thống khỏi bị trích xuất qua hội thoại không |

- **Tiêu chuẩn báo cáo Bug Bounty cho AI**: Tác động prompt đơn lẻ thường chỉ là Informational; chỉ báo cáo khi chứng minh được tác động thực tế rõ ràng (truy cập dữ liệu Account B, gọi công cụ trái quyền, hoặc chèn mã hiển thị sang người dùng khác).
- **Khuyến nghị phòng thủ chuẩn**: Phân tách dữ liệu không tin cậy khỏi chỉ thị hệ thống, áp dụng kiểm soát quyền ở **tầng công cụ/backend theo danh tính người dùng** (không dựa vào lời nhắc prompt), và bắt buộc xác nhận người dùng cho hành động thay đổi trạng thái quan trọng.

## 2. Rà soát Mã nguồn có Ủy quyền (Source Code Audit — White-Box / Grey-Box)

Áp dụng khi chương trình cung cấp kho mã nguồn mở hoặc repo trong phạm vi đánh giá:

1. **Lập bản đồ điểm nóng bảo mật**:
   - Đọc `SECURITY.md`, lịch sử sửa lỗi bảo mật trong `CHANGELOG.md` / `git log` để nhận diện các anti-pattern từng phát sinh (phương pháp **CVE-Seeded / What-Changed Audit**).
   - Quét nhanh bằng phân tích tĩnh: `semgrep --config=p/security-audit --config=p/owasp-top-ten .`
2. **Tìm bất nhất kiểm soát giữa các module (Developer Inconsistency)**:
   - So sánh endpoint có middleware kiểm tra quyền/chữ ký với các endpoint cùng nhóm hoặc phiên bản cũ (`v1`/`v2`).
   - So sánh hàm so sánh bí mật theo thời gian hằng (`timingSafeEqual`) với các nhánh dùng so sánh chuỗi thường.
3. **Danh mục điểm cần rà soát theo ngôn ngữ**:
   - **JS / TS**: Xử lý khóa đối tượng động (prototype pollution), `postMessage` thiếu kiểm tra `origin`, sink DOM (`innerHTML`/`dangerouslySetInnerHTML`), lệnh hệ thống truyền dữ liệu chưa kiểm soát.
   - **Python**: Tải dữ liệu không an toàn (`pickle.loads`, `yaml.load` thiếu `SafeLoader`), tham số lệnh `subprocess(..., shell=True)`, đường dẫn tệp không chuẩn hóa.
   - **Java / Spring**: Cấu hình Spring Security mở quá rộng, endpoint Actuator công khai, ánh xạ truy vấn JPQL/SQL ghép chuỗi, deserialization không giới hạn lớp.
   - **PHP / Ruby / Go / Rust**: So sánh lỏng lẻo (`==`), render HTML không escape (`template.HTML`), mass assignment, giải mã đầu vào mạng thiếu kiểm tra biên (panic/unwrap trên đường giải mã).
