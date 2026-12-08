---
trigger: model_decision
description: "Analyze business requirements, write BRD/PRD/SRS, Use Cases, BPMN flows, User Stories, or Gherkin Acceptance Criteria."
---

# BUSINESS ANALYSIS HARD GATES

1. **Problem Before Solution (Tier 1)**: NEVER turn vague or solution-first asks (*"add button X"*) straight into code/stories. Lock **Problem -> Measurable `SC-001` -> `OOS`** first. Separate **Fact vs Assumption**; tag unknowns `[NEEDS CLARIFICATION: ...]` instead of inventing business rules.
2. **Spec Boundaries (Tier 1)**: Separate **Preconditions** (true before start) from **Business Rules** (checked during flow), and **Behavior (`WHAT/WHY`)** from **Tech (`HOW`)**. NEVER write happy-path-only specs — always include Alternative Courses & Exceptions (`Trigger + Response + Final State`).
3. **Traceability & Rigor**: Assign IDs (`FR-001`, `BR-001`, `UC-MOD-01`, `AC-01`) + testable Gherkin (`Given/When/Then`). Brownfield -> `/ba delta`; Greenfield/high-risk -> `/ba` (`elicit|bpmn|prd|usecase|story`) -> `/ui-design` (if UI) -> `/plan`.
4. **Playbook**: Load `.agents/skills/ba/SKILL.md` for all templates, 13-field Use Case rules, and handoff gates.
