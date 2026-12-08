# Use Case 13-Field Standard & C1–C20 Self-Check (On-Demand)

## 1. 13-Field Schema
```markdown
## UC-<MOD>-<NN>: <Active Verb + Object (3–7 words)>
1. **ID**: `UC-<MOD>-<NN>`
2. **Name**: <Verb + Object; NEVER Manage/Handle/Process>
3. **History**: Created: `<Name>` (`YYYY-MM-DD`) | Updated: `<Name>` (`YYYY-MM-DD`)
4. **Actors**: Primary: `<Concrete Role, NEVER "User">` | Secondary: `<External Systems/Roles>`
5. **Description**: <2–3 sentences: WHY (trigger) + WHAT (core action) + OUTCOME>
6. **Preconditions** *(boolean truths BEFORE start)*: 1. <Verifiable state, never "System is ready">
7. **Postconditions** *(final system state AFTER success, not actions)*: 1. <State persisted + side-effects>
8. **Priority**: `Must | Should | Could` — <1-line business rationale>
9. **Frequency**: `<Quantified volume + peak, e.g. ~500/day, peak 100/hr>`
10. **Normal Course** *(Actor <-> System alternating, 0 if/else, 0 loops, present active)*:
    1. `<Primary Actor>` initiates ...
    2. System validates `BR-01` and responds ...
11. **Alternative Courses** *(different path, SAME goal achieved)*:
    - `UC-XX.AC.1 — <Name>`: At step `Y`, if `<cond>`: `Ya.` ... `Yb.` System ... -> rejoin step `Z`.
12. **Exceptions** *(failure — goal NOT achieved; cover Validation, BR, Auth, External Timeout, Concurrency, Network)*:
    - `UC-XX.EX.1 — <Type>`: **Trigger**: At step `Y`, `<error>`. **Response**: `<specific error + recovery/rollback>`. **Final State**: `<state unchanged>`.
13. **Includes / BR / NFR / Assumptions / Notes**:
    - Includes: `<UC-PAY-01 at step 4 | None>` | BRs: `BR-01..` | NFR: `<p95/RBAC/Audit>`
    - Assumptions *(separate from Preconditions)* | Notes: `[TBD-1] <Q> | Owner | Due | Status`
```

## 2. Self-Check (`C1–C20`)
- **Scope (`C1–C5`)**: C1 Coffee-Break Test | C2 Sea-Level (1 goal) | C3 1 concrete Primary Actor | C4 Verb+Object name | C5 Not a click-by-click UI wireframe.
- **Conditions (`C6–C10`)**: C6 Testable Preconditions | C7 Preconditions != Business Rules | C8 Postconditions = end state | C9 Quantified Frequency | C10 Description has WHY/WHAT/OUTCOME.
- **Flows (`C11–C16`)**: C11 Actor<->System boundary steps | C12 Zero `if/else` or loops in Normal Course | C13 1 action/step, active present | C14 Alt specifies branch `Y` & rejoin `Z` | C15 Exceptions have Trigger+Response+Final State | C16 All edge/failure classes covered.
- **Integration (`C17–C20`)**: C17 Shared sub-flows in `Includes` | C18 Special Reqs = NFR only | C19 Assumptions != Preconditions | C20 Gaps tagged `[TBD-N]` + Owner.
