---
name: customize-stack
description: >-
  Chuyên biệt hóa bộ .agents (rules, build/test commands, coding idioms) cho
  ngôn ngữ / framework đích cụ thể (Rust, .NET/C#, Go, Python/FastAPI, Java 21 /
  Spring Modulith, Angular 19-21 Signals, Node/TS...). Kích hoạt khi người dùng
  yêu cầu "cấu hình phù hợp cho ngôn ngữ X" hoặc "init stack".
---

# /customize-stack — Target Stack Specialization

Khi người dùng yêu cầu: *"Hãy cấu hình bộ `.agents` này phù hợp cho ngôn ngữ/framework X"*, hãy thực hiện quy trình 4 bước dưới đây để chuyên biệt hóa phần công nghệ đích mà vẫn giữ nguyên 100% kỷ luật **Zero-Waste, Karpathy Protocol, Frozen Design System và Unified 3-Tier Native Swarm**.

---

## Quy Trình 4 Bước Chuyên Biệt Hóa

### Bước 1: Nhận Diện Ngôn Ngữ / Framework Mục Tiêu
1. Nếu workspace đã có dự án, kiểm tra nhanh file manifest (`pom.xml`, `build.gradle`, `package.json`, `angular.json`, `Cargo.toml`, `*.sln`/`*.csproj`, `go.mod`, `pyproject.toml`).
2. Nếu người dùng chỉ nêu tên ngôn ngữ/framework, áp dụng ngay **Preset Chuẩn Thực Chiến** bên dưới.

### Bước 2: Chuyên Biệt Hóa Bộ Rules (`.agents/rules/`)
Dùng `edit_file` cập nhật:
1. **`rules/backend.md`**:
   - Thu hẹp `glob` ở frontmatter về đúng đuôi file ngôn ngữ đích (`**/*.java`, `**/*.rs`, `**/*.cs`, `**/*.go`, `**/*.py`).
   - Điền chi tiết mục **4. STACK-SPECIFIC IDIOMS**: kiến trúc module, quản lý lỗi, truy vấn DB, thời gian/tiền tệ và lệnh kiểm tra biên dịch/test nhanh.
2. **`rules/frontend.md`** *(nếu có Frontend)*:
   - Thu hẹp `glob` và bổ sung quy ước riêng của framework UI đích (component, state, router, linter, vùng Design System đóng băng).
3. **`rules/testing-mandatory.md`**:
   - Cập nhật đúng lệnh kiểm tra biên dịch 1 lần ở cuối và cú pháp scoped test khớp công cụ build của dự án.

### Bước 3: Chuyên Biệt Hóa Core Skills (`.agents/skills/`)
Dùng `edit_file` cập nhật lệnh build/lint/test và cấu trúc tầng trong:
- `skills/create/SKILL.md`: Khung tầng thư mục chuẩn của stack đích.
- `skills/audit/SKILL.md`: Linter/static analysis cụ thể (`clippy`, `SonarQube`, `Biome`, `ESLint`, `ruff`, `golangci-lint`).
- `skills/test/SKILL.md`: Cú pháp chạy scoped test chuẩn của dự án.

### Bước 4: Bổ Sung Skill Đặc Thù Dự Án (Tuỳ Chọn)
Chỉ tạo thêm skill nội bộ dự án khi có quy ước nghiệp vụ hoặc thư viện riêng lặp lại nhiều lần (tuyệt đối không tạo skill alias rỗng hay trùng với skill nền).

---

## Tham Chiếu Nhanh: Presets Chuẩn Thực Chiến

### ☕ 1. Preset **Java 21 / Spring Boot 3.x + Spring Modulith** (`glob: "**/*.java"`)
- **Single Cold-JVM Verification (1 lệnh duy nhất ở cuối)**:
  - Maven: `.\mvnw.cmd test "-Dtest=ModularityTest,*I18nKeysTest,<ScopedTest>"` *(hoặc `.\mvnw.cmd test-compile` nếu chỉ kiểm biên dịch; cấm tách rời `test-compile` rồi mới chạy `test`)*.
  - Gradle: `.\gradlew.bat test --tests "*ModularityTest" --tests "*<ScopedTest>"`.
