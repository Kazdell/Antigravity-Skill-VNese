---
name: master
description: "Đường ống đầu-cuối: /code-index + /reframe + /grill-me -> /plan -> /orchestrate + /create -> /shrink -> /audit."
---

# /master — Unified End-to-End Pipeline

1. **Pha 1 — Context + Reframe + Grill-Me**:
   - Đọc `.agents/state/SERVICE_INDEX.md` (nếu có) + `mem0-brain`/`semble` ([code-index](../code-index/SKILL.md)) định vị file/API trong `<= 3` bước + nhận diện Domain Skills trong `.agents/skills/`.
   - Quét điểm mù theo [reframe](../reframe/SKILL.md) (stack, version, contract, Frozen Zone, YAGNI).
   - Phỏng vấn quyết định bằng `ask_question` (đáp án `(Recommended)` lên đầu; không hỏi điều đã đọc được; bỏ qua nếu User ghi `[skip-interview]` hoặc mọi nhánh đã rõ).
2. **Pha 2 — Plan & Contract (`implementation_plan.md`)**:
   - Theo [plan](../plan/SKILL.md): Blast Radius, tách quyền sở hữu file (không đè file), chốt Boundary Contract + bảng file dùng chung + `OOS`, chọn tầng (**Tầng 0** `<= 5` files, **Tầng 1** Read-Only scouts, **Tầng 2** `> 5` files / đa phân hệ -> bắt buộc `swarm` tool). Chờ User duyệt trừ khi `[auto]`.
3. **Pha 3 — Orchestrate + Create + Goal**:
   - Theo [orchestrate](../orchestrate/SKILL.md) + [create](../create/SKILL.md) + Domain Skills.
   - Tầng 2A (mặc định không `/swarm`): chạy `run_workflow` (`run-workflow/SKILL.md`) fan-out song song; Tầng 2B (khi có `/swarm` hoặc cần Author<->Verifier trên board): gọi `swarm` (`native_swarm/SKILL.md`), pin **`Hydrogen Low`** (`monitor`/`scout`) & **`Hydrogen Medium`** (`author`/`verifier`), `workspace: "share"` cho Author song song / `"inherit"` cho Reader & Verifier, nhúng context Pha 1 + Contract Pha 2 vào `brief`, in `open_board`, giữ `<GOAL>` 100% pass.
4. **Pha 4 — Audit, Land Work & Verify**:
   - Thẩm định diff theo [audit](../audit/SKILL.md) (`/audit` / `/audit mr`).
   - Gộp `workspace: "share"` về nhánh chính trước khi `[done]`; cập nhật `SERVICE_INDEX.md` nếu thêm module/route lớn; chạy **1 lệnh compile/lint/scoped test cuối** trước khi báo cáo kèm link file.
