---
trigger: model_decision
description: "When routing code generation, architecture, security, or game modding/reverse engineering tasks to domain skills, shared DNA, or Native Swarm workers."
---

# AGENT & SKILL ROUTING PROTOCOL

> **Goal**: Enforce streamlined Tri-Part Linkage (Domain Role -> Shared DNA -> Skills) and 3-Tier Native Swarm routing for Game Modding, Universal RE, Security, and Software Development.

## 1. Streamlined Routing Workflow

1. **Risk Gate**: Với thay đổi rủi ro cao / khó đảo ngược (DB migration, breaking API, binary patching, kernel driver, xóa file), **dừng xin duyệt trước** khi sửa.
2. **3-Tier Selection (`Swarm-Only`)**:
   - `<= 5` files (1 domain): Làm trực tiếp (Tier 0 — Direct Scalpel).
   - Cần ủy quyền (Tier 1: `2–3` read-only lookups hoặc Tier 2: `> 5` files / multi-domain / RE đa tầng): **Cấm** dùng `invoke_subagent` (`research`/`self`) và `run_workflow`. Bắt buộc đọc `.agents/skills/orchestrate/SKILL.md` + `native_swarm/SKILL.md` để gọi `swarm` (`re-static`, `re-dynamic`, `mod-author`, `overlay`, `backend`, `frontend`, `verifier`, `monitor`) với model được pin (`Gemini 4 Hydrogen (Low)` cho readers/scouts/monitor, `Gemini 4 Hydrogen (Medium)` cho authors/verifier). Ngoại lệ duy nhất: `browser` subagent cho tương tác webview UI mà Playwright CLI không thay thế được.
3. **On-Demand Lookup**: Tra `.agents/.shared/SHARED_INDEX.md` (nếu có) & `.agents/skills/SKILL_INDEX.md` -> đọc thẳng `.agents/skills/<skill>/SKILL.md` (cấm quét cả `skills/`). Cần recall ADR/gotcha hoặc `file:line` -> `mem0-brain` / `code-index`.
4. **Audit Trail**: Kết thúc kèm tóm tắt trạng thái biên dịch/offset và phân định `Observed` vs `Inferred` vs `Unknown` (`evidence_id`). Không suy đoán business rules hay protocol offsets.

---

## 2. Domain-to-Skill Routing Directory

| Domain | Swarm Worker Role Name | Key Skills (`.agents/skills/`) |
| :--- | :--- | :--- |
| **Game Modding End-to-End** | `coordinator` + Swarm | `mod-master/` (ghim trọn 5 pha cho `/goal` & Native Swarm) |
| **Game Modding Plan & AC** | `re-architect` | `mod-plan/`, `AC_Bypass_Strategy/`, `Project_Architecture_Scaffold/` |
| **Static/Dynamic RE & Dump** | `re-scout`, `re-static`, `re-dynamic` | `mod-dump/`, `Reverse_Engineering_Offsets/`, `static-binary-triage/`, `dynamic-runtime-tracing/` |
| **Universal RE & Reconstruction** | `re-native`, `re-reconstruct` | `reverse-engineer-anything/`, `feature-reconstruction/` |
| **Mod Implementation** | `mod-core`, `mod-ui` | `mod-create/`, `Game_Engine_Math_Overlay/`, `Code_Injection_Internal_Modding/`, `AC_Bypass_Strategy/`, `Java_Swing_Javassist_Modding/` |
| **Mod QA, Offset & Crash Debug** | `offset-verifier`, `debugger` | `mod-test/`, `mod-debug/` |
| **Backend / Full-Stack** | `backend`, `frontend` | `api-patterns/`, `dotnet-backend-patterns/`, `nodejs-backend-patterns/`, `rust-async-patterns/`, `typescript-expert/` |

---

## 3. Execution & Reasoning Standards

- **No Guessing**: Never infer hidden business rules or protocol offsets; verify in codebase/binaries (`OFFSETS_DICTIONARY.md` / REA tools) or ask the User.
- **CoT & ToT Reasoning**:
  - **CoT (`/debug` / `/mod-debug`)**: Symptom -> 2+ giả thuyết -> loại trừ bằng chứng -> sửa gốc.
  - **ToT (`/plan` / `/mod-plan`)**: So 2–3 phương án (Source Patch Track C vs Internal Hook Track B vs External Overlay Track A) theo Stealth/AC Risk, Complexity và Maintenance trước khi code.
  - **Playwright-First Web QA**: Quét `>= 3` màn hình, trang trắng, console/HTTP `>= 400` trên web local/DEV -> chạy `/qa-live-testing` (`sweep`) trước khi gọi `browser` subagent.

---

## 4. TOOL INVENTORY & DUAL-TRACK MODDING PROTOCOL

Before proposing ANY solution involving Reverse Engineering or Game Modding:
1. **Step 0 — Approach Gate**: Read `.agents/rules/game-modding-external-policy.md` and classify via Decision Flowchart (**Track C** Source Patch -> **Track B** Internal DLL for Kernel AC -> **Track A** External RPM/WPM for No/Medium AC -> **Track D** Kernel/BYOVD). Never default to External on kernel-AC games.
2. **Step 1 — Scan Workspace Tool Inventory**: Check available tools under `Tool\` (e.g., `D:\Modding\Tool\` — `Il2CppDumper`, `Cpp2IL`, `dnSpy`, `de4dot`, `Dumper-7`, `UE4SS`, `GDRE_tools`, `Ghidra`, `x64dbg`, `ReClass.NET`, `SystemInformer`, `frida-env`) or via `bootstrap-reverse.ps1`.
3. **Step 2 — Source Recovery First & AOB-First**: Attempt Source/SDK recovery before binary/memory hooking. Query `OFFSETS_DICTIONARY.md` for existing AOB signatures before full RE; log every new verified signature immediately.
