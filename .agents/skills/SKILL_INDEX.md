# SKILL_INDEX.md — Master Skill Registry (Security, Bug Bounty, Universal RE & Base Dev)

> **Usage**: Query this file first (Layer 1) before loading any SKILL.md. Never scan the full `/skills/` directory.
> **Format**: `skill-folder-name` | Description | Trigger keywords

---

## TIER 1 — Orchestration & Workflow

| Skill Folder | Description | When to Use |
|---|---|---|
| `master` | Unified end-to-end pipeline (`/grill-me` -> `/plan` -> 3-Tier Swarm/Goal -> `/audit`) | Full-cycle feature delivery, complex multi-repo tasks |
| `plan` | Planning & architecture design, shared-file contention, Spec vs Prototype matrix | New feature, project planning, architecture |
| `create` | Code generation & scaffolding | Write new code, implement feature |
| `debug` | Debugging, root cause analysis, fix errors | Bug fix, error investigation |
| `test` | Test writing: unit, integration, E2E | Write tests, TDD, test coverage |
| `audit` | Unified 4-mode gate with Mode Lock: `/audit` (diff+Frozen DS), `/audit mr [lite\|deep]` (Read-Only Git, blame, conflict-loss, `pr_analyzer.py`), `/audit security` (OWASP Top 10:2025 + CWE), `/audit fix\|clean` (Deep Modules, Ponytail Ladder, Comment Hygiene) | Code/PR review, release gate, OWASP security scan, surgical refactor |
| `shrink` | Test-gated codebase pruning (`scan` Read-Only, `cut`/`fix` Batch-then-Bisect + Cascade + Duplicate merge, `weigh` build/source-map audit; CLI/MCP `shrink-anything` or Pure-Agent Mode) | Prune dead code/files/deps/assets, merge code clones, check build weight |
| `qa-live-testing` | Playwright-first parallel CLI Route Sweep (`sweep`: global Playwright + `.tmp-audit/`, Circuit Breaker 502, `[FE]/[BE]/[Data DB]` triage) + 6-step Hybrid Swarm UAT (`uat`) & Single-Writer bug logging | Multi-route web sweep, DEV/Staging UAT, console/API regression QA |
| `code-index` | Zero-daemon semantic code indexing, Multi-Repo Atlas & search (`mem0-v2` + `semble`) | Locate code across large multi-service / monorepo projects |
| `repomix-pack` | Export targeted, secret-safe code packs via PowerShell `repomix` strictly for Gemini Web App / external LLMs (never replace IDE `code-index`) | Pack module/contract context to upload to Gemini Web skills |
| `mem0-brain` | Local Hybrid AST+FTS5+Vector code indexer & structured project brain (ADR, gotchas, staleness check) | Recall project memory, index/search code via Mem0 v2 MCP or CLI |
| `agent-rule-auditor` | 7-point meta-agent compliance audit for `AGENTS.md`/`rules/*.md`/`SKILL.md` (ambiguity, contradiction, position decay, trigger audit, Excuse Rebuttal, A-F score) | Audit or refactor AI rules, skills, or workspace instructions |
| `skill-supply-chain-scanner` | Zero-dep 5-vector static scanner (`skill_audit.py`) for third-party skills/plugins/MCP before install (`SAFE / REVIEW / DANGEROUS`) | Vet external community skills, plugins, or `.mcp.json` before installing |
| `llm-security-auditor` | Defensive LLM/RAG/MCP security auditor (`pi_scan`/`pi_shield`/`mcp_guard`, OWASP ASI01-10, Resilience Score, Hardened Rewrite, lab Auth Gate) | Audit system prompts, RAG pipelines, agent tools, or MCP servers |
| `humanize-writing` | Remove AI writing patterns from docs/README/PR/copy (5 Voice Profiles, Fact-Preservation Gate, forensic tells, Vietnamese AI-tells) | Polish human-facing docs, README, release notes, or prose |
| `orchestrate` | Unified 3-Tier & Native Swarm orchestration (Single-Verifier Build, Hybrid Browser+Swarm) | Complex multi-domain tasks (`>5` files), Author/Verifier |
| `deploy` | Production & preview deployment with pre-flight & health checks | Deploy app, rollback, pre-deploy audit |
| `reframe` | Technical blind-spot scan & Sandwich prompt restructuring | Ambiguous specs, complex prompt framing |
| `log-error` | Systematic error logging to `ERRORS.md` & prevention rules | Recurring bugs, post-mortem logging |
| `monitor` | Production observability: structured logs, Sentry, `/health` | Setup monitoring, logging, health checks |
| `status` | Report task status, Swarm state, and progress | Status update, progress report |
| `handover` | Context handover between sessions/agents | End of session, agent switch |
| `document` | Technical documentation synchronized 100% with code + universal 10-section README Blueprint auto-discovery | Write docs, README, API docs |
| `workflow-simplified` | Simplified workflow reference | Quick workflow lookup |
| `customize-stack` | Customize toolchain & agent environment (Java Spring Modulith, Angular Signals, Rust Backend Production, .NET, Go, Python/FastAPI Production) | Setup environment, configure stack per language/framework |

