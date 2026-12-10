---
name: quality-gate
description: "[check|fix|release|release-fix] Goldfish-default code gate & 6-axis Hexagon Radar. T: verify toàn bộ, release gate."
---

# /quality-gate — Unified Code Gate & 6-Axis Hexagon Release Gate

> **Mode Lock & Goldfish-By-Default**: `check` and `release` are **100% Read-Only** (NEVER edit/delete app code). Only `fix` / `release-fix` mutate code (`tests_after >= tests_before`, never touch Frozen zones). **Goldfish Isolation is DEFAULT** for BOTH Pipeline A (`check`/`fix`) and Pipeline B (`release`/`release-fix`): Phase 2 (`/audit`), Gate Scoring, and `/ui-evaluator` MUST run via fresh non-forked `swarm` workers (`Hydrogen Low/Medium`, zero author chat history; opt-out ONLY on `--direct` or `<= 20L` trivial typo/config diff).
> **Fixed Order**: Code layer ALWAYS runs **`/shrink` -> `/audit` (Goldfish default) -> `SonarQube`** (+ `slop-check.py` if UI diff) before scoring or refactoring.

## 1. Modes
- `check` *(Read-Only default)*: Diff-level 3-in-1 code verification (`shrink -> audit -> SonarQube + slop-check.py`).
- `fix` *(Write, test-locked)*: Run `check` -> apply `Safe` cuts + Clean Code + Sonar fixes in 1 parallel `edit_file` cluster -> 1 final verify.
- `release` *(alias: `audit`, Read-Only)*: Full **6-Axis Hexagon Release Gate** (`0.0–10.0`) with live app visual QA, `GO / NO-GO` verdict, `.qa/release-gate-history.json`, and minimalist inline **Hexagon Quality Radar** (`generative_ui`).
- `release-fix` *(alias: `fix-to-pass`, Write)*: Run `release` -> fix P0 blockers -> re-run live build/test & visual QA until every axis reaches `>= 7.5`.
- Optional flags: target path, `--all` (full-repo `/shrink`), `--floor <N>` (default `7.5`).

