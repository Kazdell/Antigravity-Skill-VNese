---
name: audit
description: >-
  Kiểm tra chất lượng toàn diện trước khi bàn giao: Security Scan, Lint/Type
  Check, Clean Code / Zero Defensive Redundancy, Evidence Provenance (cho RE) và
  Code Review trên git diff. Hỗ trợ tách Swarm Verifiers cho dự án lớn.
---

# /audit — Comprehensive Quality, Security & Clean-Code Gate

Quy trình thẩm định toàn diện chất lượng mã nguồn, bảo mật và bằng chứng dịch ngược trước khi bàn giao.

## Các Chế Độ Gọi Nhanh
- `/audit` — Chạy toàn bộ quy trình kiểm định 4 bước bên dưới.
- `/audit security` — Tập trung quét lỗ hổng phụ thuộc, hardcoded secrets và auth/validation biên.
- `/audit review` — Tập trung review `git diff` theo chuẩn Clean Code & Zero Defensive Redundancy.

## Quy Trình 4 Bước Thẩm Định

### Bước 1: Khoanh Vùng Thay Đổi (`git diff`) & Trạng Thái Phiên
- Kiểm tra danh sách file thay đổi (`git status --short`, `git diff --name-only`) và đọc trực tiếp các vùng sửa đổi bằng `read_file`.
- Nếu dự án lớn (`> 5` files nhiều mảng), có thể bật Native Swarm với 2–3 `verifier` chuyên trách (Security, Logic/Contract, Clean Code) đọc song song trên `workspace: "inherit"`.
- Đảm bảo mọi phiên phân tích nhị phân/runtime tạm thời đã được đóng sạch.

### Bước 2: Checklist Chất Lượng & Bảo Mật
- [ ] **Clean Code & Minimalism**: Không còn biến rác giả mã (`v1`, `sub_...`), không check null/rỗng dư thừa lặp lại sau tầng Boundary Validation, không tạo abstraction thừa chỉ dùng 1 lần.
- [ ] **Security Guardrails**: Không lộ secret/token cứng trong code, truy vấn DB tham số hóa chống SQLi, đầu vào API có schema validation đầy đủ.
- [ ] **Evidence Provenance (nếu là tác vụ RE)**: Phân tách rõ `Observed` vs `Inferred` vs `Unknown`, có trích dẫn tọa độ hàm/offset hoặc `evidence_id`.

### Bước 3: Kiểm Chứng Biên Dịch / Lint / Type Check
- Tại thư mục gốc của phân hệ vừa sửa, chạy kiểm tra biên dịch / typecheck nhanh (`cargo check`, `dotnet build --no-restore`, `npx tsc --noEmit`, `go vet ./...`, v.v.) — phải đạt `0 errors`.

### Bước 4: Báo Cáo Ngắn Gọn
- Tổng hợp trạng thái `PASS` / `FAIL` và liệt kê phát hiện (nếu có) theo mức độ `[Blocker]` -> `[Warning]` -> `[Suggestion]` kèm link file và dòng code.
