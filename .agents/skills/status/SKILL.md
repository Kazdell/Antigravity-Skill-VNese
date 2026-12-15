---
name: status
description: "Quick workspace status (git, diff, swarm, task). T: status, tiến độ hiện tại."
---

# /status — Workspace, Swarm & Session Status

1. **Gather (1 batch)**: `git status --short` + `git log -n 3 --oneline`; check `manage_task{Action:"list"}` or `swarm{action:"status"}` (only if active `/swarm`); check latest `handover-*.md` / `implementation_plan.md` if present.
2. **Output (`<= 6` lines max)**: `Branch & dirty | Running tasks/swarm | Next step`.
3. **Post-Compact Re-Anchor** *(after `/compact` or `/status re-anchor`)*: Emit 4-line anchor: `Branch/Diff | Active Plan | RoE (.agents/state/RoE.md if any) | Pending Verify`.
