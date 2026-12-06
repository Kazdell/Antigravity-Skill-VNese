# SKILL_INDEX.md — Master Skill Registry (Base Dev + Game Modding & Engine RE)

> **Usage**: Query this file first (Layer 1) before loading any `SKILL.md`. Never scan the full `/skills/` directory.
> **Format**: `skill-folder-name` | Description | Trigger keywords

---

## TIER 1 — Orchestration, Workflow & Core Actions

| Skill Folder | Description | When to Use |
|---|---|---|
| `master` | Unified end-to-end pipeline (`/grill-me` -> `/plan` -> 3-Tier Swarm/Goal -> `/audit`) | Full-cycle feature delivery, complex multi-repo or RE tasks |
| `orchestrate` | Unified 3-Tier & Native Swarm orchestration | Complex multi-domain tasks (`>5` files), parallel RE, Author/Verifier |
| `plan` | Planning & architecture design, feature breakdown | New feature, project planning, architecture |
| `create` | Code generation & scaffolding | Write new code, implement feature |
| `debug` | Debugging, root cause analysis, fix errors | Bug fix, error investigation |
| `test` | Test writing: unit, integration, E2E | Write tests, TDD, test coverage |
| `audit` | Unified 4-mode gate with Mode Lock: `/audit` (diff+Frozen DS+RE Evidence Provenance), `/audit mr [lite\|deep]` (Read-Only Git, blame, conflict-loss, `pr_analyzer.py`), `/audit security` (OWASP Top 10:2025 + CWE), `/audit fix\|clean` (Deep Modules, Ponytail Ladder, Comment Hygiene) | Code/PR review, release gate, OWASP security scan, RE provenance check, surgical refactor |
| `shrink` | Test-gated codebase pruning (`scan` Read-Only, `cut`/`fix` Batch-then-Bisect + Cascade + Duplicate merge, `weigh` build/source-map audit; CLI/MCP `shrink-anything` or Pure-Agent Mode) | Prune dead code/files/deps/assets, merge code clones, check build weight |
| `qa-live-testing` | 6-step live DEV/Staging QA SOP with Hybrid Swarm + Browser subagents, 4-bucket triage & Single-Writer | Live UAT/QA testing, bug logging to sheets/trackers |
| `code-index` | Zero-daemon semantic code indexing, Multi-Repo Atlas & search (`mem0-v2` + `semble`) | Locate code across large multi-service / monorepo projects |
| `mem0-brain` | Local Hybrid AST+FTS5+Vector code indexer & structured project brain (ADR, gotchas, staleness check) | Recall project memory, index/search code via Mem0 v2 MCP or CLI |
| `agent-rule-auditor` | 7-point meta-agent compliance audit for `AGENTS.md`/`rules/*.md`/`SKILL.md` (ambiguity, contradiction, position decay, trigger audit, Excuse Rebuttal, A-F score) | Audit or refactor AI rules, skills, or workspace instructions |
| `skill-supply-chain-scanner` | Zero-dep 5-vector static scanner (`skill_audit.py`) for third-party skills/plugins/MCP before install (`SAFE / REVIEW / DANGEROUS`) | Vet external community skills, plugins, or `.mcp.json` before installing |
| `llm-security-auditor` | Defensive LLM/RAG/MCP security auditor (`pi_scan`/`pi_shield`/`mcp_guard`, OWASP ASI01-10, Resilience Score, Hardened Rewrite, lab Auth Gate) | Audit system prompts, RAG pipelines, agent tools, or MCP servers |
| `humanize-writing` | Remove AI writing patterns from docs/README/PR/copy (5 Voice Profiles, Fact-Preservation Gate, forensic tells, Vietnamese AI-tells) | Polish human-facing docs, README, release notes, or prose |
| `deploy` | Production & preview deployment with pre-flight & health checks | Deploy app, rollback, pre-deploy audit |
| `reframe` | Technical blind-spot scan & Sandwich prompt restructuring | Ambiguous specs, complex prompt framing |
| `log-error` | Systematic error logging to `ERRORS.md` & prevention rules | Recurring bugs, post-mortem logging |
| `monitor` | Production observability: structured logs, Sentry, `/health` | Setup monitoring, logging, health checks |
| `status` | Report task status, Swarm state, and progress | Status update, progress report |
| `handover` | Context handover between sessions/agents | End of session, agent switch |
| `document` | Technical documentation synchronized 100% with code + universal 10-section README Blueprint auto-discovery | Write docs, README, API docs |
| `workflow-simplified` | Simplified workflow reference | Quick workflow lookup |
| `repomix-pack` | Selective secret-clean code packing via Repomix for external Web LLMs (export-only, never replaces `code-index`/`mem0`) | User asks to pack/export code to paste outside IDE |
| `customize-stack` | Customize toolchain & agent environment (Java Spring Modulith, Angular Signals, Rust Backend Production, .NET, Go, Python/FastAPI Production) | Setup environment, configure stack per language/framework |

---

