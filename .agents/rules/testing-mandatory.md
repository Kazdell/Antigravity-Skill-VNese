---
trigger: model_decision
description: "When running builds, typechecks, unit/integration tests, or writing test mocks"
---

# ON-DEMAND & SCOPED TESTING RULE (ZERO-WASTE)

1. **On-Demand Testing & Single-Verifier Build Ownership**:
   - **FORBIDDEN**: Do NOT automatically write unit tests or run full test suites (`cargo test`, `dotnet test`, `go test ./...`, `pytest`, `mvnw test`, `gradlew test`, or `npx.cmd tsc`) unless explicitly requested by the user.
   - Only the Lead agent (or the single designated `verifier` in Native Swarm after all authors finish) navigates to the modified Backend service directory and runs the fast compile/test command **once** at the very end. Authors and read-only scouts are strictly forbidden from running concurrent builds/tests (prevents `target/` locks and redundant Cold-JVM startups).
2. **Strictly Scoped Execution & Single Cold-JVM Rule**:
   - When asked to test, navigate to the target service directory and run **ONLY** the target test module, class, or function using the runner's filter flag (e.g., `cargo test <test_name>`, `dotnet test --filter <TestName>`, `go test -run <TestName>`, `pytest -k <test_name>`, `.\mvnw.cmd test "-Dtest=ModularityTest,*I18nKeysTest,<TargetTest>"`, `gradlew test --tests *TargetTestClass`).
   - **Single Cold-JVM Invocation**: On JVM/Windows projects (Maven/Gradle), NEVER run `test-compile` separately before running `test` (since `test` already includes `test-compile`); combine architecture, i18n, and scoped feature tests into **one single command** at the end.
   - **FORBIDDEN**: Running the entire project's test suite unless explicitly requested by the user.
3. **Realistic Mocks & Test-First Diagnosis**:
   - Mock realistic domain contracts (return proper domain errors/exceptions instead of unrealistic `null` where the contract forbids it). If a test fails after refactoring, fix the flawed test mock/input first—never add defensive clutter to production code just to appease an outdated test.
4. **Cache-Safe Timeouts & Head-Tail Error Output**:
   - Keep mid-session compile/scoped test checks **`<= 45s`** (defer `> 60s` full suites to phase end) so inter-turn gaps stay under Antigravity's `60s` Prompt Cache TTL threshold.
   - Cap inline test/build output to **`<= 8.8 KB` UTF-8** using **Head-Tail folding** (initial root-cause failure + final summary/stack tail) or redirect huge logs to `scratch/` to prevent `output.txt` disk spills.
