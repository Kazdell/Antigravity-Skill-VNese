---
trigger: glob
glob: "**/*.{rs,cs,go,py,java,kt,ts,php,rb,c,cpp,h,hpp}"
---

# BACKEND & NATIVE RULES

> **Ưu tiên `*.ts`**: Code Frontend ưu tiên `frontend.md`, Backend Node/TS hoặc Native/Systems áp dụng file này.

1. **Clean Code & Control Flow**:
   - Cấm inline FQCN/deep module paths trong thân hàm/test — dùng `import`/`use`/`using` đầu file.
   - Guard clauses (biên, con trỏ/handle, quyền, trạng thái) đầu hàm, happy path phẳng; cấm nested ternary hoặc `if-else` sâu (ưu tiên combinators, pattern matching, helper).
   - Ưu tiên bất biến (`let`/`readonly`/`final`/`const`); trả collection rỗng thay `null`/`nil`; không tự xóa nhánh `default`/`_` bảo vệ enum ngoài.
2. **DRY, Offsets & Data Discipline**:
   - Tái sử dụng shared utilities (AOB scanner, safe RPM/WPM wrapper, overlay renderer, logger, query predicates, `PagedData`, `BaseResponse`, `CurrentUser`).
   - Gom offset/AOB/error codes vào `OFFSETS_DICTIONARY.md` / `offsets.hpp` / hằng số chung; không khởi tạo handle/regex/formatter/HTTP client trong vòng lặp.
   - **Backend Data**: Tiền tệ bắt buộc `BigDecimal`/`Decimal` (cấm `float`/`double`), inject `Clock`/UTC, cấm sửa migration DB đã chạy, bảng soft-delete lọc `deleted = false` + conditional unique index, cấm trả raw Entity hoặc `fetch join` collection khi paging.
3. **Boundary Validation & Lint Fixes**:
   - Validate 1 lần tại biên (API/IPC/config/memory page boundary); cấm check `null`/rỗng dư thừa ở tầng nội bộ dưới.
   - Sửa linter (`clippy`, `MSVC`, `Roslyn`, `golangci-lint`, `ruff`) đúng vùng lỗi bằng `edit_file` (`CRLF` safe). Hàm `> 7` tham số: bỏ tham số suy diễn được rồi gom `struct`/`record`/options.
4. **Native & Modding Idioms**:
   - **Compile nhanh (Lead/`verifier`)**: `cargo check`, `cmake --build build --config Release`, `dotnet build --no-restore`, `go build ./...`.
   - **Safety & Alignment**: Dùng `Result<T, E>` / RAII (`HandleGuard`, `unique_ptr`), cấm `unwrap()`/`panic!` runtime hay bỏ qua return value của `VirtualQueryEx`/`ReadProcessMemory`; luôn verify `#pragma pack` / `#[repr(C)]` khớp từng byte với `ReClass.NET`.
