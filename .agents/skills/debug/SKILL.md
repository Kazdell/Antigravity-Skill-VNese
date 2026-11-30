---
name: debug
description: >-
  Điều tra và sửa lỗi có hệ thống (Sherlock Mode <= 3 files -> Loại trừ giả
  thuyết bằng bằng chứng -> Sửa đúng nguyên nhân gốc -> Kiểm chứng không hồi quy).
---

# /debug — Systematic Root-Cause Debugging

Quy trình tìm nguyên nhân gốc và sửa lỗi chính xác như dao mổ, tránh sửa mò hoặc thêm code che giấu lỗi.

## Quy Trình 4 Bước

### 1. Thu Thập Triệu Chứng & Khoanh Vùng (`<= 3` Files)
- Đọc chính xác thông báo lỗi / stack trace / hành vi lệch.
- Chỉ lần theo chuỗi gọi trực tiếp liên quan đến lỗi (tối đa `3` file đầu tiên trước khi mở rộng).

### 2. Lập Ma Trận Giả Thuyết & Loại Trừ (CoT Elimination)
- Nêu ít nhất 2 giả thuyết khả dĩ nhất sắp xếp theo xác suất (VD: sai kiểu/offset/endianness, điều kiện biên ngược dấu, thiếu khởi tạo state/dependency).
- Đối chiếu trực tiếp với code/log thực tế để bác bỏ giả thuyết sai trước khi chạm vào file.

### 3. Phẫu Thuật Nguyên Nhân Gốc (`edit_file`)
- Sửa đúng điểm phát sinh lỗi gốc; **tuyệt đối không** dùng `try/catch` rỗng nuốt lỗi.
- Tự dọn sạch mọi dòng log tạm phát sinh trong quá trình debug.

### 4. Kiểm Chứng Tối Thiểu (Zero Regression)
- Chạy kiểm tra biên dịch hoặc scoped test của đúng hàm/module vừa sửa.
- Báo cáo gọn: `[Triệu chứng] -> [Nguyên nhân gốc] -> [Cách sửa] -> [Kết quả kiểm chứng]`.