- **Modulith & Access Modifier Boundary**:
  - Package-by-feature (`<base>.<feature>`); tách sub-feature `<feature>/<sub>/` 1 chiều (`root -> sub -> root.dto`) khi feature `> 25` files hoặc Service `> 300` dòng.
  - **`public` CHỈ gồm**: `<Feature>Api` (bắt buộc có Javadoc), `dto/` (`@NamedInterface("dto")`), Guard/SPI, Domain Event `record` (chỉ ID + giá trị).
  - **`package-private` cho toàn bộ phần còn lại**: Controller (method `public`), Service, Entity, Repository, Mapper, `<Feature>Error`, `*Cache`, `*KafkaListener`.
  - **Liên feature**: Tham chiếu bằng `UUID` (`VARCHAR(36)`, **cấm `@ManyToOne`/FK xuyên feature**); gọi qua `<Other>Api`, Guard hoặc Spring Event (cấm Kafka nội bộ giữa các module cùng service).
- **Clean Code, REST, DB & i18n Idioms**:
  - Cấm wildcard `import .*` và Inline FQCN; dùng `@RequiredArgsConstructor` (cấm field `@Autowired`).
  - **Entity**: `@Getter @NoArgsConstructor(PROTECTED)` + `@FieldNameConstants` (cấm `@Setter`/`@Data`/`@EqualsAndHashCode`/`@ToString`); đổi trạng thái qua domain method; inject `Clock` cho thời gian; tiền dùng `BigDecimal` (`NUMBER(19,2)`, cấm `float`/`double`).
  - **DTO & Controller**: Request DTO `@Getter @Setter` + `@TrimAndValid` (`@Valid @Nested`); Response/Summary dùng `record`. Base `/api/v1/<kebab-plural>`, `/search` trước `/{id}`, đổi trạng thái `POST /{id}/<verb>`. Controller cấm trả `ResponseEntity`/`void` — thao tác ghi trả `IdResponse.of(repository.saveAndFlush(entity))`.
  - **Error, Swagger & i18n**: Lỗi duy nhất qua enum `<Feature>Error implements ErrorCode`; Swagger dùng `@Tag`, `@Operation`, `@ApiErrors` (cấm `@ApiResponse`); đồng bộ đủ key validation/error/enum trong `messages_vi.properties` (ASCII `\uXXXX`, nháy đơn `''`) và `messages_en.properties`.
  - **Query & Migration**: JPQL `@Query` + projection (cấm load entity rồi map, cấm `fetch join` collection khi paging), lọc `deleted = false`, `LIKE ... ESCAPE '\\'`, sort qua `SortWhitelist`. Liquibase đặt tên `UPPER_SNAKE`, có `preConditions` + `rollback`, conditional unique index cho `DELETED = 0`, cấm sửa `changeSet` đã chạy.

