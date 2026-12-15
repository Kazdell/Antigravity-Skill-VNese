# Implementation Plan Template (`implementation_plan.md`)

```markdown
# Implementation Plan: [Target]

## 1. Blast Radius & Dispatch
- **Modules & Files**: [paths]
- **Boundary Contract**: [DTO / Schema / API / Error codes]
- **Dispatch**: [Tier 0 Direct | Tier 1 Scouts (Low) | Tier 2 Native Swarm (Low+Medium)]
- **Out-of-Scope (OOS)**: [excluded work]

## 2. Shared Hotspots (if any)
| Repo | Path | Op (Additive/Modify) | Anchor & Change | Task |
| --- | --- | --- | --- | --- |

## 3. Input Conflicts (Spec vs Prototype, if UI)
| Screen/Element | Prototype | Spec/SRS | Resolution |
| --- | --- | --- | --- |

## 4. Atomic WBS (<50L/step)
- [ ] **Step 1**: [Data/Schema/Config] -> [Verify]

## 5. Verification Plan (1x at end)
- `[exact lint/compile/scoped-test command]`
```
