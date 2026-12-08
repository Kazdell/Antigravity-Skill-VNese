---
trigger: model_decision
description: "Fix bugs, analyze errors, investigate issues, run tests, or troubleshoot code."
---

# DEBUG HARD GATES

1. **Sherlock (`<= 3` Files)**: Read ONLY the direct call chain `Handler -> Service -> Repository` (`<= 3` files). NEVER sprawl BE<->FE, grep unrelated modules, or run OS/port commands (`Get-Process`, `Get-NetTCPConnection`). Missing input params -> STOP & ask.
2. **Test Guard**: Follow `testing-mandatory.md` — never auto-run unit tests; 1 compile/scoped check at BE service root only when BE edited.
3. **Surgical Fix & 3-Strike Stop**: Isolate root cause -> patch via `edit_file` (no symptom hacks/defensive bloat) -> clean self-added logs/imports -> verify. **3 consecutive failed fixes** on same symptom -> **STOP**, question contract/architecture with User.
4. **Report**: `[Bug] -> [Root Cause] -> [Fix] -> [Prevention]`.
