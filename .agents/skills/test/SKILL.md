---
name: test
description: "Chạy kiểm thử chọn lọc (Scoped Test), khóa số lượng test khi refactor & Golden I/O, holdout, benchmark A/A."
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

## 2. Nguyên Tắc Viết Test Sạch & Kiểm Chứng Tương Đương (`fast-anything`)
- **Golden I/O & Holdout Validation**: Khi tái tạo, tối ưu hoặc port hàm sang ngôn ngữ khác, ghi nhận cặp Đầu vào – Đầu ra thực tế (*Observed Golden I/O*) và **giữ ẩn một tập ca holdout** (VD: mỗi ca thứ 5) khỏi ngữ cảnh sinh code để chống "học vẹt" case mẫu.
- **Ma Trận Edge-Case Bắt Buộc**: Mọi hàm xử lý số/chuỗi/dữ liệu phải có ca kiểm thử biên gồm `NaN`, `±Infinity`, `-0.0`, giá trị rỗng/null, ký tự non-ASCII (đối chiếu UTF-16 code units vs Unicode code points), và input kích thước lớn.
- **Benchmark Chống Nhiễu (A/A Control)**: Không đo 1 lần rồi kết luận tăng tốc; chạy đối chứng bản gốc vs bản gốc (A/A) để đo độ nhiễu nền và xác nhận tốc độ mỗi lượt gọi thực sự cải thiện trước khi bật thay thế.
- **Test-Count Invariant & Immutability Gate (`shrink-anything`)**: Trước khi refactor/dọn code, chạy baseline và khóa số lượng test (`tests_after >= tests_before`); **cấm** sửa, xóa hoặc skip file test để ép `exit 0`. Nếu lệnh test không in số lượng ca chạy, nêu rõ chỉ xác minh được qua exit code.
- Không sửa bẻ cong logic sản phẩm đúng chỉ để chiều theo một giả định sai trong bài test.
