---
name: orchestrate
description: "Điều phối 3 tầng: Direct -> Scouts (flash) -> run_workflow mặc định hoặc Native Swarm khi có /swarm."
---

# /orchestrate — 3-Tier & Native Swarm Orchestration

## 1. 3-Tier Triage Gate
- **Tier 0 (`<= 5` files, 1 domain)**: Làm trực tiếp (`0` subagent/`run_workflow`/swarm).
- **Tier 1 (2–3 read-only lookups, Input lớn -> Answer nhỏ)**: `invoke_subagent` (`research`/`self`), bắt buộc `Model: "flash"` (hoặc `"flash_lite"`, cấm `"inherit"` từ phiên High).
- **Tier 2A (`> 5` files / đa phân hệ KHÔNG có `/swarm`)**: Dùng **Dynamic Workflows** (`run_workflow`, đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\run-workflow\SKILL.md`) viết script Python (`agent`, `parallel`, `pipeline`, `phase`, `Args`) để fan-out đọc/sửa/review độc lập rồi tổng hợp — tiết kiệm quota và đúng chuẩn Antigravity App `v2.32+` (không tự mở swarm khi user không gọi `/swarm`).
- **Tier 2B (`Native Swarm` khi User gọi `/swarm`, đang có active swarm, hoặc Author <-> Verifier cần board thảo luận chéo)**: Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` và gọi `swarm` theo Playbook mục 2 (nếu cần board mà chưa có `/swarm`, đề xuất User bật `/swarm` hoặc chạy `run_workflow`).

## 2. Native Swarm Playbook (4 Bước)
1. **Contract & File Partition**: Tách mảnh độc lập không đụng chung file (hot shared files chỉ sửa additive). Chốt trước **Boundary Contract** (API/DTO/Schema/ErrorCode). *(Nếu user gọi `/swarm`, đọc thêm `C:\Users\ACER\.gemini\antigravity\builtin\skills\swarm_pane\SKILL.md`.)*
2. **Start Turn (1 lượt)**:
   - `swarm{action:"title"}` + `swarm{action:"models"}`; nếu `> 6` workers tạo `#channels` riêng.
   - **Model Pinning**: `Gemini 4 Hydrogen (Low)` cho `monitor`, `narrator`, readers (`scout`/`qa-analyst`); `Gemini 4 Hydrogen (Medium)` cho `author` và `verifier` (`High` / `Gemini 4 Neon` chỉ Coordinator hoặc 1 core-arch worker khi thật sự cần).
   - **Workspace**: Author sửa song song cùng repo dùng `workspace: "share"` (sub-repo tách hẳn có thể `"inherit"`); Reader & Verifier giữ `workspace: "inherit"`. Đặt tên theo vai (`backend`, `frontend`, `verifier`, cấm `agent-1`).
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