## TIER 1B — Game Modding Action Skills (`/mod-*` & `/roe`)

| Skill Folder | Description | When to Use |
|---|---|---|
| `mod-master` | **End-to-End Modding Pipeline (`/goal` + Native Swarm)** — Locks 5 sequential phases (`/mod-plan` -> `/mod-dump` + Probe -> `/mod-create` -> `/mod-test` -> `/mod-debug`), Zero-Drift Offset & Performance-First | Run a complete game modding project end-to-end with `/goal` or Swarm |
| `mod-plan` | Engine fingerprinting, Community Recon (Anti-Pasta), AC detection, Track + Performance Budget planning | Start a game modding project (no code yet) |
| `mod-dump` | Extract SDK/metadata + 3-Layer Zero-Drift Offset Lock (`static_assert` + Phase-0 Live Probe) | Dump classes, offsets & verify on live RAM |
| `mod-create` | Performance-First Trainer/Mod implementation per Track A/B/C/D & Swarm file ownership | Write mod/trainer source code |
| `mod-test` | Performance/Stability profiling (Single-player) or 4-phase isolation + Behavioral baseline (AC) | Validate FPS overhead, stability & AC safety |
| `mod-debug` | Offset-drift checklist, FPS regression audit, crash diagnostics (`0xC0000005`) & AOB recovery | Debug offset drift, FPS drops, crashes or post-patch breaks |
| `roe` | Local Game Modding & RE Rules of Engagement initializer (`.agents/state/RoE.md`) for offline/private modding targets | Setup target scope and safety guardrails before modding/RE |

---

## TIER 2 — Game Modding & Anti-Cheat Playbooks (Dual-Track)

| Skill Folder | Description | When to Use |
|---|---|---|
| `AC_Bypass_Strategy` | **Single Source of Truth** (merged `Memory_Access_Stealth_Bypass`) — AC fingerprinting -> Track (A/B/C/D) + Stealth L1–L7 (Indirect Syscall, Kernel/HVCI, DMA) + Behavioral Evasion + Anti-Pasta Gate | After identifying Anti-Cheat in `/mod-plan` or `/mod-master` |
| `Reverse_Engineering_Offsets` | Zero-Drift Offset Engineering: Engine ABI Cheat Sheet, Resolve-Once, `static_assert`, Phase-0 Probe, **Ghidra Headless 4-Tier Escalation** & **Engine Playbooks** (Unity/Godot/UE/Native) | Find & verify memory offsets, Ghidra headless recovery, bypass dumper protections |
| `Game_Engine_Math_Overlay` | External Performance Guardrails (Batch-Read RPM, Thread Pacing, VSync), Row/Col-Major W2S & GLFW click-through overlay | Track A External ESP/HUD overlay |
| `Code_Injection_Internal_Modding` | Performance-First Internal (Minimal DLL vs BepInEx/UE4SS, Zero-Lookup Hot Paths), MinHook/VMT Hook & DirectX ImGui overlay | Track B Internal DLL modding |
| `Java_Swing_Javassist_Modding` | Java bytecode patching via Javassist, JAR decompile/repack, Swing overlay menu | Track C Java game modding |
| `Project_Architecture_Scaffold` | Standardized Trainer / SaveEditor / Shared / `3rd/` / `dump/` folder layout | Initialize or refactor a game modding workspace |

---

## TIER 3 — Universal Reverse Engineering (REA v7.0.0)

| Skill Folder | Description | When to Use |
|---|---|---|
| `reverse-engineer-anything` | Universal RE knowledge base **v7.0.0** (154 technical guides + `README_vi.md`, 8 references, Antigravity native MCP, Hex-Rays `hexrays`, Kuna PE, offline UEFI/firmware, UnityFS v6-8, IL2CPP v108, YARA, hardening) | Any deep RE across mobile, web/Electron, desktop, game bundles, firmware |
| `static-binary-triage` | Execution-free static triage (PE, ELF, Mach-O, APK, UnityFS, UEFI, `.asar`, `.pyc`, Bun/Deno, YARA, hardening), Summary-First | First-pass static binary/package inspection |
| `dynamic-runtime-tracing` | Runtime observation (Frida, GDB/LLDB, Rizin, Web/Electron network capture, AgentEnv bundle) | Runtime hooks, capture analysis & session cleanup |
| `feature-reconstruction` | Clean-room feature reconstruction with Evidence & Obligation Ledger + `verify_reconstruction` | Reconstruct features/protocols from RE evidence |

---


## TIER 4 — Backend, API, Frontend & Systems

