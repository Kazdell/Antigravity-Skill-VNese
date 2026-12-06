---
trigger: model_decision
description: "Fix bugs, analyze errors, investigate issues, run tests, or troubleshoot code."
---

# DEBUG PROTOCOL

1. **Sherlock Mode (`<= 3` Files)**: Chỉ đọc đúng chuỗi gọi `Handler -> Service -> Repository` (`<= 3` file). **CẤM** grep/đọc lan sang phân hệ khác, nhảy BE $\leftrightarrow$ FE, hay chạy lệnh OS (`Get-Process`, `Get-CimInstance`, `Get-NetTCPConnection`). Nếu đọc xong `<= 3` file vẫn thiếu tham số đầu vào từ User, dừng ngay và hỏi rõ.
2. **Testing Guard**: Theo `testing-mandatory.md` — không tự viết/chạy unit test khi không được yêu cầu; chỉ chạy 1 lần compile/scoped check ở thư mục BE khi sửa BE.
3. **Surgeon Fix & 3-Strike Stop**: Khoanh vùng đúng nguyên nhân gốc -> sửa bằng `edit_file` (không vá triệu chứng hay thêm check phòng thủ thừa) -> tự dọn log/import thừa -> verify. Nếu **3 lần sửa liên tiếp** vẫn lỗi cùng triệu chứng, **DỪNG vá bề mặt**, rà lại giả định/contract/kiến trúc để User quyết định.
4. **Report Format**: `[Lỗi] -> [Nguyên nhân gốc] -> [Giải pháp] -> [Phòng ngừa]`.