## 2. Pipeline A — Code Gate (`check` | `fix`, also feeds Axes 1, 5, 6 of `release`)
0. **Scope (1 Shell Block)**: `git status --short`, `git diff --stat`, `git diff --name-only` per sub-repo; confirm Frozen Gate (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/`, executed migrations); check Sonar (`sonar --version`, `sonar auth status`, or Sonar MCP). Record `tests_before` if writing.
1. **Pha 1 — `/shrink`**: Read [shrink/SKILL.md](../shrink/SKILL.md). Scan dead vars/imports/files, unused deps, clones (`>= 6L`). `fix`: cut `Safe` only; report `Risky`.
2. **Pha 2 — `/audit` + UI Gate**: Read [audit/SKILL.md](../audit/SKILL.md). Check Clean Code, Type Safety, Zero Defensive Redundancy, OWASP/AppSec. If non-frozen UI diff, run `python -B .agents/skills/ui-design/scripts/slop-check.py <changed_dir>`.
3. **Pha 3 — `SonarQube` (3-Tier Fallback)**: T1 `sonar analyze secrets <files>` -> T2 Sonar MCP -> T3 `sonar list issues` or static OWASP fallback.
4. **Pha 4 — 1x Verify & Report**: In `fix`, batch edits -> 1 final compile/lint/scoped test (`exit 0` & `tests_after >= tests_before`). Report 3 sections w/ `file://` links: **1. Shrink** | **2. Audit & UI Gate** | **3. SonarQube**.

## 3. Pipeline B — 6-Axis Hexagon Release Gate (`release` | `release-fix`)
Load [references/hexagon-rubric.md](references/hexagon-rubric.md) before scoring. Supports Desktop Native (Rust/Iced, Tauri, Electron, .NET/WPF), Web/SaaS (React/Next/Angular/Vite), and CLI/Library (Axis 3 adapts to CLI Output & DX).

### Hard-Fail & Anti-Hallucination Laws (NON-NEGOTIABLE)
1. **Floor Gate (`>= 7.5` per axis, NO averaging)**: If 5 axes score `9.5` and 1 axis scores `7.4` -> mandatory **`NO-GO (FAIL)`**.
2. **No Evidence, No Score**:
   - No real build + test run -> Axis 1 (`reliability`) auto-capped **`<= 4.0` (`FAIL`)**.
   - No real app launch + `read_file` visual inspection of screenshots -> Axis 3 (`visual`) auto-capped **`<= 3.0` (`HARD-FAIL`)**. NEVER pass UI on compile alone.
   - No real perf / UX / security / shipping verification -> auto-capped by `scripts/hexagon-gate.py`.
3. **Live Environment Isolation**: System/network/DB apps MUST run with temp config copies or read-only/preview non-UAC flags for screenshots & benchmarks; NEVER mutate user's live system.
4. **Goldfish-By-Default Role Separation**: Builder/Author NEVER self-certifies `PASS`/`GO` in the same context; BOTH `check` and `release` MUST run code/spec review & UI pixel grading via fresh non-forked `swarm` Goldfish workers (`audit` + `ui-evaluator`, `Hydrogen Low/Medium`, Read-Only). Timeout/error = `not run`, never `0 findings`. Lead/Coordinator MUST inspect evidence & screenshots (`read_file`) before signing `GO`.

### Execution Steps & 3 Mandatory Deliverables
1. **Collect Real Evidence (6 Axes)**:
   - Run Pipeline A (`shrink` + `audit` + `Sonar`) + real build/test (`reliability`, `security`, `shipping`).
   - Measure real boot ms, core action ms, binary/bundle weight (`performance`).
   - Launch real app in isolated mode, capture screenshots (Dark/Light, key views, `min_size`/mobile) per [references/hexagon-rubric.md](references/hexagon-rubric.md), copy into `<artifact_dir>`, and inspect every screenshot via `read_file` (`visual` + `usability` states: Busy/Empty/Error/Confirm-Undo).
2. **Compute Verdict & Update History (Deterministic, Token-Lean)**:
   - Write evidence JSON to `<artifact_dir>/scratch/hexagon-input.json` (include `git_ref` from `git describe --tags --always` if inside a Git repo) and run:
     `python -B .agents/skills/quality-gate/scripts/hexagon-gate.py --input <input.json> --history .qa/release-gate-history.json --git-ref <ref> --out-md <artifact_dir>/scratch/report.md --print-html`
   - `--print-html` emits the compact (~3.5 KB JS-rendered) HTML directly to stdout so you write `hexagon_radar.html` in 1 turn without an extra `read_file`.
3. **Emit 3 Deliverables**:
   - **`release_gate_report.md`** (artifact via `write_file` + `ArtifactMetadata{UserFacing:true, RequestFeedback:false}`): Line 1 = **`GO — Sẵn sàng phát hành`** or **`NO-GO — Chặn phát hành`**, 6-axis `Before -> After` evidence table, embedded screenshots, P0 Blockers if `NO-GO`.
   - **Hexagon Quality Radar (`hexagon_radar.html`)**: Read [generative_ui](file:///C:/Users/ACER/.gemini/antigravity/builtin/skills/generative_ui/SKILL.md); save the compact HTML via `write_file` + `ArtifactMetadata{UserFacing:true, RequestFeedback:false}` and embed inline with `<agent-embed src="file:///<artifact_dir>/hexagon_radar.html"></agent-embed>`. Features `Before -> After` score table + multi-version dropdown selector, zero decorative fluff (`<= 430px` tall).
   - **Score History**: `.qa/release-gate-history.json` (versioned + `git_ref` snapshots for version-to-version & GitHub release comparison).
4. **`release-fix` Loop (Render HTML Once Policy)**: Record initial `NO-GO` baseline into `.qa/release-gate-history.json` (no HTML widget on intermediate loops — JSON/Markdown only to save tokens), fix P0 blockers in batched edits, re-verify build/test + live visual capture + `read_file`, then emit **1 final** `Before -> After` HTML Radar when done.
