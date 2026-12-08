---
name: master
description: "E2E pipeline: ba/ui-design -> plan -> orchestrate/create -> quality-gate. T: làm trọn gói, end-to-end."
---

# /master — Unified End-to-End Delivery Pipeline

0. **Pha 0 — BA & UI Gate *(when requirements are raw or UI screens needed)***:
   - Unclear domain/epic -> [ba](../ba/SKILL.md) (`elicit|bpmn|prd|usecase|delta`) to lock `FR`/`BR`/Gherkin `AC`.
   - New/redesigned UI -> [ui-design](../ui-design/SKILL.md) (`discover|system|extract`) to lock `DESIGN.md` & `EXPERIENCE.md` (`Frozen DS > DESIGN.md`).
1. **Pha 1 — Context, Reframe & Interview**:
   - Read `.agents/state/SERVICE_INDEX.md` + `mem0-brain` ([code-index](../code-index/SKILL.md)) to locate files/APIs in `<= 3` steps; identify Domain Skills.
   - Scan blind spots via [reframe](../reframe/SKILL.md) (stack, contract, Frozen zones, YAGNI).
   - Resolve open decisions via `ask_question` (`(Recommended)` first; skip already-known facts or if `[skip-interview]`).
2. **Pha 2 — Plan & Contract (`implementation_plan.md`)**:
   - Follow [plan](../plan/SKILL.md): Blast Radius, **Collision Filter (`DEC-01`)**, disjoint file ownership, Boundary Contract, shared hotspots, `OOS`, Tier (`0`: `<=5` files direct | `1`: read-only scouts | `2`: `>5` files/multi-domain -> `swarm`). Wait approval unless `[auto]`.
3. **Pha 3 — Orchestrate + Create + Goal**:
   - Execute via [orchestrate](../orchestrate/SKILL.md) + [create](../create/SKILL.md) + Domain Skills (UI pairs `/ui-design during` + `/frontend-engineering`).
   - Tier 1/2 (`Swarm-Only`, ban `invoke_subagent`/`run_workflow`): call `swarm{action:"models"}`, pin `Gemini 4 Hydrogen (Low)` (`monitor`/`narrator`/`scout`) & `Gemini 4 Hydrogen (Medium)` (`author`/`verifier`), `workspace:"share"` (parallel authors) / `"inherit"` (readers & verifier), embed Pha 0–2 contract in `brief`, print `open_board`.
4. **Pha 4 — Quality Gate, Land & Verify**:
   - Merge `workspace:"share"` before `[done]`; run [quality-gate](../quality-gate/SKILL.md) (`/shrink` -> `/audit` -> `SonarQube`, plus `/ui-design polish` for UI). For pre-release/shipping builds, finish with `/quality-gate release` (6-axis Hexagon Gate `>= 7.5` + Radar).
   - Update `SERVICE_INDEX.md` if major routes/modules added; run **1 final compile/lint/scoped test**; report w/ `file://` links.
