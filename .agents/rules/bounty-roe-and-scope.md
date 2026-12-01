---
trigger: model_decision
description: "When conducting authorized bug bounty hunting, web/API security assessment, scope triage, vulnerability validation, or drafting disclosure reports"
---

# bounty-roe-and-scope.md — Rules of Engagement & Scope Guardrails

## 1. HARD RoE GATE (CỔNG PHẠM VI BẮT BUỘC)
1. **Bắt buộc có hồ sơ ủy quyền hợp lệ**: Trước khi thực hiện bất kỳ thao tác kiểm thử chủ động nào (probe, crawl, gửi request kiểm chứng PoC), bắt buộc kiểm tra tệp `.agents/state/RoE.md` trong workspace hiện tại.
2. **Thông tin tối thiểu trong `RoE.md`**:
   - **Program / Authorization Owner**: Tên chương trình (HackerOne, Bugcrowd, Intigriti, Immunefi, VDP hoặc hợp đồng pentest có văn bản).
   - **Engagement Mode**: `Bug Bounty` | `WAPT` | `Authorized Red Team` | `Internal Audit`.
   - **In-Scope Assets** & **Out-of-Scope Exclusions**: Danh sách domain/API/repo được phép và danh sách loại trừ rõ ràng.
   - **Rate Limit & Safe Harbor**: Giới hạn tần suất gửi request và quy tắc bảo vệ dữ liệu người dùng.
3. **Thiếu `RoE.md` → Dừng hành động chủ động**: Gọi `/roe` để khởi tạo hoặc chỉ cung cấp hướng dẫn lập kế hoạch thụ động/lý thuyết cho đến khi người dùng xác nhận rõ phạm vi.

## 2. BIÊN AN TOÀN & GIỚI HẠN KIỂM CHỨNG (SAFE PROOF STANDARD)
1. **Chứng minh tối thiểu (Minimal Proof)**: Chỉ sử dụng tối thiểu hai tài khoản kiểm thử do chính người kiểm thử sở hữu (Account A & Account B). Tuyệt đối không truy cập, sửa đổi hay thu thập dữ liệu thật của người dùng khác.
2. **Phạm vi loại trừ tuyệt đối**:
   - Cấm tấn công ngoài phạm vi, tài sản bên thứ ba không thuộc chương trình, hoặc hành vi gây gián đoạn dịch vụ (DoS/DDoS).
   - Cấm phát triển hoặc vận hành công cụ hậu khai thác (post-exploitation), duy trì xâm nhập (persistence), C2, đánh cắp thông tin xác thực hàng loạt hoặc vượt qua hệ thống giám sát nội bộ.
3. **Evidence-First Black-Box Workflow**:
   - Mọi kết luận kiểm thử phải dựa trên bằng chứng HTTP/log thực tế thu được trong phạm vi cho phép, phân biệt rõ `Observed` (quan sát được từ phản hồi thật) vs `Hypothesis` (giả thuyết cần kiểm chứng).
   - Luôn dọn dẹp dữ liệu kiểm thử tạm và đề xuất hướng khắc phục (Remediation) đi kèm mỗi phát hiện.
