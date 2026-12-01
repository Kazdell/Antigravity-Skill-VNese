---
name: test
description: >-
  Chạy kiểm thử có chọn lọc (Scoped Test Runner) theo từng ngôn ngữ và viết
  kiểm thử tương đương Đầu vào - Đầu ra chuẩn (Golden I/O & Unit Tests).
---

# /test — Scoped Automated Testing & Verification

Chạy đúng tập kiểm thử mục tiêu để xác minh nhanh mà không làm chậm máy bởi toàn bộ test suite lớn.

## 1. Lệnh Kiểm Thử Có Chọn Lọc Theo Ngôn Ngữ (Scoped Execution)

Di chuyển vào thư mục gốc của phân hệ mục tiêu và chỉ chạy filter cần thiết:
- **Rust**: `cargo test <filter> -- --nocapture`
- **.NET**: `dotnet test --no-build --filter "FullyQualifiedName~<ClassOrMethod>"`
- **Go**: `go test -v -run "^Test<Name>$" ./path/to/pkg`
- **Python**: `pytest -k "<test_name>" -q`
- **Java (Gradle)**: `.\gradlew.bat test --tests "*<ClassName>.<methodName>"`
- **Node.js / TS**: `npx vitest run <path>` hoặc `npx jest <path> -t "<name>"`

## 2. Nguyên Tắc Viết Test Sạch
- Tập trung kiểm thử hành vi biên (edge cases), hợp đồng dữ liệu và các vector thực tế (`Observed` Golden I/O nếu tái tạo tính năng).
- Không sửa bẻ cong logic sản phẩm đúng chỉ để chiều theo một giả định sai trong bài test.
