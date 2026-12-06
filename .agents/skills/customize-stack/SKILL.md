---
name: customize-stack
description: "Chuyên biệt hóa .agents (rules, build/test) theo stack (Java, Angular, Rust, .NET, Go, Python); 'init stack'."
---

# /customize-stack — Target Stack Specialization

Chuyên biệt hóa công nghệ đích cho bộ `.agents` mà giữ nguyên **Zero-Waste, Karpathy Protocol, Frozen Design System và Unified 3-Tier Native Swarm**.

## Quy Trình 4 Bước
1. **Nhận diện stack**: Quét nhanh manifest (`pom.xml`, `build.gradle`, `package.json`, `angular.json`, `Cargo.toml`, `*.sln`/`*.csproj`, `go.mod`, `pyproject.toml`) hoặc lấy trực tiếp từ yêu cầu.
2. **Cập nhật `.agents/rules/`** (`edit_file`):
   - `rules/backend.md`: thu hẹp `glob` + điền mục 4 (`STACK-SPECIFIC IDIOMS` & lệnh compile nhanh).
   - `rules/frontend.md` *(nếu có FE)*: thu hẹp `glob` + quy ước UI/Design System.
   - `rules/testing-mandatory.md`: cập nhật cú pháp compile 1x & scoped test.
3. **Cập nhật Core Skills**: Chỉnh khung tầng & lệnh trong `skills/create/SKILL.md`, `skills/audit/SKILL.md`, `skills/test/SKILL.md`.
4. **Skill đặc thù (tùy chọn)**: Chỉ tạo thêm nếu có quy ước nghiệp vụ lặp lại nhiều lần (cấm alias rỗng).

## Presets Nhanh (Nạp reference tương ứng khi áp dụng)
- **Java 21 / Spring Modulith** (`**/*.java`): `.\mvnw.cmd test "-Dtest=ModularityTest,*I18nKeysTest,<ScopedTest>"` | `package-private` mặc định, `UUID` liên feature -> [references/java-spring-modulith.md](./references/java-spring-modulith.md)
- **Angular 19–21 Signals** (`**/*.{ts,html,scss}`): `pnpm lint`, Standalone + OnPush + Signals, `Component -> Facade -> Api`, `silentHttpErrors` -> [references/angular-signals.md](./references/angular-signals.md)
- **Rust Backend** (`**/*.rs`): `cargo clippy --workspace --all-targets -- -D warnings -W clippy::unwrap_used -W clippy::expect_used` | `cargo test <filter>` | `?` + `thiserror`, `routes -> service -> repo`, `rust_decimal` -> [references/rust-production.md](./references/rust-production.md) & [`rust-backend-patterns`](../rust-backend-patterns/SKILL.md)
- **.NET / C#** (`**/*.cs`): `dotnet build --no-restore -v q` | `dotnet test --no-build --filter "FullyQualifiedName~<Test>"` | `.AsNoTracking()`, `CancellationToken`, `record`, `decimal`, `TimeProvider`, Primary Constructors.
- **Go** (`**/*.go`): `go build ./... && go vet ./...` | `go test -v -run "^Test<Name>$" ./pkg` | `fmt.Errorf("...: %w", err)`, `context.Context` đầu tiên, interface tối giản.
- **Python / FastAPI** (`**/*.py`): `uv run ruff check .` | `uv run pytest -k "<test>" -q` | `pydantic` v2 (`extra="forbid"`), `Decimal`, `datetime.now(timezone.utc)`, `lazy="raise"` -> [references/fastapi-production.md](./references/fastapi-production.md)
