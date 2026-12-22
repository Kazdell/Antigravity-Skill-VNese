---
name: shrink
description: "[scan|cut|fix|weigh] Prune dead code/files/deps/clones & weigh build. T: dọn code thừa."
---

# /shrink — Test-Gated Codebase Pruning

> **Mode Lock & Order**: `scan` (default) and `weigh` are **100% Read-Only**. Only `cut` / `fix` mutate (`tests_after >= tests_before`). Paired with `/audit`: ALWAYS run **`/shrink` -> `/audit`**.

## 1. Modes
- `scan` *(default, Read-Only)*: Detect dead code/files/deps/assets & clones; triage `Keep | Risky | Safe` (`--lib` vs `--app`).
- `cut` | `fix` *(Write, test-locked)*: Prune `Safe` items & dedupe clones with binary bisect rollback + before/after report.
- `weigh` *(Read-Only)*: Inspect build artifacts (`dist/`, `build/`, `.next/`, `target/release/`, `bin/Release/`): top weights, duplicate bundles, leaked `.map`.

## 2. Execution
- **Module Boundary Linter (`deslop-please`)**: On Rust/TS/JS/Go/Python/Java/Kotlin/C++/Swift repos, run `deslop-please [--lang <lang>]` (Read-Only) to catch `field-leak`, shallow wrappers & module cycles before/after pruning.
- **CLI/MCP Mode** *(if `shrink-anything` or `shrink_*` MCP exists)*: `shrink-anything scan` -> `shrink-anything cut -- <check>` (add `--size dist`) -> read `.shrink/TASK.md`, merge Duplicates & judge `Risky` via `edit_file` -> `shrink-anything verify` -> `shrink-anything report`.
- **Pure-Agent Mode**:
  1. **Baseline Lock**: Run project check (`npm test`/`cargo test`/`pytest`/`go test ./...`/`dotnet test`/`.\mvnw.cmd test`). If baseline fails -> **STOP**. Record `tests_before`. Report uncovered zones without blind deletes.
  2. **Triage**: Load [references/shrink-heuristics.md](./references/shrink-heuristics.md); search across templates/HTML/YAML/SQL/README. Mark `Safe` only when zero external references exist.
  3. **Batch -> Bisect -> Cascade**: Separate unused deps (lockfile sync) from `Safe` code/file cuts. On batch check failure, binary-bisect to isolate & restore the breaking cut. Repeat `1–2` cascade passes for newly orphaned callers/deps.
  4. **Duplicates & Risky**: Keep 1 canonical clone (update callers only). Delete `Risky` (public API, reflection, framework hooks) only with proof of zero hidden entrypoints.
  5. **Report**: Emit `lines | files | deps | build size | ~tokens`, `tests_before -> tests_after`, reverted items, and undo command.

## 3. Hard Guards
- **Test Lock**: NEVER edit/delete/skip tests to pass; fail if `tests_after < tests_before`.
- **Scope**: Respect project Frozen Zones; never strip library public exports without approval; skip dead-asset scan in Unity (`ProjectSettings/`) and Unreal (`*.uproject`).
