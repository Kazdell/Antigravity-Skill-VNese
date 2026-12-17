# Goldfish Swarm Dispatch

`swarm{action:"add"}`: **OMIT `fork`**, `workspace:"inherit"`, Read-Only (`<OUT>` = `<artifact_dir>/scratch`).

## Preamble
```
Goldfish reviewer: zero prior context, READ-ONLY (write only <OUT>/<worker>.md).
Step 0: read_file ~/.gemini/config/plugins/egm/agents/<file>.md (fallback: inspect code strictly on first principles if absent).
Paraphrase-First: restate <TARGET> runtime/scope in 3 lines first (else "comprehension FAIL").
Zero-Findings Guard: every claim needs file:line or command output; missing check = "not run".
Output <= 8.8KB + JSON: {"<pillar>":{"score":N,"evidence":"...","gap":"..."}}. Ping @coordinator [done].
```

## Workers
- **`gf-avail-rel`** (`Medium`): `design_critic.md`, `codebase_details.md`, `implementation_readiness.md`. Scope: `availability` (launch/recovery, OS lock, child kill, no hang) + `reliability` (real build+test `exit 0`, zero panic, atomic write). Cap `reliability<=4.0` if no build+test.
- **`gf-perf-scale`** (`Medium`): `design_critic.md` (Scale), `inventive_catalyst.md` (TRIZ). Scope: `performance` + `scalability` (O(n^2), unbounded cache/state, concurrency). Run `python -B .agents/skills/quality-gate/scripts/perf_probe.py` (`--process-name`/`--pid`/`--exe --launch`, `--footprint`). Cap `performance<=5.0` if unmeasured; `<=6.5` if idle desktop CPU `>10%`.
- **`gf-arch-maint`** (`Low`): `comprehension.md`, `structural.md`, `zoom_out.md` + `/shrink scan`. Scope: `maintainability` (god-files `>800L`, suppressions, layering, test skew, dead code/clones).
- **`gf-sec-obs-ship`** (`Low`; `Medium` if auth/MCP diff): `codebase_details.md` (Observability) + `/audit security` + `/shrink weigh` + `SonarQube`. Scope: `security` (secrets/OWASP/sandbox; `<=5.0` if unscanned) + `observability_shipping` (diagnostic logs, `0` warnings, packaging, zero `.map`; `<=6.0` on gaps).
- **`gf-ux-visual`** (`Medium`, `release`/`release-fix`): `comprehension.md` (UX) + `/ui-evaluator`. Launch isolated app -> `PrintWindow`/Playwright PNG -> `read_file` -> pixel telemetry + UX states (`<=3.0` if no `read_file` PNG). CLI/lib: DX Craft.
- **`monitor`** (`Low`): load `swarm_monitor`; watch stalls; Read-Only.

## Synthesis & Quota
Check `swarm{action:"models"}` first; switch via `swarm{action:"model"}` or same-tier fallback (`Claude Sonnet 5.5 Low/Medium`) if Hydrogen `< 15%`. Timeout/empty = `not run` -> `NO-GO` (retry 1x max). Merge 8 JSONs + `goldfish_workers` into `octagon-input.json` -> `hexagon-gate.py --mode octagon`.
