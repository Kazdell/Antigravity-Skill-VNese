---
trigger: model_decision
description: "When routing code generation, architecture, security, or game modding/reverse engineering tasks to domain skills, shared DNA, or Native Swarm workers."
---

# AGENT & SKILL ROUTING PROTOCOL

> **Goal**: Enforce streamlined Tri-Part Linkage (Domain Role -> Shared DNA -> Skills) and 3-Tier Native Swarm routing for Game Modding, Universal RE, Security, and Software Development.

## 1. Streamlined Routing Workflow

Before mutating code or analyzing binaries, execute in order:

1. **INTENT TRANSPARENCY & RISK ASSESSMENT:**
   - Locate the task within **Goal -> Analyze -> Act -> Observe**.
   - If High-Risk / Irreversible (DB schema migration, public API break, binary patching, kernel driver, file deletion), **HALT AND PROMPT FOR HUMAN APPROVAL GATE** before touching files.

2. **TEAMWORK TIER & ROLE SELECTION:**
   - `<= 5` files (single domain): Execute directly (Tier 0 — Direct Scalpel).
   - `2–3` independent read-only lookups (large input -> small answer only): Use `invoke_subagent` scouts (Tier 1).
   - `> 5` files, multi-domain, multi-layer RE/modding, or Author <-> Verifier workflow: Read `.agents/skills/orchestrate/SKILL.md` and `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md`, then **explicitly invoke the `swarm` tool** (do NOT fall back to `invoke_subagent`) with job-named workers (`re-static`, `re-dynamic`, `mod-author`, `overlay`, `backend`, `frontend`, `verifier`, `monitor`).

3. **DNA & SKILL LOADING (ON-DEMAND ONLY):**
   - Query `.agents/.shared/SHARED_INDEX.md` and `.agents/skills/SKILL_INDEX.md` to locate only the exact standard/skill needed.
   - Read `.agents/skills/<skill-name>/SKILL.md` directly. **Never scan the entire `skills/` directory.**

4. **AUDITABILITY:**
   - Upon completing code/RE mutations, output a concise Audit Trail summary distinguishing `Observed` vs `Inferred` vs `Unknown` (with `evidence_id` / offset verification / compile status).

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
  - **CoT (Bug Fixes / `/debug` / `/mod-debug`)**: Symptom -> 2+ Hypotheses -> Evidence Elimination -> Root-Cause Fix.
  - **ToT (Architecture / `/plan` / `/mod-plan`)**: Evaluate 2–3 candidate approaches (Source Patch Track C vs Internal Hook Track B vs External Overlay Track A) against Stealth/AC Risk, Technical Complexity, and Maintenance Overhead; prune suboptimal paths before coding.

---

## 4. TOOL INVENTORY & DUAL-TRACK MODDING PROTOCOL

Before proposing ANY solution involving Reverse Engineering or Game Modding:
1. **Step 0 — Approach Gate**: Read `.agents/rules/game-modding-external-policy.md` and classify via Decision Flowchart (**Track C** Source Patch -> **Track B** Internal DLL for Kernel AC -> **Track A** External RPM/WPM for No/Medium AC -> **Track D** Kernel/BYOVD). Never default to External on kernel-AC games.
2. **Step 1 — Scan Workspace Tool Inventory**: Check available tools under `Tool\` (e.g., `D:\Modding\Tool\` — `Il2CppDumper`, `Cpp2IL`, `dnSpy`, `de4dot`, `Dumper-7`, `UE4SS`, `GDRE_tools`, `Ghidra`, `x64dbg`, `ReClass.NET`, `SystemInformer`, `frida-env`) or via `bootstrap-reverse.ps1`.
3. **Step 2 — Source Recovery First & AOB-First**: Attempt Source/SDK recovery before binary/memory hooking. Query `OFFSETS_DICTIONARY.md` for existing AOB signatures before full RE; log every new verified signature immediately.
