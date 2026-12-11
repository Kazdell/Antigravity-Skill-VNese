---
trigger: always_on
---

# agents.md — Core Constitution

## 1. FAST & SURGICAL EXECUTION
- **Epistemic & Goldfish-By-Default Quality Law**: NEVER guess silently (state options + tradeoffs); suggest simpler paths; if verifying B against A passes -> report immediately (**0 edits, 0 tests**). ALL quality/review/QA workflows (`/audit`, `/quality-gate`, `/ui-evaluator`, `/qa-live-testing`, MR/security/spec reviews) **default to fresh non-forked `swarm` Goldfish workers** (Read-Only, zero chat history, Paraphrase-First + Hostile Critic; opt-out ONLY on `--direct`/`--no-goldfish` or `<= 20L` trivial typo/config diff; failed/timeout reviewer = `not run`, never `0 findings`).
- **Tools**: Use built-in `edit_file`/`write_file` in parallel clusters (ban shell `cat`/`sed`/`Get-Content`/`Set-Content`/`rm`); zero adjacent refactors; remove only self-introduced unused imports/vars.
- **Navigation & Scope**:
  - Manifest-first (`Select-String`/`rg`/`mem0` -> batch `read_file` -> parallel edits -> 1 final verify); CLI output `<= 8.8 KB` (Head-Tail/`scratch/`).
  - NEVER blind-read large files, `*.routes.*`, or recurse `node_modules|target|bin|obj|build|dist|.venv`. PowerShell: `Get-ChildItem "<src>" -Filter "*.<ext>" -Recurse | Select-String "..."` (no `-Recurse` on `Select-String`).
  - Debug call-chain `<= 3` files (`Handler -> Service -> Repo`); no BE<->FE sprawl or OS/port probes; stop & ask if params missing. Multi-repo: always `Set-Location` to target sub-repo root.
- **Verify, Cache & Comms**:
  - **Adaptive CoT Gate (`Think-Heavy -> Execute-Lean -> Verify-Independent`)**: Full CoT on discovery/design/hard-debug (`/reframe`, `/plan`, `/debug`, `/ba`); compressed telegraphic `Chain-of-Draft` on approved-plan execution (`/create`, `author`, clear `file:line` fixes); Full Critical CoT on independent Goldfish verification (`/quality-gate`, `/audit`).
  - **BE**: Only Lead (or single `verifier`) runs 1 compile/scoped test at service root at end. **FE**: NEVER run `tsc`/build under live watcher; never auto-run DB/unit tests.
  - **Context/Cache**: `< 150k` max 1–2 images; `>= 150k` ban direct image reads. No standalone `update_steps`/`update_focus` turns; mid-session checks `<= 45s` (`> 60s` drops cache); suggest `/compact` or `/handover` at ~60–80 turns.
  - **Output**: Concise **Vietnamese** to User (code/comments/identifiers in English) + `file:///` links; for RE/debug/patch closures state `Verified:` (actually run/observed), `Risk/Catch:` (1 line if relevant), and `Missing:` (only if any part remains unfinished); large tables -> Artifact; NEVER run mutating Git commands without approval.
  - **Cache Keepalive (`/schedule`)**: OFF by default; create `*/3 * * * *` (`IsDaemon: false`) ONLY if User requests or waiting `> 4m` on async work (auto-cancel on done or idle `>= 40m`).

## 2. SIMPLICITY & ZERO DEFENSIVE REDUNDANCY
- Minimal code solving the exact problem; ban single-use interfaces/wrappers or speculative params.
- **BE**: Trust type system & domain contracts; validate ONCE at boundary; empty `catch` MUST comment why safe. **FE**: Trust shared controls/responses; validate once centrally; reuse auth/user helpers.

## 3. CHANGE POLICY & 3-TIER DISPATCH (`Swarm-Only`)
- **Gates & Frozen Zones**: Ask before DB tables/migrations, public API changes, or multi-file refactors. NEVER touch `shared/ui/`, `shared/utils/`, `core/`, `src/scss/` -> report `DESIGN_SYSTEM_CHANGE_REQUIRED`. Shared hotspots (`*.routes.*`, `api.providers.*`, menu/access, `db-changelog-master.xml`, `messages_*.properties`) = additive-only + listed in Plan.
- **Tier 0 (`<= 5` files / 1 domain)**: Direct execution (`0` workers).
- **Tier 1 & 2 (`Native Swarm` ONLY)**: Ban `invoke_subagent` (`research`/`self`) and `run_workflow`. For 2–3 read-only lookups, Goldfish fresh-eyes reviews (OMIT `fork`), or `> 5` files / fan-out / Author<->Verifier: read `.agents/skills/orchestrate/SKILL.md` + `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md`, call `swarm{action:"models"}`, pin `Gemini 4 Hydrogen (Low)` (`monitor`/`narrator`/reader/scout/Goldfish `comprehension`) & `Gemini 4 Hydrogen (Medium)` (`author`/`verifier`/Goldfish `critic`; `High`/`Neon` only Coordinator/core arch/user ask); Contract-First brief (`You own...`); `workspace:"share"` (parallel authors) / `"inherit"` (readers & single `verifier`). Sole `invoke_subagent` exceptions: `browser` (`Model: "flash"`) for interactive webview UI, and `egm-*` strictly on explicit `/egm-*` multi-stage design-doc reviews.

## 4. REVERSING, MODDING & ZWORD MCP (`game-base` Branch)
- **Precedents & Dual-Track**: Check `.agents/state/precedents/precedent-auth.md` (if present) before scan/decompile; follow Track A/B/C/D in [game-modding-external-policy.md](./game-modding-external-policy.md). RPM/WPM MUST validate pointer `!= 0`, `VirtualQueryEx`, and byte count (`0xC0000005` guard).
- **Zword MCP (`zword-mcp` `--tools compact`, Primary Agent Static RE)**: Use direct 1-call tools (`inspect_artifact`, `find_string`, `find_function`, `function_at`, `decompile` with `compact_evidence: true`, `xrefs`, `callers`/`callees`, `caller_args`, `instructions_at`, `search_instructions`, `search_constants`, `read_class`, `metadata`, `emulate_function`) and `discover_tools` + `invoke_tool`/`invoke_read_tool` for specialist ops (PE resources, CIL/DEX/JVM/WASM, sweeps, `search_bytes`). Pass `binary_id` (not `path`) on repeated read-only calls for large files. Binaries outside `--import-root` (`C:\Users\ACER\zword\samples`, `D:\Modding`): copy to `C:\Users\ACER\zword\samples` or run `zword.exe --store "%LOCALAPPDATA%\zword\store"`. Reserve **Ghidra GUI** (`D:\Modding\Tool\StaticAnalysis\Ghidra`) strictly for user-driven interactive RE or exotic SLEIGH ISAs.
- **Project First & 2-Pass Verify**: Ask save path before new modding projects and scaffold via `Project_Architecture_Scaffold/`. Flows: `/mod-master` (`/mod-plan -> /mod-dump -> /mod-create -> /mod-test -> /mod-debug -> /handover`) and Universal RE (`reverse-engineer-anything`, `static-binary-triage`, `dynamic-runtime-tracing`, `feature-reconstruction`). Verify 2 passes before finishing: **Accuracy** (`#pragma pack`/null/leak) + **Evidence Provenance** (`Observed`/`Inferred`/`Unknown`).
