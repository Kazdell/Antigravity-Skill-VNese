# SKILL_INDEX.md — Master Skill Registry (Game Modding Dual-Track + Universal RE + Dev)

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
| `audit` | Code review & security audit | PR review, security scan, code quality |
| `code-index` | Zero-daemon semantic code indexing & search (`semble` + `codegraph`) | Locate code across large multi-service / monorepo projects |
| `code-quality` | Code quality standards and refactoring | Refactor, clean code, reduce tech debt |
| `deploy` | Production & preview deployment with pre-flight & health checks | Deploy app, rollback, pre-deploy audit |
| `reframe` | Technical blind-spot scan & Sandwich prompt restructuring | Ambiguous specs, complex prompt framing |
| `log-error` | Systematic error logging to `ERRORS.md` & prevention rules | Recurring bugs, post-mortem logging |
| `monitor` | Production observability: structured logs, Sentry, `/health` | Setup monitoring, logging, health checks |
| `status` | Report task status, Swarm state, and progress | Status update, progress report |
| `handover` | Context handover between sessions/agents | End of session, agent switch |
| `document` | Technical documentation synchronized 100% with code | Write docs, README, API docs |
| `workflow-simplified` | Simplified workflow reference | Quick workflow lookup |
| `customize-stack` | Customize toolchain & agent environment for specific stack | Setup environment, configure stack per language/framework |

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
| `roe` | Initialize `.agents/state/RoE.md` for authorized RE/security targets | Setup authorized target scope |

---

## TIER 2 — Game Modding & Anti-Cheat Playbooks (Dual-Track)

| Skill Folder | Description | When to Use |
|---|---|---|
| `AC_Bypass_Strategy` | **Single Source of Truth** (merged `Memory_Access_Stealth_Bypass`) — AC fingerprinting -> Track (A/B/C/D) + Stealth L1–L7 (Indirect Syscall, Kernel/HVCI, DMA) + Behavioral Evasion + Anti-Pasta Gate | After identifying Anti-Cheat in `/mod-plan` or `/mod-master` |
| `Reverse_Engineering_Offsets` | Zero-Drift Offset Engineering: Engine ABI Cheat Sheet (IL2CPP/UE/C++), Resolve-Once at Init, `static_assert`, Phase-0 Live Probe, Ghidra/AOB & SDK dumpers | Find & verify memory offsets, pattern scan, bypass dumper protections |
| `Game_Engine_Math_Overlay` | External Performance Guardrails (Batch-Read RPM, Thread Pacing, VSync), Row/Col-Major W2S & GLFW click-through overlay | Track A External ESP/HUD overlay |
| `Code_Injection_Internal_Modding` | Performance-First Internal (Minimal DLL vs BepInEx/UE4SS, Zero-Lookup Hot Paths), MinHook/VMT Hook & DirectX ImGui overlay | Track B Internal DLL modding |
| `Java_Swing_Javassist_Modding` | Java bytecode patching via Javassist, JAR decompile/repack, Swing overlay menu | Track C Java game modding |
| `Project_Architecture_Scaffold` | Standardized Trainer / SaveEditor / Shared / `3rd/` / `dump/` folder layout | Initialize or refactor a game modding workspace |

---

## TIER 3 — Universal Reverse Engineering (REA)

| Skill Folder | Description | When to Use |
|---|---|---|
| `reverse-engineer-anything` | Universal RE knowledge base (85 guides + bridges): APK, iOS/Mach-O, .NET, Electron, WASM, firmware | Any deep RE across mobile, web/Electron, desktop, firmware |
| `static-binary-triage` | Execution-free static triage (PE, ELF, Mach-O, APK, `.asar`, `.pyc`, Godot `.pck`), Summary-First | First-pass static binary/package inspection |
| `dynamic-runtime-tracing` | Runtime observation (Frida, GDB/LLDB, Rizin, Web/Electron network capture, AgentEnv bundle) | Runtime hooks, capture analysis & session cleanup |
| `feature-reconstruction` | Clean-room feature reconstruction with Evidence & Obligation Ledger + `verify_reconstruction` | Reconstruct features/protocols from RE evidence |

