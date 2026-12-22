---
name: orchestrate
description: "3-Tier Native Swarm dispatch (pin Hydrogen Low/Med). T: chia team, đa phân hệ, >5 file."
---

# /orchestrate — 3-Tier & Native Swarm Orchestration

> **BẮT BUỘC GỌI `swarm`**: Skill này chỉ thị trực tiếp việc dùng công cụ `swarm` (`Native Swarm`) cho mọi tác vụ cần gọi subagent (Tier 1 & Tier 2) để kiểm soát và pin đúng tầng model. **CẤM** dùng `invoke_subagent` (`research`/`self`) hay `run_workflow` vì không cấu hình/áp dụng được model mong muốn (ngoại lệ duy nhất: `browser` subagent cho webview UI trực quan không chạy được Playwright CLI).

## 1. 3-Tier Triage Gate
- **Tier 0 (`<= 5` files, 1 domain)**: Làm trực tiếp (`0` worker/swarm).
- **Tier 1 (2–3 read-only lookups, Input lớn -> Answer nhỏ)**: Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md`, gọi `swarm{action:"models"}` rồi spawn `1–2` read-only scout workers (`workspace: "inherit"`, `model: "Gemini 4 Hydrogen (Low)"`) thu thập tóm tắt và `kill` sau khi xong.
- **Tier 2 (`> 5` files / đa phân hệ / review nhiều góc / Author <-> Verifier)**: Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` và gọi `swarm` theo Playbook mục 2 (`Gemini 4 Hydrogen (Low)` cho `monitor`/`narrator`/readers, `Gemini 4 Hydrogen (Medium)` cho `author`/`verifier`). *(Nếu user gọi `/swarm`, đọc thêm `C:\Users\ACER\.gemini\antigravity\builtin\skills\swarm_pane\SKILL.md`.)*

## 2. Native Swarm Playbook (4 Bước)
1. **Contract & File Partition**: Tách mảnh độc lập không đụng chung file (hot shared files chỉ sửa additive). Chốt trước **Boundary Contract** (API/DTO/Schema/ErrorCode).
2. **Start Turn (1 lượt)**:
   - `swarm{action:"title"}` + `swarm{action:"models"}`; nếu `> 6` workers tạo `#channels` riêng.
   - **Model Pinning**: `Gemini 4 Hydrogen (Low)` cho `monitor`, `narrator`, readers (`scout`/`qa-analyst`); `Gemini 4 Hydrogen (Medium)` cho `author` và `verifier` (`High` / `Gemini 4 Neon` chỉ Coordinator hoặc 1 core-arch worker khi thật sự cần).
   - **Workspace**: Parallel author trên file 100% disjoint (đặc biệt khi working tree dirty / multi-wave) -> `workspace: "inherit"`; chỉ dùng `"share"` khi sửa chồng file hoặc build cô lập từ clean HEAD (merge về trước khi `kill`). Reader & Verifier luôn `"inherit"`. Đặt tên theo vai (`backend`, `frontend`, `verifier`, cấm `agent-1`).
   - **Brief 5 ý bắt buộc** (worker trắng ngữ cảnh, không auto-mount MCP/rules/`SessionStart`):
     1. *Scope*: File sở hữu (`You own...`) & vùng cấm chạm (`shared/ui/`, `core/`, `src/scss/`).
     2. *Contract & Skill*: DTO/API schema + path `.agents/skills/<skill>/SKILL.md`.
     3. *Discipline*: Không check phòng thủ thừa; cấm tự chạy build/JVM/test nặng (Single-Verifier build cuối).
     4. *Hygiene*: `Select-String`/`rg`/`mem0` trước khi `read_file` song song theo `StartLine`/`EndLine`; batch `edit_file`; log `<= 8.8 KB`; không nạp nhiều ảnh hay ảnh ở `>= 150k`.
     5. *Handoff*: Đăng tóm tắt diff + ping `@verifier` (hoặc `@coordinator`).
   - **Verifier (`1` per `2–4` authors, `Hydrogen Medium`)**: Check `#seq`, contract/lint/security & độc quyền chạy 1 build/test gộp cuối; lỗi -> tag `@<author> check #<seq>` (không tự sửa đè).
   - **Monitor (`Hydrogen Low`)**: Thêm `monitor` (`swarm_monitor`) tự canh kẹt (không đặt `schedule` ở Coordinator); thêm `narrator` nếu khả dụng. In nguyên dòng `open_board` rồi kết thúc lượt.
3. **Điều phối `#seq` & `swarm_wait`**: Coordinator không code/build dài; chuyển việc bằng `#seq` (không copy-paste); dùng `swarm_wait{since}` (không poll `read_board`); cạn quota -> `swarm{action:"model"}` đổi cùng tầng Low/Medium; tách nhánh -> `fork`.
4. **Land Work & Cleanup**: Author merge/cherry-pick thay đổi về workspace chính **trước khi `kill`**; chạy 1 verify cuối trên workspace chính; post `[done] ...` (không `@`) để `monitor` ngủ, dọn worker và báo cáo kèm link.

## 3. Workspace Adaptation
- **Multi-Repo (BE + FE)**: Tách `be-author`/`fe-author`/`verifier`, khóa contract `#1` (`fullstack-api-bridge/SKILL.md`).
- **Hybrid QA**: Coordinator điều `2–3` `browser` (`Model: "flash"`) -> ghi `scratch/obs_<group>.md` -> Swarm Read-Only (`Hydrogen Low`) đối chiếu Spec/code -> 1 **Single-Writer** ghi Bug Tracker (`qa-live-testing/SKILL.md`).
