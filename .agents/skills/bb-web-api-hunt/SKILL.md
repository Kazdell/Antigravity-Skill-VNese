---
name: bb-web-api-hunt
description: >-
  Cẩm nang kiểm định bảo mật ứng dụng Web, API, Cloud và AI/LLM theo chuẩn OWASP
  (Hub-and-Spoke): điều phối 9 nhóm kiểm tra cốt lõi gồm Access Control/IDOR, Auth/OAuth/JWT,
  Input Validation/Injection, Client-Side, SSRF/Cache, Business Logic/Concurrency,
  Cloud/CI-CD, LLM/Agentic AI và Source Code Audit.
---

# /bb-web-api-hunt — Web, API, Cloud & AI Security Verification Hub

Thực hiện Pha 3 của quy trình đánh giá có ủy quyền: kiểm tra có mục tiêu từng nhóm kiểm soát bảo mật dựa trên bề mặt tính năng đã lập bản đồ ở `bb-recon`.

> **Điều kiện tiên quyết**: Chỉ kiểm tra tài sản trong `.agents/state/RoE.md`, tuân thủ giới hạn tần suất (Rate Limit) và chỉ sử dụng tài khoản kiểm thử do chính người đánh giá sở hữu (Account A & Account B). Đọc đúng tệp chuyên đề trong `references/` tương ứng với bề mặt cần rà soát.

## 1. Bảng điều phối nhanh theo bề mặt tính năng

| Đặc điểm tính năng quan sát được | Tệp chuyên đề trong `references/` | Trọng tâm kiểm định OWASP |
| :--- | :--- | :--- |
| API có mã định danh đối tượng (`id`, `orgId`, `node()`), đa vai trò | `references/access-and-auth.md` | Broken Object/Function Level Authorization (BOLA/BFLA), Mass Assignment |
| Luồng đăng nhập, OAuth 2.0/OIDC, SAML, JWT, MFA, khôi phục mật khẩu | `references/access-and-auth.md` | Verification tầng Auth, chữ ký token, ràng buộc `redirect_uri` & `state` |
| Tìm kiếm, bộ lọc, nhập XML/template, xử lý tệp tải lên | `references/injection-and-client.md` | Parameterized query, output encoding, giới hạn đường dẫn & kiểm tra định dạng tệp |
| Trường hiển thị HTML, chuyển hướng URL, CORS, `postMessage`, CSRF | `references/injection-and-client.md` | Same-Origin boundary, Origin/CSRF verification, CSP & sanitization |
| Webhook, xem trước URL, bộ nhớ đệm CDN, Reverse Proxy | `references/ssrf-logic-cloud.md` | Outbound URL allowlist, tính nhất quán giữa Proxy/Origin, cache key isolation |
| Giỏ hàng, khuyến mãi, thanh toán, ví điện tử, quy trình nhiều bước | `references/ssrf-logic-cloud.md` | State machine integrity, giao dịch nguyên tử (atomic locking / idempotency) |
| Lưu trữ đám mây (S3/GCS), IAM, GitHub Actions, bản ghi DNS | `references/ssrf-logic-cloud.md` | Least privilege, bảo mật workflow CI/CD, quản lý DNS tránh dangling record |
| Trợ lý AI, chatbot có gọi công cụ (tool calling), hệ thống RAG | `references/llm-and-source-audit.md` | OWASP ASI01–ASI10, cách ly ngữ cảnh người dùng, giới hạn quyền công cụ |
| Có mã nguồn hợp lệ trong phạm vi đánh giá (white-box/grey-box) | `references/llm-and-source-audit.md` | Rà soát tĩnh bằng Semgrep, đối chiếu mẫu bất nhất giữa các module |

## 2. Nguyên tắc kiểm chứng tại Pha 3

1. **Tập trung 1 nhóm tại một thời điểm**: Kiểm tra sâu từng luồng tính năng theo quy tắc xoay vòng 20 phút, không quét dàn trải gây nhiễu.
2. **Kiểm tra hai chiều (Positive & Negative Control)**: Luôn so sánh phản hồi hợp lệ của Account A với phản hồi đối chứng của Account B (Body-Diff Rule) và kiểm tra thứ tự tầng xác thực bằng payload JSON tối thiểu hợp lệ `{}` (Layer-Ordering Trap).
3. **Chuyển tiếp khi có phát hiện**:
   - Lỗi đơn lẻ có tác động thấp nhưng nằm trong cụm nghi vấn → chuyển `bb-chain-builder`.
   - Phát hiện đã có HTTP request/response xác nhận rõ → chuyển `bb-triage-validator` để thẩm định qua 7-Question Gate.