---

## TIER 4 — Backend, API, Frontend & Systems

| Skill Folder | Description | When to Use |
|---|---|---|
| `api-patterns` | REST/GraphQL/tRPC API design patterns | API design, endpoint planning |
| `api-design-principles` | Principled REST & GraphQL API design | API review, design standards |
| `backend-dev-guidelines` | Node.js + Express + TypeScript backend standards | Node.js backend development |
| `backend-development-feature-development` | End-to-end backend feature delivery | Feature development workflow |
| `dotnet-backend-patterns` | C#/.NET backend: EF Core, Dapper, xUnit, MVC | .NET/C# backend development |
| `nodejs-backend-patterns` | Node.js production patterns: Express/Fastify | Node.js REST/GraphQL API |
| `nodejs-best-practices` | Node.js best practices: event loop, async, security | Node.js code review, optimization |
| `logging-patterns` | Structured logging patterns | Add logging, observability |
| `docker-deploy` | Docker containerization & deployment | Dockerize app, CI/CD deploy |
| `design-patterns` | Software design patterns (GoF, SOLID, DDD) | Architecture decision, pattern selection |
| `typescript-expert` | TypeScript deep expertise: types, generics, monorepo, build, migration | Any TypeScript/JS issue |
| `typescript-advanced-types` | Conditional types, mapped types, template literals | Type-level programming |
| `javascript-mastery` | 33 core JS concepts: closures, prototype, event loop, async | JS fundamentals, explain/debug JS |
| `rust-async-patterns` | Rust async with Tokio, async traits, concurrency | Rust async code, Tokio |
| `memory-safety-patterns` | RAII, ownership, smart pointers across Rust/C++/C | Memory-safe systems programming |
| `full-stack-scaffold` | Project scaffolding: Node, Python, Rust, Mobile | New project setup |

---

## RULES INDEX (`.agents/rules/`)

| Rule File | Trigger Condition |
|---|---|
| `agents.md` | Always on — Core Constitution, Ghidra MCP & Unified 3-Tier Native Swarm |
| `re-constitution.md` | Always on — Evidence Provenance (`Observed`/`Inferred`), Summary-First & Native Swarm |
| `static-and-binary-analysis.md` | Always on — Static target routing, SHA-256/VA/RVA preservation, Read-only Ghidra/IDA |
| `runtime-and-capture-safety.md` | Always on — Static-first, Frida/GDB/Browser/AgentEnv safety & session cleanup |
| `agent-routing.md` | Model decision — Streamlined 3-Tier Swarm routing, Tool Inventory & CoT/ToT |
| `game-modding-external-policy.md` | Model decision — Dual-Track Game Modding Framework (Track A/B/C/D & Stealth L1–L7) |
| `reconstruction-and-debug.md` | Model decision — Faithful feature reconstruction & surgical debugging (`<= 3` files) |
| `testing-mandatory.md` | Model decision — On-demand & scoped verification |
| `debug.md` | Model decision — Systematic Sherlock & Surgeon QA protocol |
| `planning-architect.md` | Model decision — Simplicity-first strategy & atomic WBS |
| `security.md` | Model decision — Security guardrails, secrets, auth, memory cleanup |
| `ai-agentic.md` | Model decision — LLM, RAG, MCP & agent governance |
| `backend.md` | Glob (Backend/Native/Systems C++/Rust/.NET) — Flat control flow, DRY & struct alignment |
| `frontend.md` | Glob (Frontend/Godot `.gd`) — Zero-waste discovery & shared UI utilities |
| `infrastructure.md` | Glob (Infra/Scripts) — IaC, Docker & script portability |
