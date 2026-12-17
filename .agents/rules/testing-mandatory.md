---
trigger: model_decision
description: "Run builds, typechecks, unit/integration tests, or write test mocks."
---

# ON-DEMAND & SCOPED TESTING

1. **On-Demand & Single-Verifier**: NEVER write/run unit tests or full suites (`cargo test`, `dotnet test`, `go test ./...`, `pytest`, `mvnw/gradlew test`, `tsc`) unrequested. Only Lead (or single Swarm `verifier` after all authors finish) runs 1 compile/scoped check at BE service root at end.
2. **Scoped & Single Cold-JVM**: Target exact module/class/fn (`cargo test <fn>`, `dotnet test --filter <Name>`, `go test -run <Name>`, `pytest -k <name>`, `.\mvnw.cmd test "-Dtest=..."`, `gradlew test --tests *...`). On Maven/Gradle Windows, combine arch/i18n/feature tests into 1 command (never separate `test-compile`).
3. **Realistic Mocks**: Match real domain contracts/errors (never fake `null`); fix bad mocks instead of adding defensive prod checks.
4. **Cache & Log Cap**: Mid-session checks `<= 45s` (`> 60s` drops Prompt Cache); cap output `<= 8.8 KB` UTF-8 (Head-Tail/`scratch/`).
5. **API Collection & Smoke Tests**: Default to **Bruno** (`.bru` + `bru run` CLI) or `cURL`; NEVER generate Postman collections.
