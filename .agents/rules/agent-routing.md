---
trigger: model_decision
description: "When routing code generation, architecture, security, or multi-domain tasks to domain skills, shared DNA, or Native Swarm workers."
---

# AGENT & SKILL ROUTING PROTOCOL

> **Goal**: Enforce streamlined Tri-Part Linkage (Domain Role -> Shared DNA -> Skills) and 3-Tier Teamwork routing without dead-path lookups.

## 1. Streamlined Routing Workflow

For non-trivial coding, architecture, or QA/review tasks, execute BEFORE mutating code:

1. **INTENT TRANSPARENCY & RISK ASSESSMENT:**
   - Locate the task within **Goal -> Analyze -> Act -> Observe**.
   - If High-Risk / Irreversible (DB schema migration, public API break, design system change, file deletion), **HALT AND PROMPT FOR HUMAN APPROVAL GATE** before touching files.

2. **TEAMWORK TIER & ROLE SELECTION:**
   - `<= 5` files (single domain): Execute directly (Tier 0).
   - `2–3` independent read-only lookups: Use `invoke_subagent` scouts (Tier 1).
   - `> 5` files, multi-domain, or Author <-> Verifier workflow: Load built-in `swarm` (`native_swarm`) or `/orchestrate` skill and assign job-named workers (`backend`, `frontend`, `qa-analyst`, `verifier`, `monitor`).

3. **DNA & SKILL LOADING (ON-DEMAND ONLY):**
   - Query `.agents/.shared/SHARED_INDEX.md` (if present) and `.agents/skills/SKILL_INDEX.md` to locate only the exact standard/skill needed.
   - Read `.agents/skills/<skill-name>/SKILL.md` directly. **Never scan the entire `skills/` directory.**
   - For familiar repos, project ADRs/gotchas recall, or hybrid `file:line` lookup, load `.agents/skills/mem0-brain/SKILL.md` (or `.agents/skills/code-index/SKILL.md`).

4. **AUDITABILITY:**
   - Upon completing code mutations, output a concise Audit Trail summary with verified lint/compile/test status.

---

## 2. Execution Standards

- **No Guessing**: Never infer hidden business rules or undocumented API contracts; verify in codebase/specs or ask the User.
- **CoT & ToT Reasoning**:
  - **CoT (Bug Fixes / `/debug`)**: Symptom -> 2+ Hypotheses -> Evidence Elimination -> Root-Cause Fix.
  - **ToT (Architecture / `/plan`)**: Evaluate 2–3 candidate approaches against Complexity, Risk, and Maintenance; prune suboptimal paths before coding.
## 3. Authorized Security & RE Skill Routing (`security` Branch)

| Nhiệm vụ | Skill / Rule cần nạp ngay |
| --- | --- |
| Khởi tạo phạm vi ủy quyền / Safe Harbor | `.agents/skills/roe/SKILL.md` + `bounty-roe-and-scope.md` |
| Điều phối Bug Bounty / WAPT 6 pha | `.agents/skills/bb-master/SKILL.md` (`bb-recon`, `bb-web-api-hunt`, `bb-chain-builder`, `bb-triage-validator`, `bb-report-writer`) + `bounty-validation-discipline.md` |
| Phân tích tĩnh binary / APK / Electron / WASM / firmware | `.agents/skills/static-binary-triage/SKILL.md` + `reverse-engineer-anything/SKILL.md` |
| Quan sát runtime / HAR / PCAP / Frida / CDP | `.agents/skills/dynamic-runtime-tracing/SKILL.md` + `runtime-and-capture-safety.md` |
| Kiểm toán mã nguồn OWASP / LLM / MCP / Supply-Chain | `.agents/skills/audit/SKILL.md`, `llm-security-auditor`, `skill-supply-chain-scanner` |