---

---

## TIER 1B — Authorized Security, Bug Bounty & Universal RE (REA v7.0.0)

| Skill Folder | Description | When to Use |
|---|---|---|
| `roe` | Authorized Security & Bug Bounty Rules of Engagement initializer (`.agents/state/RoE.md`, Safe Harbor, Scope In/Out, Rate Limit) | Always run first before active security testing or authorized RE |
| `bb-master` | 6-phase non-linear Authorized Bug Bounty orchestrator (Scope -> Recon -> Hunt -> Chain -> Validate -> Report) + 20-min rotation & Evidence-First workflow | Coordinate authorized bug bounty or external WAPT engagement |
| `bb-recon` | Scope mapping, passive/active asset enumeration, OSINT, JS/API surface discovery & target surface ranking | Phase 1-2 authorized reconnaissance and attack surface mapping |
| `bb-web-api-hunt` | Compact Hub-and-Spoke hunt playbooks (`references/`): Access Control/IDOR, Auth/OAuth/JWT, Injection, Client-Side, SSRF/Cache, Business Logic/Race, Cloud/CI-CD, LLM/Agentic AI, Source Audit | Deep vulnerability hunting across web, API, cloud, and AI targets |
| `bb-chain-builder` | A -> B -> C Cluster Hunting & impact escalation (max 3 candidates / 20-min time-box) | Escalate low/medium findings into high-impact chains |
| `bb-triage-validator` | 7-Question Gate, 4 False-Positive Discipline Rules, Layer-Ordering Trap, Never-Submit list & Evidence Hygiene (PII/JWT/HAR redaction) | Validate PoC reproducibility, eliminate false positives, redact evidence |
| `bb-report-writer` | Impact-first vulnerability reporting with CVSS 3.1, remediation & templates for HackerOne, Bugcrowd VRT, Intigriti, Immunefi | Write submission-ready bug bounty / audit reports |
| `hunt-api` | Authorized API attack hunting (REST/GraphQL/gRPC: BOLA/BFLA, Mass Assignment, JWT, GraphQL introspection/batching, gRPC reflection) | Focused deep API vulnerability hunting |
| `hunt-llm` | Authorized LLM/Agentic AI attack hunting (OWASP LLM Top 10: direct/indirect prompt injection, excessive agency, output handling, RAG leak) | Offensive hunting on live chatbots/RAG/agent tools |
| `hunt-secrets` | Exposed secrets hunting (`.git/` dump, dotfiles, JS source maps, S3/GCS/Azure blobs, CI logs) with mandatory LIVE validation | Verify exposed keys/tokens without false positives |
| `nday` | N-day & patch-diff workflow (Git diff / BinDiff / Ghidra Version Tracking -> root cause -> lab PoC -> variant hunting) | Analyze security patches, CVEs, or hunt bug variants |
| `reverse-engineer-anything` | Universal RE knowledge base **v7.0.0** (154 technical guides + `README_vi.md`, 8 references, Antigravity native MCP, Hex-Rays, Kuna PE, offline UEFI/firmware, YARA, hardening) | Deep RE across mobile, web/Electron, desktop apps, firmware |
| `static-binary-triage` | Execution-free static triage (PE, ELF, Mach-O, APK, `.asar`, `.pyc`, Bun/Deno, UEFI, YARA, hardening), Summary-First | First-pass static binary/package security inspection |
| `dynamic-runtime-tracing` | Runtime observation (Frida, GDB/LLDB, Rizin, Web/Electron network capture, AgentEnv bundle) | Runtime hooks, capture analysis & session cleanup |

