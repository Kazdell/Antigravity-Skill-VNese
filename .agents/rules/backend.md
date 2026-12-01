---
trigger: glob
glob: "**/*.{rs,cs,go,py,java,kt,ts,php,rb,c,cpp,h,hpp}"
---

# BACKEND.MD — Backend, Native & Systems Clean Code Rules

> **Thứ tự ưu tiên `glob` (`*.ts`)**: Khi cùng khớp `**/*.ts` với `frontend.md`: tệp thuộc mã nguồn Frontend (component, template, facade, UI state) **ưu tiên `frontend.md`** (không tự chạy `tsc`/build khi có live watcher); tệp thuộc dịch vụ Backend Node/TS hoặc Native/Systems áp dụng **`backend.md`**.

## 1. CLEAN CODE & FLAT CONTROL FLOW
1. **No Inline Fully-Qualified Names (FQCN / Deep Module Paths)**:
   - Cấm viết đường dẫn module/namespace/package đầy đủ lặp đi lặp lại trong thân hàm hoặc test; bắt buộc khai báo `import` / `use` / `using` tường minh ở đầu file.
2. **Guard Clauses & Flat Control Flow (No Pyramid of Doom)**:
   - Kiểm tra điều kiện biên, con trỏ/handle, quyền truy cập và trạng thái hợp lệ ngay đầu hàm (`if invalid { return/throw }`), giữ luồng xử lý chính (Happy Path) phẳng ở mức thụt lề tối thiểu.
   - Cấm lồng ghép toán tử 3 ngôi (nested ternary) hoặc chuỗi `if-else` sâu; ưu tiên dùng combinators (`map`, `and_then`, `filter`), pattern matching, hoặc tách thành helper method có tên rõ nghĩa.
3. **Immutability & Exhaustive Branching**:
   - Ưu tiên biến bất biến (`let`, `readonly`, `final`, `const`) và trả về collection rỗng thay vì `null`/`nil` khi danh sách không có phần tử.
   - Không tự ý xóa nhánh xử lý mặc định (`default` / `_`) trong `switch` / `match` nếu hệ thống dùng để bảo vệ tương thích ngược đối với dữ liệu/enum ngoài.

## 2. MANDATORY SHARED UTILITIES (DRY — REUSE OVER REINVENT)
1. **Core & Shared Library First**:
   - Tái sử dụng các module dùng chung của dự án (AOB scanner, safe RPM/WPM wrapper, overlay renderer, logger, config loader) thay vì viết lại lặp lại giữa các trainer/module.
2. **Constants, Precision & Resource Hygiene**:
   - Tập trung các offset, AOB signature, error codes vào `OFFSETS_DICTIONARY.md` / `offsets.hpp` / hằng số dùng chung; không khởi tạo lặp lại tài nguyên nặng (handle, formatter, regex, HTTP client) bên trong vòng lặp.
   - **Enterprise Data Invariants (khi làm App/Backend)**: Tiền tệ dùng kiểu thập phân chính xác (`BigDecimal`/`Decimal`, cấm `float`/`double`), thời gian inject `Clock`/UTC, cấm sửa migration DB đã chạy, bảng xóa mềm lọc `deleted = false` + conditional unique index, cấm trả raw Entity hoặc `fetch join` collection khi phân trang.

## 3. BOUNDARY VALIDATION & STATIC ANALYSIS DISCIPLINE
1. **Zero Defensive Redundancy**:
   - Validate dữ liệu đầu vào ngay tại biên (API / IPC / Config / Memory Page Boundary). Khi dữ liệu đã hợp lệ ở tầng biên, không kiểm tra trùng lặp dư thừa ở các hàm nội bộ bên dưới.
2. **Surgical Static Analysis / Linter Fixes**:
   - Khi sửa cảnh báo từ trình biên dịch hoặc linter (`clippy`, `MSVC`, `Roslyn`, `golangci-lint`, `ruff`), chỉ sửa đúng vùng lỗi bằng `edit_file` (giữ nguyên `CRLF`).
   - Khi hàm có quá nhiều tham số (`> 7`), gom nhóm các trường cùng ngữ cảnh vào `struct` / `record` / `options object`.

## 4. STACK-SPECIFIC IDIOMS (MODDING / SYSTEMS / BACKEND)
- **Lệnh kiểm tra biên dịch nhanh (Lead Agent)**: `cargo check` (Rust), `cmake --build build --config Release` (C++), `dotnet build --no-restore` (C#/.NET), `go build ./...` (Go).
- **Quy ước đặc thù**:
  - *Quản lý lỗi & Memory Safety*: Dùng `Result<T, E>` / RAII (`HandleGuard`, `unique_ptr`) để tự đóng handle/free memory; tuyệt đối không `unwrap()`/`panic!` trong code runtime hoặc bỏ qua giá trị trả về của `VirtualQueryEx` / `ReadProcessMemory`.
  - *Struct Alignment*: Với native structs giao tiếp memory game, luôn xác minh `#pragma pack` / `#[repr(C)]` khớp từng byte với `ReClass.NET`.
