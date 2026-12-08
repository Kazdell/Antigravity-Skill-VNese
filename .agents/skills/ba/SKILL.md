---
name: ba
description: "[elicit|bpmn|jtbd|uxr|prd|usecase|story|delta] BA discovery, BPMN, PRD, Use Case, Gherkin. T: làm BA, PRD, SRS."
---

# /ba — Business Analysis, Discovery & Spec-Driven Contracts (SDD)

> **Core Discipline** (`.agents/rules/business-analysis.md`): Challenge solution-first asks -> lock **Problem -> Measurable `SC-001` -> `OOS`** first. Separate **Fact vs Assumption** (`[NEEDS CLARIFICATION: ...]`), **Behavior (`WHAT/WHY`) vs Tech (`HOW`)**, and **Preconditions vs Business Rules**. NEVER emit happy-path-only specs.

## 1. Modes
- `elicit` *(Discovery default)*: Decode repo/docs (`<= 3` reads) -> Problem Framing, Stakeholder Map, Fact/Assumption, `ask_question` (3–5 sharp questions w/ `(Recommended)`).
- `bpmn`: Mermaid Swimlane/Flowchart **As-Is vs To-Be**, Pool/Lane, triggers, XOR/AND gateways, exception paths, Gap Analysis table.
- `jtbd`: Jobs-to-be-Done, Opportunity Solution Tree (`Outcome -> Opportunity -> Solution -> Riskiest Assumption`), Mom Test, RICE/MoSCoW.
- `uxr`: Anti-bias research/interview guide (no leading *"do you like X?"*), triangulation, UX Heuristics -> `FR`/`UX` list.
- `prd`: Product/Epic Behavior Spec (`SC-001`, `OOS`, RFC-2119 `FR-001`, `BR-001`, `NFR`, Entities, `[NEEDS CLARIFICATION]`, RTM).
- `usecase`: 13-field IIBA/Cockburn Use Case + C1–C20 self-check. Load [use-case-13-fields.md](./references/use-case-13-fields.md).
- `story`: Slice approved PRD/Epic into independent MVP User Stories (`P1/P2/P3`) + Gherkin `Given/When/Then` (happy + edge/error + UI 3 states).
- `delta` *(Brownfield default)*: Compact change spec (`Proposal` + `ADDED/MODIFIED/REMOVED` Gherkin + `Breaking Impact` + `RTM`) without rewriting legacy docs.

## 2. Execution Protocol
1. **Discovery (`elicit|bpmn|jtbd|uxr`)**:
   - Read existing repo/`docs/ba/` (`<= 3` steps) to avoid redundant questions.
   - If user jumps to solution (*"add Excel button"*), step back to real JTBD & measurable impact.
   - Use `ask_question` (max 3–5) to lock: concrete Actors, business/legal constraints, `SC-001`, `OOS`. Tag unresolved items `[NEEDS CLARIFICATION: ... | Owner]`.
   - Load [ba-templates.md](./references/ba-templates.md) for templates. Offer saving to `docs/ba/<slug>-discovery.md`.
2. **Use Case (`usecase`) Scope & 13 Fields**:
   - **Coffee-Break Test**: Actor completes meaningful goal in 1 sitting (too small -> merge/`Includes`; too big -> split).
   - **Sea-Level**: Exactly **1 concrete Primary Actor** (NEVER `"User"`), **1 Goal**, **1 Session**. Name = **Verb + Object** (NEVER *Manage/Handle/Process/Quản lý*).
   - Mandatory 13 fields: `1.ID (UC-MOD-01)` | `2.Name` | `3.History` | `4.Actors (Primary+Secondary)` | `5.Description (WHY/WHAT/OUTCOME)` | `6.Preconditions` | `7.Postconditions (System State)` | `8.Priority` | `9.Frequency (volume/peak)` | `10.Normal Course (Actor<->System, 0 if/else)` | `11.Alternative Courses (UC-XX.AC.N)` | `12.Exceptions (UC-XX.EX.N: Trigger+Response+Final State covering validation/BR/auth/timeout/concurrency/network)` | `13.Includes/NFR/Assumptions/[TBD-N]`.
3. **PRD / Story / Delta (`prd|story|delta`)**:
   - Load [ba-templates.md](./references/ba-templates.md). Assign traceability IDs (`FR-001`, `BR-001`, `UC-MOD-01`, `AC-01`).
   - Stories with UI MUST specify `Empty / Loading / Error` states for `/ui-design`.
   - Brownfield changes MUST prefer `delta` so Dev/QA diff behavior in seconds.

## 3. Handoff Gate (-> `/ui-design` or `/plan`)
- [ ] All requirements carry IDs (`FR`/`BR`/`UC`/`AC`) + testable Gherkin criteria.
- [ ] Zero silent assumptions (every gap tagged `[NEEDS CLARIFICATION]`).
- [ ] Preconditions separated from Business Rules; Alternative & 6 Exception classes covered.
- [ ] Spec vs Prototype conflicts listed explicitly if both exist.
