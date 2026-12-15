---
name: handover
description: "Pack session handover (git, progress, ADR) + next prompt. T: bàn giao, handover, kết phiên."
---

# /handover — Session Handover Pack

1. **Collect State (1 batch)**: Run `git status --short` + branch per touched sub-repo; confirm latest build/lint/test result.
2. **Write Artifact**: Save `handover-YYYY-MM-DD.md` in the active artifact dir (or repo `docs/handover/` if present) using [references/handover-template.md](./references/handover-template.md).
3. **Emit Starter Prompt**: Print the concise next-chat starter prompt with absolute `file://` path to the handover artifact.
