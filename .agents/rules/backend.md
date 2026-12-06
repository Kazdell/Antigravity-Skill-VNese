---
trigger: glob
glob: "**/*.{rs,cs,go,py,java,kt,ts,php,rb}"
---

# BACKEND RULES

> **Ưu tiên `*.ts`**: Thu hẹp `glob` qua `/customize-stack`. Khi trùng `**/*.ts` với `frontend.md`, code Frontend ưu tiên `frontend.md`, Backend Node/TS áp dụng file này.

1. **Clean Code & Control Flow**:
   - Cấm inline FQCN/deep module paths trong thân hàm/test — dùng `import`/`use`/`using` đầu file.
   - Guard clauses đầu hàm, happy path phẳng; cấm nested ternary hoặc `if-else` sâu (ưu tiên combinators, pattern matching, helper).
   - Ưu tiên bất biến (`let`/`readonly`/`final`/`const`); trả collection rỗng thay `null`/`nil`; không tự xóa nhánh `default`/`_` của `switch`/`match` bảo vệ enum ngoài.
2. **DRY, Precision & Data Discipline**:
   - Tái sử dụng shared modules cho: normalize chuỗi, Enum lookup, query predicates, `PagedData`, `BaseResponse`, file export, `CurrentUser`/`SecurityContext`; gom logic biến đổi lặp vào `*Helper`/utility và gom constant/message key vào module hằng số.
   - **Tiền tệ**: Bắt buộc `BigDecimal`/`Decimal`/`DECIMAL` — cấm `float`/`double`.
   - **Clock & Reuse**: Inject `Clock`/time provider (UTC/timezone chuẩn, tránh `now()` tĩnh); không khởi tạo formatter/regex/HTTP client trong vòng lặp.
   - **DB**: Cấm sửa migration/changelog đã chạy (luôn tạo migration mới có rollback); bảng soft-delete luôn lọc `deleted = false` + conditional unique index; cấm trả raw Entity ra API và cấm `fetch join` collection khi phân trang (dùng projection + whitelist sort).
3. **Boundary Validation & Lint Fixes**:
   - Validate 1 lần tại API biên (DTO/Schema); cấm check `null`/rỗng dư thừa ở Domain Service hay query DB lặp lại những gì Service đã lock/check.
   - Sửa linter (`clippy`, `Roslyn/Sonar`, `golangci-lint`, `ruff`) chỉ chạm đúng vùng lỗi bằng `edit_file` (`CRLF` safe). Hàm `> 7` tham số: bỏ tham số suy diễn được trước rồi mới gom `struct`/`record`/options.
4. **Stack Idioms (`/customize-stack` để điền)**:
   - Ngôn ngữ: `[Chưa chuyên biệt hóa]` | Compile nhanh (Lead/`verifier`): `[VD: cargo check | dotnet build --no-restore | go build ./... | ./gradlew compileJava]`
   - Lỗi: dùng Domain Error / `Result` / Global Handler (cấm nuốt lỗi hay `unwrap()`/`panic!` nghiệp vụ). DB: tránh N+1, dùng batch `IN`/`JOIN`, rõ phạm vi transaction (read vs write).
