# SKILL_INDEX.md — Compact Skill, Rule & Hook Registry (60 Skills · 17 Rules · 5 Hooks · `game-base`)

> Query this index first (Layer 1) before loading a `SKILL.md`. NEVER scan `/skills/`.

## TIER 1 — Core Orchestration, BA & Quality (28)
- `master` — E2E pipeline: `ba`/`ui-design` -> `plan` -> `orchestrate`/`create` -> `quality-gate`
- `quality-gate` — `[check|fix|release|release-fix]` Goldfish-default 3-in-1 code gate (`shrink` -> `audit` -> `SonarQube`) + 8-pillar Octagon Release Gate (5 parallel Goldfish workers, `perf_probe.py`, Radar, `GO/NO-GO`; `--mode hexagon` legacy)
- `ba` — `[elicit|bpmn|jtbd|uxr|prd|usecase|story|delta]` Discovery, BPMN, PRD, Use Case 13-field, Gherkin AC
- `plan` — Architecture, Blast Radius, Collision Filter (`DEC-01`), Spec vs Prototype, WBS `<50L`
- `orchestrate` — 3-Tier Native Swarm dispatch (pin Hydrogen Low/Medium, single verifier)
- `create` — Clean layered feature/module implementation + 1x build verify
- `debug` — Sherlock root-cause debug (`<=3` files, 3-strike architecture stop)
- `test` — On-demand scoped tests + test-count lock on refactor
- `audit` — `[mr|security|goldfish|fix|clean]` Goldfish-default Diff/MR review, OWASP Top 10:2025/CWE & Clean Code
- `shrink` — `[scan|cut|fix|weigh]` Test-gated dead code/file/dep/clone pruning, `deslop-please` boundary check & build weight
- `qa-live-testing` — `[sweep|uat]` Playwright-first CLI route sweep & Hybrid Swarm UAT
- `reframe` — `[dev|sec]` Blind-spot scan (stack, OOS, YAGNI) & 3-zone authorized sec/RE context framing
- `code-index` — `[init|update]` Multi-repo `SERVICE_INDEX.md` & symbol search
- `graphify` — `[build|update|query|impact]` Local AST knowledge graph, Leiden communities & MCP blast-radius (`affected`/`shortest_path`/`import_cycles`)
- `mem0-brain` — `[index|search|remember|recall]` Local AST+FTS5+Vector project brain
- `repomix-pack` — Secret-safe Repomix bundles for external LLMs
- `agent-rule-auditor` — `[audit|add|optimize|sync]` Skill/rule lifecycle: 7-axis audit, agent-first author, compress, lint (`skill_lint.py`) & sync
- `skill-supply-chain-scanner` — Zero-dep 5-vector static scan (`skill_audit.py`) before install
- `llm-security-auditor` — OWASP LLM/ASI01-10 prompt/RAG/MCP security audit
- `humanize-writing` — `[pasted|file|embedded]` Strip AI prose tells while preserving facts
- `deploy` — `[check|preview|prod|rollback]` Pre-flight, `.map` block & safe release
- `monitor` — Structured JSON logging, trace ID, PII masking, Sentry, `/health`, alerts
- `log-error` — Post-mortem logging to `ERRORS.md` + prevention rules
- `document` — Sync README, Swagger & technical docs 100% with code
- `status` — Quick git, diff, swarm & task status snapshot
- `handover` — Session handover pack (git, progress, ADR) + next-session prompt
- `customize-stack` — Specialize `.agents/` rules per stack (Java/Angular/Rust/.NET/Go/Py)
- `full-stack-scaffold` — Multi-stack project scaffold (Node/Py/Rust/Mobile + CI/CD)

## TIER 2 — UI/UX, Frontend & TypeScript (5)
- `ui-design` — `[discover|explore|system|during|critique|redesign|polish]` UI/UX, aesthetic perception (`aesthetic-audit.py`, `slop-check.py`, `contrast-check.py`)
- `ui-evaluator` — `[score|compare|gate]` Independent pixel-only UI evaluator (`0–10` weighted rubric + anti-inflation ceiling caps via `ui_score.py`, Read-Only)
- `diagram-design` — `[create|import|export]` Editorial self-contained HTML+SVG diagrams (54 visual types, zero Mermaid slop, `self_check.py`/`verify_geometry.py`)
- `frontend-engineering` — `[react|tailwind|audit]` React/Next perf, Tailwind v4 OKLCH/CVA, 16-area Web Audit
- `typescript-expert` — Strict TS, generics/conditional/mapped types, monorepo & build perf

