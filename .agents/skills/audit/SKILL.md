---
name: audit
description: "[mr|security|goldfish|fix|clean] Goldfish-default diff/MR, OWASP & Clean Code. T: review PR, audit, goldfish."
---

# /audit — Code Review, MR Gate, Security & Clean Code

> **Mode & Goldfish Lock**: Only `fix`/`clean` edit code; others = **Read-Only**. **Goldfish Isolation (fresh non-forked `swarm`, `Hydrogen Low/Medium`, zero Author history) is DEFAULT** for all modes (opt-out ONLY on `--direct`/`--no-goldfish` or `<= 20L` typo/config diff). Full suite -> `/quality-gate`.

## 1. Modes & References *(load on-demand)*
- `default`: `git diff` + Frozen Gate + Goldfish review + 1x compile/lint.
- `mr [lite|deep]`: Read-Only Git; `deep` loads [references/mr-checklist-deep.md](./references/mr-checklist-deep.md) + [references/mr-report-format.md](./references/mr-report-format.md).
- `security`: Loads [references/owasp-2025-cwe-checklist.md](./references/owasp-2025-cwe-checklist.md) (+ `../llm-security-auditor/SKILL.md` for AI/MCP, `../skill-supply-chain-scanner/SKILL.md` for external skills).
- `goldfish`: Explicit fresh-eyes review (§4). 5-stage Design Doc -> `/egm-review`.
- `fix` | `clean`: Goldfish first -> surgical `edit_file` via [references/clean-code-standards.md](./references/clean-code-standards.md) + 1x compile/lint (re-check Goldfish if `> 5` files).

## 2. Default & MR Execution
- **Default**: `git status --short` + `git diff --stat` -> verify Frozen Zones -> Goldfish Swarm (§4) checking Zero Defensive Redundancy, AppSec, Architecture -> 1x verify at service root (`0` errors).
- **MR (`mr [lite|deep]`)**: Ban `git checkout`/`switch`/`stash`. List commits/files (`git log <base>..<head> --no-merges --format='%h %an %ad %s' --date=short`, `git diff --name-only --diff-filter=ACMR`). If `> 400L`, pipe `git diff` to `python -B scripts/pr_analyzer.py --stats`; verify `git blame -L` & merge `git diff-tree --cc`. `lite`: Frozen Zones, Security/Boundary, Async/Perf/Leaks (N+1, TOCTOU, No-Op, Over-Broad Reads, Async Waterfalls), Clean Code.

## 3. Security & Fix
- **Security**: Emit `OWASP/AISVS ID | CWE | Severity | file:line | Fix` (AISVS `AC.4/7/8/12/13.3` if AI/MCP/CI).
- **Fix/Clean**: Strip AI comment slop or flatten Guard Clauses / Deep Modules / remove defensive redundancy without touching Frozen Zones; remove self-introduced unused imports; 1x verify.

## 4. Goldfish Protocol & Output Diet
1. **Isolation**: Spawn 1–3 fresh `swarm` workers (**OMIT `fork`**, `workspace:"inherit"`, Read-Only) w/ ONLY target paths/`git diff` + criteria. Pin `goldfish-comprehension` (`Hydrogen Low`, Paraphrase-First 2–5 sentences -> unintelligible = `🔴 Blocker`), `goldfish-critic` (`Hydrogen Medium`, edge/race/sec/YAGNI vs real code), optional `goldfish-readiness` (`Medium`).
2. **Zero-Findings Guard & Chat Diet**: Timeout/error -> retry 1x -> else mark **`not run`** (never `0 findings`). **Chat output**: Verdict + `Reviewer Status (completed|not run)` + top `<= 5` `🔴 Blocker` / `🟡 Major` (`file:line`); if `> 5` findings, put full table in an Artifact.





