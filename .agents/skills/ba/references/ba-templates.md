# BA Discovery, PRD, Story & Delta Spec Templates (On-Demand)

## 1. Problem Framing (`elicit`)
```markdown
## Problem Framing: <Initiative>
- **Context & Pain**: <Observed facts / real metrics>
- **Concrete Actors**: <Never write generic "User">
- **Measurable Outcome (`SC-001`)**: <Metric + target + timeframe>
- **Out-of-Scope (`OOS`)**: <Explicitly excluded>
- **Facts vs Assumptions**: `| # | Fact/Assumption | Statement | Risk | Verification / Owner |`
```

## 2. BPMN Swimlane (`bpmn` — Mermaid + Gap Analysis)
```mermaid
flowchart LR
  subgraph Actor["Primary Actor"]
    A([Start: Trigger]) --> B[Submit input]
  end
  subgraph System["System"]
    B --> C{Valid & Authorized?}
    C -- No --> E1[Return error + fix guidance]
    C -- Yes --> D[Persist PENDING]
  end
  subgraph Approver["Approver"]
    D --> F{Approve?}
    F -- Reject --> E2[Log reason + notify]
    F -- Approve --> G([Done: APPROVED])
  end
```
Append **Gap Analysis**: `| Step | As-Is | Bottleneck | To-Be | Impact |`.

## 3. JTBD / OST / UXR (`jtbd` | `uxr`)
- **Job**: *When `[trigger]`, I want `[motivation]`, so I can `[outcome]`.*
- **OST**: `Desired Outcome -> Opportunities -> Solutions -> Riskiest Assumptions -> Cheapest Experiment`.
- **Mom Test**: Ask past concrete behavior (*"Walk me through the last failed order"*), NEVER hypothetical futures (*"Would you use X?"*).
- **UXR Checks**: Segment distinct user roles; triangulate quant (funnel/error logs) + qual; apply Nielsen heuristics -> convert every finding into `FR`/`UX` or `DESIGN.md`/`EXPERIENCE.md`.

## 4. PRD / `spec.md` & Stories (`prd` | `story`)
```markdown
# PRD: <Feature> (Status: Draft|Review|Approved | v1.0)
1. **Goal**: Problem | `SC-001` (measurable) | `OOS` (Non-Goals).
2. **Actors & Key Entities**: Roles/perms | Domain entities & state lifecycles (no SQL DDL).
3. **Requirements**: `FR-001 [P1/MVP]: System MUST ...` | `BR-001: <invariant/formula>` | `[NEEDS CLARIFICATION: ...]`.
4. **NFR & Risks**: Latency/Security/Audit/Compliance (quantified) | `| Risk | Impact | Mitigation |`.
5. **MVP Stories (`P1/P2/P3`)**:
   - **US-01 [P1]**: As `<Actor>`, I want `<action>`, so that `<measurable value>`.
   - **UI States** *(if UI)*: Empty | Loading | Error.
   - `AC-01.1` (Happy): **Given** ... **When** ... **Then** ...
   - `AC-01.2` (Validation/BR): **Given** ... **When** ... **Then** `<error code + message + unchanged state>`.
   - `AC-01.3` (Edge/Auth/Timeout): **Given** ... **When** ... **Then** ...
6. **RTM**: `| SC | FR/BR | UC/US | AC | Status |`
```

## 5. Delta Spec (`delta` — Brownfield)
```markdown
# Delta Spec: <Change ID>
1. **Proposal**: Why | Impacted Scope (Modules/Screens/APIs/Roles) | `OOS`.
2. **Delta Behavior**:
   - **ADDED**: `FR-NEW-01` (MUST) + Gherkin `AC`.
   - **MODIFIED**: `FR-OLD-02` (Before -> After MUST) + Gherkin `AC`.
   - **REMOVED**: `FR-DEL-01` (reason + backward-compat note).
3. **Impact & Breaking Check**: Data/Migration | API (Breaking/Additive) | UI (Frozen DS?) | RBAC/Audit | `[NEEDS CLARIFICATION]`.
```
**Ban**: Technical stories (*"As a dev, I want an API..."*); vague adjectives (*"fast"*, *"friendly"* -> use `<300ms`, WCAG AA).