## TIER 3 — Backend, API & Systems (10)
- `api-contract` — `[generate|validate|sync-docs]` OpenAPI 3.1, TS DTOs, breaking/drift check
- `api-patterns` — REST/GraphQL/RPC conventions (URI, status, paging, errors, cURL artifact)
- `fullstack-api-bridge` — BE<->FE contract alignment & MockApi->HttpApi cutover
- `nodejs-backend` — Node.js/TS production (Express/Fastify, layered DI, Prisma, Zod, event-loop)
- `dotnet-backend-patterns` — C#/.NET backend (ASP.NET, EF Core, Dapper, DI, `IOptions`, xUnit)
- `rust-backend-patterns` — Rust web backend (Axum/Actix, SQLx, utoipa) & TS bridge
- `rust-async-patterns` — Tokio concurrency (`spawn_blocking`, cancellation safety, channels)
- `memory-safety-patterns` — RAII, ownership & smart pointers (Rust/C++/C)
- `design-patterns` — Pragmatic GoF/SOLID/DDD patterns (anti-patternitis)
- `docker-deploy` — Multi-stage Docker/Compose, healthcheck, non-root, secrets

## TIER 4 — Game Modding & Universal RE (17)
- `mod-master` — `[fast|full]` Offline modding pipeline (`templates/new-mod.ps1` Fast-Track or 5-phase `/mod-*`)
- `mod-plan` | `mod-dump` | `mod-create` | `mod-test` | `mod-debug` — Engine/Template triage, 3-layer offset lock, offline Track C/A/B/SaveEditor build, FPS verification & debug
- `Reverse_Engineering_Offsets` — Zero-Drift 3-Layer Gate, x64 ABI, Phase-0 Probe, Zword MCP/CLI, Web/Electron & Save Editor playbooks
- `Game_Engine_Math_Overlay` — Track A External offline (Batch-Read RPM, Thread Pacing, VSync, W2S & GLFW overlay)
- `Code_Injection_Internal_Modding` — Track B Internal offline (Minimal DLL vs BepInEx/UE4SS, MinHook/VMT, DX ImGui)
- `Java_Swing_Javassist_Modding` — Track C Java bytecode patching via Javassist, launcher wrapper & modeless Swing overlay
- `AC_Bypass_Strategy` — AC/Anti-Tamper triage, Offline Track Gate (C/A/B), Anti-Hype Gate & 2025–2026 Modern AC Architecture Reference (IOMMU/HVCI/DMA-RDMA/ML)
- `Project_Architecture_Scaffold` — Workspace (`mods/`, `templates/<engine>/`, `new-mod.ps1`) & per-game Mod/SaveEditor/`3rd/`/`dump/` layout
- `roe` — Authorized Rules of Engagement initializer (`.agents/state/RoE.md`)
- `reverse-engineer-anything` — Universal RE knowledge base v7.0.0 (mobile, web/Electron, desktop, firmware)
- `static-binary-triage` — Execution-free static triage via Zword MCP/CLI & Tier-0 CLI (PE, ELF, Mach-O, APK, `.asar`, `.pyc`, UEFI, YARA)
- `dynamic-runtime-tracing` — Runtime observation (Frida, GDB/LLDB, Rizin, CDP, AgentEnv) & session cleanup
- `feature-reconstruction` — Clean-room behavioral reconstruction from binary/runtime evidence

## RULES (17)
`agents.md` (always_on) | `agent-routing.md` | `business-analysis.md` | `planning-architect.md` | `frontend.md` (glob) | `backend.md` (glob) | `infrastructure.md` (glob) | `security.md` | `ai-agentic.md` | `debug.md` | `testing-mandatory.md` | `commit-convention.md` | `game-modding-external-policy.md` | `re-constitution.md` | `static-and-binary-analysis.md` | `runtime-and-capture-safety.md` | `reconstruction-and-debug.md`

## HOOKS (5 — `.agents/hooks.json`)
- `hooks/intent-router.js` (`PreInvocation`) — 0-token 18-route VN/EN intent -> skill injector
- `hooks/context-guard.js` (`PreInvocation`/`PreToolUse`) — Context budget & worker read-span guard
- `hooks/prevent-overwrite.js` (`PreToolUse`) — CRLF normalize & block `>50%` `write_file` wipe
- `hooks/scan-skill-write.js` (`PreToolUse`) — Block injection/exfil on writes into `.agents/skills/`
- `hooks/no-bom.js` (`PostToolUse`) — Strip UTF-8 BOM on edited text files