| Skill Folder | Description | When to Use |
|---|---|---|
| `api-contract` | End-to-end REST API contract lifecycle: `generate` (OpenAPI 3.1 + RFC 7807 + TS types), `validate` (Read-Only breaking-change & spec-drift gate), `sync-docs` (route/schema-to-doc builder) | Author API contracts, validate spec drift/breaking changes, build API reference docs |
| `fullstack-api-bridge` | Fullstack BE <-> FE contract alignment (Wrapper, Pagination, IdResponse, FileId, ErrorCode, Mock->Http cutover, anti double-toast) | Connect FE to real BE APIs, parallel BE+FE Swarm |
| `api-patterns` | REST/GraphQL/tRPC API design patterns | API design, endpoint planning |
| `api-design-principles` | Principled REST & GraphQL API design | API review, design standards |
| `backend-dev-guidelines` | Node.js + Express + TypeScript backend standards | Node.js backend development |
| `backend-development-feature-development` | End-to-end backend feature delivery | Feature development workflow |
| `dotnet-backend-patterns` | C#/.NET backend: EF Core, Dapper, xUnit, MVC | .NET/C# backend development |
| `rust-backend-patterns` | Rust backend production: Axum + Tower, Actix-web 4, SQLx, utoipa OpenAPI & Rust <-> JS/TS web bridge | Rust REST/SSE API, SQLx Postgres, Axum/Actix-web |
| `nodejs-backend-patterns` | Node.js production patterns: Express/Fastify | Node.js REST/GraphQL API |
| `nodejs-best-practices` | Node.js best practices: event loop, async, security | Node.js code review, optimization |
| `logging-patterns` | Structured logging patterns | Add logging, observability |
| `docker-deploy` | Docker containerization & deployment | Dockerize app, CI/CD deploy |
| `design-patterns` | Software design patterns (GoF, SOLID, DDD, Patternitis guardrails) | Architecture decision, pattern selection |
| `anti-slop-design` | Eliminate AI UI slop (Hard Floor WCAG AA + `contrast-check.py`, Purpose-Gate, 3 Dials, App/Dashboard mode, Safe-Surface Audit on Frozen DS) | Build, review, or audit web UI/dashboards without generic AI aesthetics |
| `design-md` | Manage 9-section Stitch `DESIGN.md` (`create` / `extract` / `enforce`, untrusted-data security boundary, read-only `extract` on Frozen DS) | Establish, extract, or enforce consistent visual tokens via `DESIGN.md` |
| `typescript-expert` | TypeScript deep expertise: types, generics, monorepo, build, migration | Any TypeScript/JS issue |
| `typescript-advanced-types` | Conditional types, mapped types, template literals | Type-level programming |
| `javascript-mastery` | 33 core JS concepts: closures, prototype, event loop, async | JS fundamentals, explain/debug JS |
| `rust-async-patterns` | Rust async with Tokio, `TaskTracker`, `CancellationToken`, `spawn_blocking`, cancellation safety | Rust async code, Tokio concurrency |
| `memory-safety-patterns` | RAII, ownership, smart pointers across Rust/C++/C | Memory-safe systems programming |
| `full-stack-scaffold` | Project scaffolding: Node, Python, Rust, Mobile | New project setup |

---

## RULES INDEX (`.agents/rules/`)

| Rule File | Trigger Condition |
|---|---|
| `agents.md` | Always on — Core Constitution, Ghidra MCP & Unified 3-Tier Native Swarm |
| `re-constitution.md` | Always on — Evidence Provenance (`Observed`/`Inferred`), Summary-First & Native Swarm |
| `static-and-binary-analysis.md` | Always on — Static target routing (REA v7.0.0), SHA-256/VA/RVA preservation, Read-only Ghidra/IDA |
| `runtime-and-capture-safety.md` | Always on — Static-first, Frida/GDB/Browser/AgentEnv safety & session cleanup |
| `agent-routing.md` | Model decision — Streamlined 3-Tier Swarm routing, Tool Inventory & CoT/ToT |
| `game-modding-external-policy.md` | Model decision — Dual-Track Game Modding Framework (Track A/B/C/D & Stealth L1–L7) |
| `reconstruction-and-debug.md` | Model decision — Faithful feature reconstruction & surgical debugging (`<= 3` files) |
| `testing-mandatory.md` | Model decision — On-demand & scoped verification |
| `debug.md` | Model decision — Systematic Sherlock & Surgeon QA protocol + 3-Strike Architecture Stop |
| `planning-architect.md` | Model decision — Simplicity-first strategy, Spec vs Prototype & atomic WBS |
| `commit-convention.md` | Model decision — Conventional Commits & MR/PR title/description rules |
| `security.md` | Model decision — Security guardrails, boundary validation, secrets, auth, AI/MCP & skill supply-chain |
| `ai-agentic.md` | Model decision — LLM, RAG, MCP, prompt/context/eval patterns & Instruction Hierarchy |
| `backend.md` | Glob (Backend/Native/Systems C++/Rust/.NET + `*.ts` precedence) — Flat control flow, DRY & struct alignment |
| `frontend.md` | Glob (Frontend/Godot `.gd`) — Zero-waste discovery, shared UI utilities & 3-tier Precedence (`Frozen DS > DESIGN.md > anti-slop`) |
| `infrastructure.md` | Glob (Infra/Scripts) — IaC, Docker & script portability |
