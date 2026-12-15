---
name: test
description: "Write/run scoped tests & lock test count on refactor. T: viết test, chạy unit test."
---

# /test — Scoped Automated Verification

1. **Scoped Commands** *(run from target sub-repo root)*:
   - Rust: `cargo test <filter> -- --nocapture`
   - .NET: `dotnet test --no-build --filter "FullyQualifiedName~<Name>"`
   - Go: `go test -v -run "^Test<Name>$" ./path/to/pkg`
   - Python: `pytest -k "<name>" -q`
   - Gradle: `.\gradlew.bat test --tests "*<Class>.<method>"`
   - Node/TS: `npx vitest run <path>` | `npx jest <path> -t "<name>"`
2. **Invariants**:
   - **Golden I/O & Holdout**: When porting/optimizing, record observed I/O pairs and keep a holdout subset (e.g., every 5th) out of generation context.
   - **Edge-Case Matrix**: Test `NaN`, `±Infinity`, `-0.0`, empty/null, non-ASCII (UTF-16 vs codepoints), traversal (`../`), and large inputs.
   - **A/A Benchmark Control**: Run baseline-vs-baseline noise control before claiming speedups.
   - **Test-Count Lock**: Capture `tests_before` on refactor; require `tests_after >= tests_before`; NEVER edit/skip tests to force `exit 0` or bend valid prod logic to buggy test assumptions. State exact scope run.
