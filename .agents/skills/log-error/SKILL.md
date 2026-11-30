---
name: log-error
description: >-
  Ghi nhận lỗi có hệ thống vào ERRORS.md (phân loại mức độ nghiêm trọng, nguyên
  nhân gốc, giải pháp đã áp dụng và biện pháp phòng ngừa tái phát).
---

# /log-error — Systematic Error Logging & Prevention

Ghi chép lại các lỗi kỹ thuật đáng chú ý vào `ERRORS.md` của dự án để tích lũy bài học và ngăn tái phát.

## Quy Trình 5 Bước

1. **Thu Thập & Phân Loại Lỗi**:
   - Xác định loại lỗi (`Build` / `Runtime` / `Logic` / `Integration` / `Security`) và mức độ (`Critical` / `High` / `Medium` / `Low`).
2. **Ghi Nhận Chuẩn Vào `ERRORS.md`**:
   - Dùng `write_file(Append: true)` hoặc `edit_file` thêm mục mới vào `ERRORS.md` theo mẫu:
     ```markdown
     ## [YYYY-MM-DD HH:mm] - <Tiêu đề lỗi ngắn gọn>
     - **Type / Severity**: `<Type>` / `<Severity>`
     - **Location**: `<file_path>:<line>`
     - **Root Cause**: <Giải thích nguyên nhân gốc>
     - **Fix Applied**: <Tóm tắt cách sửa>
     - **Prevention**: <Quy tắc / test ngăn lỗi lặp lại>
     - **Status**: Fixed
     ```
3. **Sửa Lỗi & Kiểm Chứng**:
   - Áp dụng bản sửa lỗi gọn chuẩn và xác minh không còn tái phát.
4. **Cập Nhật Guardrail (Nếu Lặp Lại >= 2 Lần)**:
   - Đề xuất bổ sung test case hoặc cập nhật `.agents/rules/` của dự án.
