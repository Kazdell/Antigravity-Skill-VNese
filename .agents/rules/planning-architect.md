---
trigger: model_decision
description: "Design architecture, plan projects, resolve Spec vs Prototype conflicts, or design APIs/schemas."
---

# PLANNING & ARCHITECTURE

1. **Simplicity & Collision Filter**: State assumptions & tradeoffs; prefer existing structures over new tables/layers; ban single-use traits/interfaces or speculative config. Lock architectural decisions (`DEC-01`.. referenced by tasks) ONLY where two independent coders could pick incompatible approaches.
2. **BA & UX Handoff Gate**: Unclear requirements -> `/ba` (`prd`/`delta`) to lock `FR`/`BR`/Gherkin `AC` before `plan.md`. New UI screens -> `/ui-design` (`discover`/`system`) to lock `DESIGN.md` + `EXPERIENCE.md` before component design.
3. **Atomic WBS & Contract-First**: Lock DTO/Struct/DB Schema/API Contract first. Split into `< 50`-line steps: `[Action File/Layer] -> [Verify Criteria]`.
4. **Spec vs Prototype Precedence**:
   - Layout, component placement/type, grid, labels -> **Approved Prototype**.
   - Data, validation, permissions, messages, business flow -> **SRS/Spec**.
   - Implementation, base components, tokens -> **Design System & repo conventions**.
   - List all Spec/Prototype/Code conflicts upfront under **Input Conflicts** before coding.
5. **Contention, OOS & Read-Proof**: List shared hotspot files (`*.routes.*`, `api.providers.*`, menu/access, migration master, i18n) and **Out-of-Scope (OOS)**; NEVER mark unread docs as read (write `"unread"`).
