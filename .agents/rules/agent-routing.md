---
trigger: model_decision
description: "Route coding, architecture, security, or multi-domain tasks to domain skills, shared DNA, or Native Swarm."
---

# AGENT & SKILL ROUTING

1. **Risk Gate**: Với thay đổi rủi ro cao / khó đảo ngược (DB migration, breaking API, đổi Design System, xóa file), **dừng xin duyệt trước** khi sửa.
2. **3-Tier Selection (`Swarm-Only`)**:
   - `<= 5` files (1 domain): Làm trực tiếp (Tier 0).
   - Cần ủy quyền (Tier 1: `2–3` read-only lookups hoặc Tier 2: `> 5` files / multi-domain): **Cấm** dùng `invoke_subagent` (`research`/`self`) và `run_workflow`. Bắt buộc đọc `.agents/skills/orchestrate/SKILL.md` + `native_swarm/SKILL.md` để gọi `swarm` và pin model rõ ràng (`Gemini 4 Hydrogen (Low)` cho `scout`/`qa-analyst`/`monitor`, `Gemini 4 Hydrogen (Medium)` cho `backend`/`frontend`/`verifier`). Ngoại lệ duy nhất: `browser` subagent cho tương tác webview UI mà Playwright CLI không thay thế được.
3. **On-Demand Lookup**: Tra `.agents/.shared/SHARED_INDEX.md` (nếu có) & `.agents/skills/SKILL_INDEX.md` -> đọc thẳng `.agents/skills/<skill>/SKILL.md` (cấm quét cả `skills/`). Cần recall ADR/gotcha hoặc tra `file:line` -> dùng `mem0-brain` / `code-index`.
4. **Reasoning & Web QA**:
   - **CoT (`/debug`)**: Symptom -> 2+ giả thuyết -> loại trừ bằng chứng -> sửa gốc.
   - **ToT (`/plan`)**: So 2–3 phương án theo Complexity/Risk/Maintenance trước khi code.
   - **Playwright-First**: Quét `>= 3` màn hình, trang trắng, console/HTTP `>= 400` trên web DEV/local -> chạy `/qa-live-testing` (`sweep`) trước khi gọi `browser` subagent.
5. **Audit Trail**: Kết thúc kèm tóm tắt trạng thái lint/compile/test đã xác minh. Không tự suy đoán business rules hoặc API contract ẩn.
6. **Java / Spring Boot 4 Routing (`java` Branch)**: Tra **TIER 2B** trong `SKILL_INDEX.md` (`ttpmvt-architecture`, `vauthz-authorization`, `spring-boot-patterns`, `jpa-patterns`, `kafka-patterns`, `quartz-scheduler`, `excel-export`, `vault-secrets`, `code-quality`).
