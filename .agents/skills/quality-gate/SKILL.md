---
name: quality-gate
description: "[check|fix|release|release-fix] 8-pillar Goldfish Swarm gate & perf bench -> Octagon. T: verify, release."
---

# /quality-gate

> `check`/`release` = Read-Only. `fix`/`release-fix` mutate (`tests_after >= tests_before`, respect Frozen Zones). Non-forked `swarm` Goldfish is DEFAULT (opt-out ONLY on `--direct` or `<= 20L` typo/config).

## 1. Modes & Flags
- `check` *(Read-Only)*: `shrink -> audit -> SonarQube + slop-check.py` (diff).
- `fix` *(Write)*: `check` -> 1 batch cuts/fixes -> 1x verify.
- `release` *(alias `audit`, Read-Only)*: 8-pillar Octagon (`>= floor`) + live QA + `.qa/release-gate-history.json` + Radar.
- `release-fix` *(alias `fix-to-pass`, Write)*: `release` -> fix P0 -> re-verify until all `>= floor`.
- Flags: `[path]` | `--all` | `--bench` | `--nfr` | `--direct` | `--mode octagon|hexagon` *(default `octagon`)* | `--floor <N>` *(default `7.5`)*.

## 2. Scope Adapter & Quota
- `<= 20L` or `--direct`: 0 workers. `<= 5` files (`check`/`fix`): `gf-avail-rel` + `gf-sec-obs-ship`.
- `> 5` files, `release`, `release-fix`, or `--nfr`: 4–5 parallel Goldfish + `monitor` (`swarm_monitor`).
- Call `swarm{action:"models"}` first. Pin `Hydrogen Low` (`monitor`/readers) & `Medium` (critics/bench). If Hydrogen `< 15%`: `swarm{action:"model"}` or spawn same-tier equivalent (e.g. `Claude Sonnet 5.5 Low/Medium`).

## 3. Pipeline A (`check` | `fix`)
0. `git status --short`, `git diff --stat`, `git diff --name-only`; Frozen Zones; probe Sonar (`sonar --version`/`auth status`/MCP); record `tests_before` if writing.
1. Run `/shrink` (`scan`; `fix` cuts `Safe` only), `/audit` (Goldfish Swarm; non-frozen UI -> `python -B .agents/skills/ui-design/scripts/slop-check.py <dir>`), `SonarQube` (`sonar analyze secrets` -> MCP -> `sonar list issues`/OWASP).
2. `fix`: edit in 1 batch -> 1x compile/lint/test (`exit 0`, `tests_after >= tests_before`). Report `file://`: **1. Shrink** | **2. Audit & UI** | **3. SonarQube**.

## 4. Pipeline B (`release` | `release-fix` | `--nfr`)
Rubric: [references/octagon-rubric.md](references/octagon-rubric.md). Briefs: [references/goldfish-swarm-dispatch.md](references/goldfish-swarm-dispatch.md). Floor **`>= 7.5` each** (any `< 7.5` = `NO-GO`).
- `gf-avail-rel` (`design_critic`+`codebase_details`+`implementation_readiness`) -> `availability`, `reliability`
- `gf-perf-scale` (`design_critic`+`inventive_catalyst`+`perf_probe.py`) -> `performance`, `scalability`
- `gf-arch-maint` (`comprehension`+`structural`+`zoom_out`+`/shrink scan`) -> `maintainability`
- `gf-sec-obs-ship` (`codebase_details`+`/audit security`+`/shrink weigh`+`SonarQube`) -> `security`, `observability_shipping`
- `gf-ux-visual` (`comprehension`+`/ui-evaluator`, `release`/`release-fix` only; CLI -> DX Craft) -> `ux_visual`
- **Perf probe**: `python -B .agents/skills/quality-gate/scripts/perf_probe.py` (`--process-name <n>`|`--pid <p>`|`--exe <path> --launch`, `--footprint`); idle desktop CPU `<= 10%`.
- **Gate (`egm-synthesizer` rules)**: any worker timeout/error/empty = `not run` -> `NO-GO`. Isolate live runs w/ temp config/non-UAC flags. Run:
  `python -B .agents/skills/quality-gate/scripts/hexagon-gate.py --mode octagon --input <artifact_dir>/scratch/octagon-input.json --history .qa/release-gate-history.json --git-ref <ref> --out-md <artifact_dir>/scratch/report.md --print-html`
- **Outputs**: `release_gate_report.md` (`GO — Sẵn sàng phát hành`|`NO-GO — Chặn phát hành`, Before/After, screenshots, P0), `quality_radar.html` (`generative_ui`, `<= 430px`, embed `<agent-embed src="file:///<artifact_dir>/quality_radar.html"></agent-embed>`; final pass only in `release-fix`), `.qa/release-gate-history.json`.
