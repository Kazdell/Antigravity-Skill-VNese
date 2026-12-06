---
trigger: model_decision
description: "Run builds, typechecks, unit/integration tests, or write test mocks."
---

# ON-DEMAND & SCOPED TESTING

1. **On-Demand & Single-Verifier**: Cấm tự viết/chạy unit test hoặc full test suite (`cargo test`, `dotnet test`, `go test ./...`, `pytest`, `mvnw test`, `gradlew test`, `tsc`) khi chưa được yêu cầu. Chỉ Lead (hoặc duy nhất `verifier` trong Swarm sau khi authors xong) vào thư mục BE vừa sửa chạy compile/test **1 lần ở cuối** (cấm authors/scouts build/test song song).
2. **Scoped & Single Cold-JVM**: Khi được yêu cầu test, chạy đúng module/class/hàm mục tiêu (`cargo test <name>`, `dotnet test --filter <Name>`, `go test -run <Name>`, `pytest -k <name>`, `.\mvnw.cmd test "-Dtest=..."`, `gradlew test --tests *...`). Trên Maven/Gradle Windows, gộp architecture/i18n/feature test vào **1 lệnh duy nhất** (không chạy `test-compile` riêng).
3. **Realistic Mocks**: Mock đúng hợp đồng domain (trả domain error chuẩn, không trả `null` sai contract); sửa mock/input sai thay vì thêm check phòng thủ vào production code.
4. **Cache & Log Cap**: Giữ kiểm tra giữa phiên `<= 45s` (tránh rớt Prompt Cache `60s`), bản đầy đủ để cuối phase; giới hạn output `<= 8.8 KB` UTF-8 (Head-Tail hoặc ghi `scratch/`).
