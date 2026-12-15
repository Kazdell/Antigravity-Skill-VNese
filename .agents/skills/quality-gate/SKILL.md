---
name: quality-gate
description: "[check|fix|release|release-fix] Goldfish-default code gate & 6-axis Hexagon Radar. T: verify toàn bộ, release gate."
---

# /quality-gate — Code Gate & 6-Axis Release Gate

> **Mode Lock & Goldfish Default**: `check` & `release` = **Read-Only**. Only `fix`/`release-fix` mutate (`tests_after >= tests_before`, respect Frozen Zones). **Goldfish Isolation (non-forked `swarm` `Hydrogen Low/Medium`) is DEFAULT** for `/audit`, Gate Scoring & `/ui-evaluator` (opt-out ONLY on `--direct` or `<= 20L` trivial typo/config). Fixed order: **`/shrink` -> `/audit` -> `SonarQube`**.

## 1. Modes & Flags
- `check` *(Read-Only)*: Diff 3-in-1 (`shrink -> audit -> SonarQube + slop-check.py`).
- `fix` *(Write, test-locked)*: `check` -> batch `Safe` cuts + fixes -> 1x verify.
- `release` *(alias: `audit`, Read-Only)*: 6-Axis Hexagon Gate (`0.0–10.0`) + live visual QA + `GO/NO-GO` + `.qa/release-gate-history.json` + HTML Radar.
- `release-fix` *(alias: `fix-to-pass`, Write)*: `release` -> fix P0 blockers -> re-verify until all axes `>= 7.5`.
- Flags: `[path]`, `--all` (full-repo `/shrink`), `--floor <N>` (default `7.5`).

## 2. Pipeline A — Code Gate (`check` | `fix`)
0. **Scope (1 block)**: `git status --short`, `git diff --stat`, `git diff --name-only`; confirm Frozen Zones; probe Sonar (`sonar --version`, `sonar auth status`, or MCP); record `tests_before` if writing.
1. **`/shrink`**: Load [shrink/SKILL.md](../shrink/SKILL.md); scan dead code/deps/clones (`>= 6L`); `fix` cuts `Safe` only.
2. **`/audit` + UI Gate**: Load [audit/SKILL.md](../audit/SKILL.md) (Goldfish Swarm); if non-frozen UI diff, run `python -B .agents/skills/ui-design/scripts/slop-check.py <changed_dir>`.
3. **`SonarQube` (3-tier)**: `sonar analyze secrets <files>` -> Sonar MCP -> `sonar list issues` / static OWASP fallback.
4. **1x Verify & Report**: `fix` edits in 1 batch -> 1 compile/lint/test (`exit 0`, `tests_after >= tests_before`). Emit `file://` sections: **1. Shrink** | **2. Audit & UI Gate** | **3. SonarQube**.

## 3. Pipeline B — 6-Axis Hexagon Release Gate (`release` | `release-fix`)
Load [references/hexagon-rubric.md](references/hexagon-rubric.md). Floor **`>= 7.5` per axis** (any `< 7.5` = `NO-GO`).
- **Evidence Caps**: No real build+test -> `reliability <= 4.0`; no live app launch + `read_file` screenshots -> `visual <= 3.0`; Goldfish timeout/error = `not run` (never `0 findings`). Isolate live runs w/ temp configs or non-UAC preview flags.
- **Run**: Collect 6-axis evidence (boot/action ms, size, screenshots across Dark/Light/views/min-size -> `read_file`) -> write `<artifact_dir>/scratch/hexagon-input.json` (w/ `git_ref`) -> run:
  `python -B .agents/skills/quality-gate/scripts/hexagon-gate.py --input <input.json> --history .qa/release-gate-history.json --git-ref <ref> --out-md <artifact_dir>/scratch/report.md --print-html`
- **3 Deliverables**:
  1. `release_gate_report.md` (`ArtifactMetadata{UserFacing:true, RequestFeedback:false}`): Line 1 `GO — Sẵn sàng phát hành` | `NO-GO — Chặn phát hành` + Before/After table + screenshots + P0 blockers.
  2. `hexagon_radar.html` (`generative_ui` `<= 430px` tall, `ArtifactMetadata{UserFacing:true, RequestFeedback:false}`): embed `<agent-embed src="file:///<artifact_dir>/hexagon_radar.html"></agent-embed>`.
  3. `.qa/release-gate-history.json`. (`release-fix`: emit HTML once at final pass; use JSON/MD only on intermediate loops.)
