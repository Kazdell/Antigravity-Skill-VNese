---
name: bb-report-writer
description: >-
  Soạn thảo báo cáo lỗ hổng bảo mật đạt chuẩn cho HackerOne, Bugcrowd (VRT),
  Intigriti và Immunefi với văn phong trung thực, Impact-First, chấm điểm CVSS 3.1
  nhất quán, bước tái hiện rõ ràng và khuyến nghị khắc phục cụ thể.
---

# /bb-report-writer — Multi-Platform Disclosure Report Writer

Thực hiện Pha 6 (Report): chuyển phát hiện đã đạt `PASS` từ `bb-triage-validator` thành báo cáo ngắn gọn (ưu tiên < 600 từ phần mô tả chính), rõ tác động, giúp đội ngũ triage xác minh nhanh trong 1 lần đọc.

## 1. Quy tắc viết chuẩn mực

- **Impact-First**: Câu đầu tiên nêu thẳng lỗi ở đâu và tác động thực tế đã xác minh được là gì.
- **Trung thực & Chính xác**: Cấm tuyệt đối các cụm từ suy đoán (*"could potentially"*, *"may allow"*, *"có thể về mặt lý thuyết"*). Chỉ trình bày kết quả đã quan sát trực tiếp trên tài khoản kiểm thử.
- **Công thức Tiêu đề chuẩn**:
  `[Lớp lỗ hổng] tại [Endpoint/Tính năng cụ thể] cho phép [vai trò] [tác động thực tế] đối với [phạm vi]`
- **Đảm bảo Evidence Hygiene**: Mọi token, cookie, secret trong HTTP request/response mẫu phải được thay bằng placeholder rõ ràng (`<ACCOUNT_A_TOKEN>`, `<REDACTED>`).

## 2. Mẫu báo cáo theo nền tảng

### A. HackerOne (Standard Markdown)
- **Summary**: 1 đoạn súc tích (endpoint, method, tham số, điều kiện tài khoản, dữ liệu/hành động bị ảnh hưởng).
- **Vulnerability Details**: Loại lỗ hổng (CWE), điểm CVSS 3.1 + Vector string, Asset/Endpoint ảnh hưởng.
- **Steps to Reproduce**: Liệt kê tài khoản kiểm thử A/B, câu lệnh `curl` hoặc raw HTTP request sẵn sàng copy-paste, và phản hồi thực tế (đã redact).
- **Impact**: Tác động kinh doanh/dữ liệu cụ thể, quy mô ảnh hưởng, chi phí/điều kiện thực hiện.
- **Recommended Fix**: 2–5 dòng sửa cụ thể ở tầng server (kèm đoạn pseudo-code hoặc kiểm tra quyền chuẩn).
- **Supporting Materials**: Danh sách ảnh chụp/video PoC đã qua bước Hygiene.

### B. Bugcrowd (VRT-Aware)
- Bổ sung đầu báo cáo: **VRT Category** (ví dụ `Broken Access Control > IDOR > P2`).
- Bổ sung mục **Expected vs Actual Behavior** (so sánh hành vi đúng kỳ vọng như `403 Forbidden` vs hành vi quan sát được).
- Mục **Severity Justification**: Giải thích mức ưu tiên `P1–P4` bám sát bảng VRT và bối cảnh nghiệp vụ; chuẩn bị luận cứ khách quan nếu cần giải trình phân loại (rebuttal dựa trên tác động đo được, giữ thái độ hợp tác).

### C. Intigriti
- Tiêu đề dạng `[Bug Class]: [Tác động một dòng] tại [Endpoint]`.
- Cấu trúc: `Description` → `Steps to Reproduce` (ghi rõ ngày kiểm thử & môi trường) → `Impact` (kèm CVSS 3.1/4.0) → `Remediation` → `Attachments` (ưu tiên kèm video ngắn minh họa luồng tái hiện cho lỗi nhiều bước).

### D. Immunefi (Smart Contract / Web3)
- Cấu trúc: `Summary` (nguyên nhân gốc, hàm bị ảnh hưởng, tác động kinh tế định lượng) → `Vulnerability Details` (Contract, Function, Root Cause kèm trích đoạn code) → `Proof of Concept` (kiểm thử cục bộ trên fork test như Foundry `forge test` — không chạy trên mainnet) → `Impact` → `Recommended Fix` (diff trước/sau).

## 3. Bảng tham chiếu nhanh CVSS 3.1

| Nhóm phát hiện điển hình (đã chứng minh) | Vector tham khảo | Điểm / Mức tham khảo |
| :--- | :--- | :--- |
| Đọc dữ liệu PII của tài khoản khác (cần đăng nhập thường) | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` | `6.5` (Medium) |
| Sửa/xóa dữ liệu tài khoản khác (cần đăng nhập thường) | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:N` | `7.5` (High) |
| Vượt phân quyền truy cập chức năng quản trị không cần đăng nhập | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | `9.8` (Critical) |
| Lỗi logic đồng thời (Race Condition) gây sai lệch giao dịch | `AV:N/AC:H/PR:L/UI:N/S:U/C:H/I:H/A:N` | `7.5` (High) |
| Bỏ qua kiểm tra phân quyền trên mutation GraphQL nhạy cảm | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:H/A:N` | `8.1` (High) |

*(Luôn đối chiếu lại với bảng định nghĩa mức độ ưu tiên riêng của chương trình mục tiêu trước khi chốt mức Severity.)*
