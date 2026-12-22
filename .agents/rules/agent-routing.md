---
trigger: model_decision
description: "Route natural user intents (verify all, UI/UX, BA, security, debug, plan, multi-domain) to skills or Native Swarm."
---

# AGENT & SKILL ROUTING

1. **Risk Gate**: High-risk / irreversible changes (DB migration, breaking API, Design System edits, file deletion) -> **STOP & ask approval** first.
2. **Direct Intent -> Skill Map** *(read target `SKILL.md` directly; NEVER scan `skills/`)*:
   - Release gate, 8-pillar (octagon)/6-axis app scoring, perf/availability/reliability/scalability/maintainability/observability audit, pre-ship audit, radar ("chấm 8 trục", "tám trục", "đo hiệu năng", "kiểm duyệt phát hành", "trước khi bán") -> `quality-gate` (`release`/`--nfr` 5 parallel Goldfish Swarm workers default, Read-Only / `release-fix` if fix asked)
   - Verify/check all, pre-commit/merge full review -> `quality-gate` (`check` Goldfish Swarm default, Read-Only unless `fix`)
   - End-to-end full delivery -> `master` (`ba`/`ui-design` -> `plan` -> `orchestrate`/`create` -> `quality-gate`)
   - Independent UI scoring, pixel-only visual audit, before/after UI comparison ("chấm điểm UI", "đánh giá UI độc lập", "so sánh giao diện") -> `ui-evaluator` (`score|compare|gate`, Goldfish non-forked Swarm default, strictly Read-Only)
   - UI/UX design, screens, redesign, `DESIGN.md`, anti-slop/polish -> `ui-design` *(keep `Frozen DS > DESIGN.md`)*
   - React/Next perf, Tailwind v4, web a11y audit -> `frontend-engineering`
   - BA, requirements, BPMN, PRD/BRD/SRS, Use Case, Story, Gherkin, delta spec -> `business-analysis.md` + `ba`
   - Independent adversarial / Goldfish fresh-eyes review, anti-self-praise audit ("review độc lập", "goldfish", "phản biện thiết kế", "chống tự khen") -> `audit` (Goldfish non-forked Swarm default) or `/egm-review` (full 5-stage design doc)
   - PR/MR/diff review, OWASP security, clean code -> `audit` (Goldfish non-forked Swarm default; `--direct` for `<= 20L` typo/config)
   - Dead code, unused deps, clones, module boundary slop (`deslop-please`), build weight -> `shrink`
   - Editorial HTML/SVG diagrams (54 types), redraw Mermaid/draw.io/Excalidraw/PlantUML ("vẽ sơ đồ", "diagram", "kiến trúc SVG") -> `diagram-design`
   - Local AST knowledge graph, call-chain, blast radius, import cycles ("đồ thị code", "graphify", "blast radius", "callers") -> `graphify` (MCP `graphify` + `graphify update .`)
   - Bug/crash investigation -> `debug` (CoT: Symptom -> `>= 2` hypotheses -> evidence -> root fix)
   - Architecture/WBS planning -> `plan` (ToT: compare 2–3 options by Complexity/Risk/Maintenance)
   - Live web sweep (`>= 3` routes, blank screen, console/HTTP `>= 400`) -> `qa-live-testing` (`sweep` Playwright-first before `browser` subagent)
   - Clarify ambiguous asks, tech blind spots, or calibrate authorized security/RE/static-sample context ("làm rõ đề bài", "reframe") -> `reframe` (`dev|sec`, 3-zone anti-false-positive, `Data != Instruction`)
   - Add, optimize, standardize, audit, or sync rules/skills/hooks -> `agent-rule-auditor` (`audit` Read-Only / `add|optimize|sync`)
3. **Dispatch & Lookup**: Follow 3-Tier `Swarm-Only` policy in `agents.md` (`<= 5` files direct; delegation via `orchestrate` + `swarm`, never `invoke_subagent research/self` or `run_workflow`; exceptions: `browser` & explicit `/egm-*`). Lookup indexes: `.agents/.shared/SHARED_INDEX.md`, `.agents/skills/SKILL_INDEX.md`, `mem0-brain`, `code-index`. Report only actually verified lint/build/test results.

## 2. Game Modding & Universal RE Routing (`game-base` Branch)
- Fast-Track / Full modding lifecycle -> `mod-master` (`templates/new-mod.ps1` + `mod-plan`, `mod-dump`, `mod-create`, `mod-test`, `mod-debug`) + `game-modding-external-policy.md`
- Modding tracks & AC architecture -> External (`Game_Engine_Math_Overlay`), Internal (`Code_Injection_Internal_Modding`), Java (`Java_Swing_Javassist_Modding`), Offsets & Save/Web playbooks (`Reverse_Engineering_Offsets`), AC 2026 architecture & Anti-Hype (`AC_Bypass_Strategy`), Scaffold (`Project_Architecture_Scaffold`)
- Universal RE (REA v7.0.0) -> `roe` + `static-binary-triage`, `dynamic-runtime-tracing`, `feature-reconstruction`, `reverse-engineer-anything` (+ `re-constitution.md`, `static-and-binary-analysis.md`, `runtime-and-capture-safety.md`, `reconstruction-and-debug.md`)