## TIER 2 — Backend & API Patterns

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
| `design-patterns` | Software design patterns (GoF, SOLID, DDD) | Architecture decision, pattern selection |

---

## TIER 3 — Frontend, UI & TypeScript

| Skill Folder | Description | When to Use |
|---|---|---|
| `anti-slop-design` | Eliminate AI UI slop (Hard Floor WCAG AA + `contrast-check.py` + `slop-check.py`, Purpose-Gate, `core-motion-ux.md`, 3 Dials, App/Dashboard mode, Safe-Surface Audit on Frozen DS) | Build, review, or audit web UI/dashboards without generic AI aesthetics |
| `design-md` | Manage 9-section Stitch `DESIGN.md` (`create` / `extract` / `enforce`, untrusted-data security boundary, read-only `extract` on Frozen DS) | Establish, extract, or enforce consistent visual tokens via `DESIGN.md` |
| `typescript-expert` | TypeScript deep expertise: types, generics, monorepo | Complex TypeScript, type system |
| `typescript-advanced-types` | Conditional types, mapped types, template literals | Advanced TS type engineering |
| `javascript-mastery` | 33 core JS concepts: closures, event loop, async | JS fundamentals, explain concepts |

---

## TIER 4 — Systems & Infrastructure

| Skill Folder | Description | When to Use |
|---|---|---|
| `rust-async-patterns` | Rust async with Tokio, `TaskTracker`, `CancellationToken`, `spawn_blocking`, cancellation safety | Rust async code, Tokio concurrency |
| `memory-safety-patterns` | RAII, ownership, smart pointers across Rust/C++/C | Memory-safe systems programming |
| `full-stack-scaffold` | Project scaffolding: Node, Python, Rust, Mobile | New project setup |

---

## RULES INDEX

| Rule File | Trigger Condition |
|---|---|
| `agents.md` | Always on — core constitution & 3-Tier Swarm policy |
| `agent-routing.md` | Model decision — streamlined skill & Swarm routing |
| `ai-agentic.md` | LLM, RAG, agents, MCP, prompt/context/eval patterns & Instruction Hierarchy |
| `debug.md` | Bug fix, error analysis, test failures & 3-Strike Architecture Stop |
| `planning-architect.md` | Architecture design, project planning, Spec vs Prototype |
| `commit-convention.md` | Writing git commit messages, MR/PR titles & descriptions |
| `security.md` | Security-sensitive code, boundary validation, secrets, auth, AI/MCP & skill supply-chain |
| `backend.md` | Backend development tasks (`*.ts` precedence vs `frontend.md`) |
| `frontend.md` | Frontend development tasks & 3-tier Precedence (`Frozen DS > DESIGN.md > anti-slop`) |
| `infrastructure.md` | DevOps, Docker, CI/CD, infra |
| `testing-mandatory.md` | Writing or reviewing tests |
| `re-constitution.md` | Always on — Evidence Provenance (`Observed`/`Inferred`), Summary-First & Native Swarm |
| `static-and-binary-analysis.md` | Always on — Static target routing (REA v7.0.0), SHA-256/VA/RVA preservation, Read-only Ghidra/IDA |
| `runtime-and-capture-safety.md` | Always on — Static-first, Frida/GDB/Browser/AgentEnv safety & session cleanup |
| `bounty-roe-and-scope.md` | Model decision — Authorized Bug Bounty Hard RoE Gate (`.agents/state/RoE.md`), Safe Harbor & No Post-Exploit/C2 |
| `bounty-validation-discipline.md` | Model decision — PART 0 Mode Gate, 4 FP Discipline Rules, Layer-Ordering Trap, 7-Question Gate & Zero Theoretical Language |
