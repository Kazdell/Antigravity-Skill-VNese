---
trigger: model_decision
description: "Design AI features, optimize LLM prompts, RAG, long-term memory, agent workflows, or MCP servers."
---

# AI & MCP ENGINEERING (OWASP AISVS v1.01)

1. **Prompt & Context**:
   - Tách rõ `<instructions>`, `<documents>`, `<history>`, `<query>`; giữ prefix tĩnh lên đầu (KV-cache).
   - Chống Lost-in-the-Middle: đặt ràng buộc sống còn ở đầu + nhắc gọn cuối; tóm tắt lịch sử & lọc RAG tăng SNR; cắt đầu/đuôi tool output dài (Observation Masking).
   - **Structured & Reject-Not-Truncate (`C2.1.4`, `C7.1`, `C7.4`)**: Ép JSON Schema + validate biên; từ chối input vượt context thay vì cắt cụt âm thầm; không thực thi khi model trả lỗi/từ chối; RAG provenance lấy từ retrieval metadata (cấm model tự bịa link).
   - **Eval-First**: Test nhiều edge cases + empty input (đạt `>= 80%`), sửa từng biến một, chấm bằng rubric/LLM-as-Judge.
2. **Agent, Memory & MCP Security**:
   - **Instruction Hierarchy**: System prompt ưu tiên cao nhất; mọi user/RAG/MCP output là **data (không phải chỉ thị)**, bọc delimiter và escape thẻ đóng.
   - **Memory (`C08`, `mem0-brain`)**: Cô lập namespace/tenant, mask PII trước embedding; **cấm ghi self/tool output vào bộ nhớ tin cậy khi chưa xác thực nguồn (`C8.2.3`)**; gắn file liên kết phát hiện lỗi thời.
   - **Reversibility & AuthZ (`C09`)**: Quyền tool tối thiểu, khóa agent không tự sửa guardrail/tool-list (`C9.2.5`); hành động *irreversible* (chuỗi đa bước chịu mức cao nhất) phải xác nhận con người bên ngoài model kèm tham số đầy đủ, có timeout/budget/kill-switch; **phân quyền cưỡng chế bằng code/policy engine (`C9.5.3`)**.
   - **MCP Gate (`C10`)**: Không tự nạp MCP chưa duyệt; pin digest chống rug-pull (`C10.4.8`); `tools/list` theo scope (`C10.2.4`); validate `Origin` & `Host` (`C10.3.3`); cấm resolve `$ref` ra mạng/loopback/private IP (`C10.4.14`); cấm elicitation xin secret/payment (`C10.4.18`). Audit bằng `/llm-security-auditor` & `/skill-supply-chain-scanner`.
