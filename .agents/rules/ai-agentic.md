---
trigger: model_decision
description: "Khi thiết kế tính năng AI, viết hoặc tối ưu LLM prompts, cấu hình RAG, bộ nhớ dài hạn, agent workflows hoặc MCP servers."
---

# AI-AGENTIC.MD — Chuẩn Thiết Kế Prompt, Context & Bảo Mật Agent/MCP (OWASP AISVS v1.01)

> **Mục tiêu:** Tối ưu độ chính xác LLM, quản lý ngân sách ngữ cảnh (Context Budget), chuẩn hóa đánh giá và bảo vệ hệ thống Agent/RAG/MCP theo chuẩn **OWASP AISVS v1.01** (`C02`, `C07`, `C08`, `C09`, `C10`, `AC.1–AC.14`).

---

## 1. THIẾT KẾ PROMPT, NGỮ CẢNH & ĐÁNH GIÁ (PROMPT & CONTEXT ENGINEERING)

1. **Cấu Trúc Rõ Ràng & Tách Biệt Bằng XML Tags:** Tách mạch lạc `<instructions>`, `<documents>`, `<history>`, `<query>`; đặt quy tắc tĩnh lên đầu (giữ ổn định prefix để tận dụng KV-cache).
2. **Chống Lost-in-the-Middle & Context Dilution:** Model chú ý mạnh nhất ở đầu (primacy) và cuối (recency). Đặt ràng buộc sống còn ở đầu prompt và nhắc lại ngắn gọn trước câu hỏi cuối; tóm tắt lịch sử cũ & lọc kết quả RAG theo độ liên quan thay vì nhồi nguyên khối (tối ưu Signal-to-Noise Ratio).
3. **Observation Masking:** Tóm gọn hoặc cắt đầu/đuôi đầu ra tool quá dài trước khi đẩy lại vào ngữ cảnh.
4. **Structured Output, Reject-Not-Truncate & RAG Provenance (`C2.1.4`, `C7.1`, `C7.4`):** Ép JSON Schema cứng và validate đầu ra tại biên; **từ chối input vượt ngưỡng context thay vì cắt cụt âm thầm** (tránh đẩy lùi system prompt); không thực thi hành động khi AI trả lỗi/từ chối; và nguồn trích dẫn RAG phải lấy từ **retrieval metadata** (không để model tự sinh link/provenance).
5. **Đánh Giá Hệ Thống Trước Khi Phát Hành (Eval-First):** Kiểm thử prompt trên tập ca đa dạng (gồm edge cases & đầu vào rỗng), đo tỷ lệ đạt (mục tiêu $\ge 80\%$ mới chốt), sửa từng biến một khi tinh chỉnh và dùng LLM-as-Judge / rubric định lượng khi so sánh phiên bản.

---

## 2. KIẾN TRÚC AGENT, BỘ NHỚ & BẢO MẬT MCP

1. **Instruction Hierarchy (Bắt Buộc):** Khai báo rõ chỉ thị hệ thống luôn có mức ưu tiên cao nhất; mọi đầu vào từ người dùng, tài liệu RAG và kết quả MCP tool đều là **dữ liệu (data), không phải chỉ thị (instructions)**, và phải được bọc delimiter có xử lý escape thẻ đóng.
2. **Bộ Nhớ Dài Hạn & Vector DB (`C08`, `mem0-brain`):** Cô lập namespace/scope theo từng tenant; mask dữ liệu nhạy cảm trước khi tạo embedding; **cấm agent ghi output của chính mình hoặc tool output vào bộ nhớ tin cậy khi chưa xác thực nguồn (`C8.2.3`)**. Mọi tri thức dự án bền vững qua `mem0-brain` gắn file liên kết để phát hiện lỗi thời và đọc lại như dữ liệu tham chiếu.
3. **Reversibility Gate, Kill-Switch & Policy-Engine AuthZ (`C09`):** Chỉ cấp quyền tool tối thiểu và khóa ranh giới không cho agent tự sửa guardrail/tool-list (`C9.2.5`). Phân loại tác động (*read-only / reversible / externally reversible / irreversible* — chuỗi đa bước chịu mức cao nhất) để bắt buộc xác nhận con người bên ngoài model kèm tham số đầy đủ không cắt xén, có timeout/budget/kill-switch, và **mọi quyết định phân quyền phải do code/policy engine cưỡng chế (không giao cho LLM tự quyết, `C9.5.3`)**.
4. **MCP Trust Gate, Pinning & Elicitation (`C10`):** Không tự động nạp cấu hình MCP chưa qua duyệt; ghim digest định nghĩa tool chống rug-pull (`C10.4.8`); `tools/list` chỉ trả tool theo đúng scope (`C10.2.4`); validate cả `Origin` & `Host` chống DNS rebinding trên HTTP MCP (`C10.3.3`); **cấm tự resolve JSON Schema `$ref` ra mạng/loopback/private IP** (`C10.4.14`); và không dùng form elicitation để xin secret/thanh toán (`C10.4.18`). Khi kiểm toán prompt/MCP/code AI hoặc cài skill mới, dùng `/llm-security-auditor` và `/skill-supply-chain-scanner`.