### 🅰️ 2. Preset **Angular 19–21 (Standalone + Signals)** (`glob: "**/*.{ts,html,scss}"`)
- **Lint & Verification (1 lần ở cuối)**: `pnpm lint` (Biome/ESLint) — **cấm** chạy `biome format --write` trùm lên `core/`/`layout/` và kiểm tra `git diff --stat` không chạm vùng đóng băng (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/`).
- **Architecture & Signals**:
  - 100% Standalone Components + `ChangeDetectionStrategy.OnPush` + Signals (`signal`, `computed`, `input`, `output`, `inject()`; cấm `NgModule`, constructor DI, `@Input`/`@Output`, `*ngIf`/`*ngFor` — dùng `@if`/`@for (...; track ...)`/`@switch`).
  - Cấu trúc `features/<domain>/{data-access, pages, components, models}` + `<domain>.routes.ts` (lazy-load `loadComponent`/`loadChildren`, gắn route guard & `MODULE_ACCESS` + menu).
  - **Luồng bất biến**: `Component -> Facade -> Abstract XxxApi -> XxxMockApi | XxxHttpApi` (chọn binding duy nhất tại `api.providers.ts`; cấm Component inject `XxxApi`/`HttpClient`; cấm import `mock/` ngoài `mock/` và `api.providers.ts`).
  - 1 Facade theo thực thể/màn; gộp màn Thêm/Sửa/Xem tương đồng bằng `mode` thay vì nhân bản component.
- **Angular Gotchas Thực Chiến (Chống Bug Ngầm)**:
  - **Đọc `rxResource` an toàn**: Qua helper guard `hasValue()` (VD `resourceValue(r)`), không gọi trực tiếp `r.value()` khi resource đang lỗi; `toSignal(http$)` bắt buộc bọc `catchError`.
  - **Cleanup**: Dùng `takeUntilDestroyed(destroyRef)` / `take(1)` / `DestroyRef.onDestroy()` (cấm implement `OnDestroy`).
  - **Anti Double-Toast**: Request tự bắt lỗi cục bộ phải truyền ngữ cảnh tắt global interceptor toast (VD `silentHttpErrors([status])`).
  - **UI & Form Traps**: `effect()` có reset form bắt buộc bọc `untracked(...)`; dialog gắn `[focusOnShow]="false"` + `appendTo="body"` (select/datepicker trong dialog cũng `appendTo="body"`); cấm truyền `new Date()` tạo mới mỗi lượt render vào binding; cấm hex/rgb cứng (dùng design tokens); cấm `[innerHTML]`/`bypassSecurityTrust*` với dữ liệu thô; nút chỉ có icon bắt buộc có `aria-label`.

### 🦀 3. Preset **Rust Backend Production (Axum / Actix-web + SQLx)** (`glob: "**/*.rs"`)
- **Fast Clippy & Check (1 lần ở cuối)**: `cargo clippy --workspace --all-targets -- -D warnings -W clippy::unwrap_used -W clippy::expect_used` (hoặc `cargo check --workspace` khi cần nhanh).
- **Scoped Test Command**: `cargo test <test_name_filter> -- --nocapture` (hỗ trợ `#[sqlx::test]` cho DB thật).
- **Idioms Cốt Lõi**: Dùng `?` + `thiserror` (`AppError` map qua `IntoResponse`/`ResponseError`, **cấm `unwrap()`/`expect()` trong nghiệp vụ**); tách `routes -> service -> repo` (service không import HTTP types); dùng `spawn_blocking` cho Argon2/CPU-bound; `rust_decimal::Decimal` + `i64` serialize sang `string` khi giao tiếp Web JS/TS.
- **Rust Production Reference (nạp khi làm dự án Rust Backend)**: Đọc đầy đủ quy tắc production (workspace lints, vertical slices, ownership, async locks, SQLx offline/transactions, health & gotchas Axum 0.7 vs 0.8 / Actix-web) tại [references/rust-production.md](./references/rust-production.md) và kỹ năng [`rust-backend-patterns`](../rust-backend-patterns/SKILL.md).

### 🟣 4. Preset **.NET / C#** (`glob: "**/*.cs"`)
- **Fast Compile Check (1 lần ở cuối)**: `dotnet build --no-restore -v q`.
- **Scoped Test Command**: `dotnet test --no-build --filter "FullyQualifiedName~<TestClassOrMethod>"`.
- **Idioms**: Dùng `.AsNoTracking()` cho truy vấn đọc, truyền `CancellationToken` xuyên suốt, `record` bất biến cho DTO, `decimal` cho tiền tệ, `TimeProvider` cho thời gian, và Primary Constructors.

### 🐹 5. Preset **Go (Golang)** (`glob: "**/*.go"`)
- **Fast Compile Check (1 lần ở cuối)**: `go build ./...` (và `go vet ./...`).
- **Scoped Test Command**: `go test -v -run "^Test<Name>$" ./path/to/pkg`.
- **Idioms**: Bọc lỗi tường minh `fmt.Errorf("...: %w", err)`, truyền `context.Context` ở tham số đầu tiên, struct/interface tối giản không over-abstract.

### 🐍 6. Preset **Python / FastAPI Production** (`glob: "**/*.py"`)
- **Fast Lint / Type Check (1 lần ở cuối)**: `uv run ruff check .` (hoặc `ruff check . && ty check` / `mypy <path>`).
- **Scoped Test Command**: `uv run pytest -k "<test_name>" -q` (hoặc `pytest -k "<test_name>" -q`).
- **Idioms Cốt Lõi**: `pydantic` v2 (`extra="forbid"`, tách `Create/Update/Read`), type hints 100%, `Decimal` cho tiền tệ, `datetime.now(timezone.utc)` (tránh naive datetime), `async_sessionmaker(expire_on_commit=False)` + `lazy="raise"` chống N+1.
- **FastAPI Production Reference (nạp khi làm dự án FastAPI)**: Đọc đầy đủ 28 quy tắc production (Router $\rightarrow$ Service $\rightarrow$ Model, 1 transaction/use case, `Annotated` dependencies, multi-tenancy `organization_id` $\rightarrow$ 404, Alembic expand-migrate-contract, pure-ASGI middleware, Argon2/PyJWT, Redis rate limit, async worker/SSE, Postgres testcontainers) tại [references/fastapi-production.md](./references/fastapi-production.md).
