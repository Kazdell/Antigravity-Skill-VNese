---
name: plan
description: "Architecture plan, Blast Radius, Collision Filter & WBS (<50L). T: lập kế hoạch, plan."
---

# /plan — Architecture & Atomic Plan

1. **No Mutation**: Survey/read only until User approves plan.
2. **Socratic + Stability Gate**: Ask `<= 3` crisp questions only for true ambiguity. Check open runtime lag, flaky transport, or failing audits before planning scale-up batches/concurrency; surface Human-Ops cost.
3. **3-Tier Allocation**: Explicitly declare Tier `0` (Direct `<=5` files), Tier `1` (Swarm Scouts `Hydrogen Low`), or Tier `2` (`swarm` `Hydrogen Low/Medium`; ban `invoke_subagent`/`run_workflow`).
4. **Read-Proof & Precedence**: Never mark unread docs read (`"unread"`). Layout/Placement -> Approved Prototype; Data/Validation/AuthZ -> Spec/SRS; Components/Tokens -> Design System.
5. **Goldfish Spec Gate (`>5` files / major arch)**: Run `/audit goldfish` (non-forked `swarm`) or `/egm-review` before locking design.
6. **Deliverable**: Write `implementation_plan.md` using [references/plan-template.md](./references/plan-template.md) (`Blast Radius & OOS`, `Collision Filter DEC-01`, `Shared Hotspots`, `Atomic WBS <50L`, `1x Verify`).
