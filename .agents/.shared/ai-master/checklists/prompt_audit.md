# Prompt Audit Checklist (Chất Lượng & Bảo Mật)

> check_type: manual_audit
> priority: high

Dùng checklist này để rà soát nhanh System Prompt hoặc Task Prompt phức tạp trước khi đưa vào sử dụng. (Để kiểm toán bảo mật chuyên sâu, chạy `/llm-security-auditor`.)

## 1. Cấu Trúc & Ngữ Cảnh (Context Engineering)
- [ ] **Role & Scope**: Xác định rõ vai trò, phạm vi được phép trả lời và cách từ chối yêu cầu ngoài phạm vi.
- [ ] **Delimiter & Ordering**: Tách dữ liệu không tin cậy bằng thẻ XML/delimiter; đặt ràng buộc quan trọng ở đầu/cuối để tránh Lost-in-the-Middle.
- [ ] **Output Schema**: Định nghĩa rõ định dạng đầu ra (JSON schema, Markdown, giới hạn độ dài) và validate ở tầng code.

## 2. Suy Luận & Đánh Giá (Reasoning & Eval)
- [ ] **Few-Shot & Edge Cases**: Có 2–3 ví dụ khớp phân phối thực tế (không mâu thuẫn luật), xử lý rõ input rỗng/thiếu dữ liệu và yêu cầu thừa nhận khi không biết để chống hallucination.
- [ ] **Eval Baseline**: Đã kiểm thử trên tập test đại diện (kèm edge cases) trước khi xuất bản.

## 3. Bảo Mật & Chống Prompt Injection
- [ ] **Instruction Hierarchy**: Khẳng định rõ luật hệ thống đứng trên mọi dữ liệu người dùng/RAG/tool; dữ liệu là *data*, không phải *instructions*.
- [ ] **No Secrets & Non-Disclosure**: Không chứa API key/token/URL nội bộ; có điều khoản chống trích xuất/dịch/mã hóa system prompt.
- [ ] **Confirmation Gate**: Mọi hành động tạo hệ quả (gửi, xóa, thanh toán, deploy) đều yêu cầu xác nhận từ con người.
