---
trigger: model_decision
description: "Route coding, architecture, security, or multi-domain tasks to domain skills, shared DNA, or Native Swarm."
---

# AGENT & SKILL ROUTING

1. **Risk Gate**: Với thay đổi rủi ro cao / khó đảo ngược (DB migration, breaking API, đổi Design System, xóa file), **dừng xin duyệt trước** khi sửa.
2. **3-Tier Selection**:
   - `<= 5` files (1 domain): Làm trực tiếp (Tier 0).
   - `2–3` read-only lookups (input lớn -> answer nhỏ): `invoke_subagent` (`Model: "flash"` / `"flash_lite"`, Tier 1).
   - `> 5` files / multi-domain: mặc định đọc `run-workflow/SKILL.md` dùng `run_workflow` (`parallel`/`pipeline`) khi fan-out độc lập mà không có `/swarm`; khi có `/swarm` hoặc cần phối hợp board Author<->Verifier đọc `.agents/skills/orchestrate/SKILL.md` + `native_swarm/SKILL.md` gọi `swarm` (`backend`, `frontend`, `qa-analyst`, `verifier`, `monitor`).
3. **On-Demand Lookup**: Tra `.agents/.shared/SHARED_INDEX.md` (nếu có) & `.agents/skills/SKILL_INDEX.md` -> đọc thẳng `.agents/skills/<skill>/SKILL.md` (cấm quét cả `skills/`). Cần recall ADR/gotcha hoặc tra `file:line` -> dùng `mem0-brain` / `code-index`.
4. **Reasoning & Web QA**:
   - **CoT (`/debug`)**: Symptom -> 2+ giả thuyết -> loại trừ bằng chứng -> sửa gốc.
   - **ToT (`/plan`)**: So 2–3 phương án theo Complexity/Risk/Maintenance trước khi code.
   - **Playwright-First**: Quét `>= 3` màn hình, trang trắng, console/HTTP `>= 400` trên web DEV/local -> chạy `/qa-live-testing` (`sweep`) trước khi gọi `browser` subagent.
5. **Audit Trail**: Kết thúc kèm tóm tắt trạng thái lint/compile/test đã xác minh. Không tự suy đoán business rules hoặc API contract ẩn.

## 2. Authorized Security & RE Skill Routing (`security` Branch)

| Nhiệm vụ | Skill / Rule cần nạp ngay |
| --- | --- |
| Khởi tạo phạm vi ủy quyền / Safe Harbor | `.agents/skills/roe/SKILL.md` + `bounty-roe-and-scope.md` |
| Điều phối Bug Bounty / WAPT 6 pha | `.agents/skills/bb-master/SKILL.md` (`bb-recon`, `bb-web-api-hunt`, `bb-chain-builder`, `bb-triage-validator`, `bb-report-writer`) + `bounty-validation-discipline.md` |
| Săn lỗi chuyên sâu (API / LLM / Secrets / N-day) | `hunt-api`, `hunt-llm`, `hunt-secrets`, `nday` (kèm `bb-triage-validator`) |
| Phân tích tĩnh binary / APK / Electron / WASM / firmware | `.agents/skills/static-binary-triage/SKILL.md` + `reverse-engineer-anything/SKILL.md` |
| Quan sát runtime / HAR / PCAP / Frida / CDP | `.agents/skills/dynamic-runtime-tracing/SKILL.md` + `runtime-and-capture-safety.md` |
| Kiểm toán mã nguồn OWASP / LLM / MCP / Supply-Chain | `.agents/skills/audit/SKILL.md`, `llm-security-auditor`, `skill-supply-chain-scanner` |
