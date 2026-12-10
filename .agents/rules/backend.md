---
trigger: glob
glob: "**/*.{rs,cs,go,py,java,kt,ts,php,rb}"
---

# BACKEND HARD GATES

> **Precedence**: Project-specific backend rules (e.g. `rust-core.md`, `backend-modulith.md`) override this generic rule. Narrow `glob` via `/customize-stack`; frontend `.ts` follows `frontend.md`.

1. **Clean Control Flow**: Ban inline FQCN/deep paths inside functions/tests (use top-level imports). Guard clauses upfront, flat happy path, no nested ternary/deep `if-else`. Prefer immutability; return empty collections over `null`; NEVER delete `default`/`_` enum guards.
2. **DRY, Precision & DB**: Reuse shared helpers (string normalize, Enum lookup, predicates, `PagedData`, `BaseResponse`, export, `CurrentUser`) & constant/i18n modules. **Money**: MUST use `BigDecimal`/`Decimal`/`DECIMAL` (ban `float`/`double`). **Clock/Reuse**: inject `Clock`/`TimeProvider`; never construct regex/formatter/HTTP client in loops. **DB**: NEVER edit executed migrations (create new w/ rollback); filter `deleted = false` + conditional unique index on soft-delete tables; never return raw Entities; ban paginated `fetch join` on collections (use projections + sort whitelist).
3. **Boundary & Lint**: Validate ONCE at API boundary (DTO/Schema); no redundant internal null checks or duplicate DB checks. Fix linter warnings (`clippy`, Roslyn, `golangci-lint`, `ruff`) surgically via `edit_file`. Functions `> 7` params -> drop derivable params first, then group into options/record.
4. **Stack Idioms (`/customize-stack`)**: Language: `[Generic]` | Fast compile (Lead/`verifier`): `[cargo check | dotnet build --no-restore | go build ./... | ./gradlew compileJava]`. Use Domain Errors/`Result`/Global Handler (ban silent swallow or `.unwrap()`/`panic!`). Avoid N+1 (batch `IN`/`JOIN`); explicit read vs write transaction scope.
