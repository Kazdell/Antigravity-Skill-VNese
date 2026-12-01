---
name: bb-master
description: >-
  Điều phối toàn bộ quy trình kiểm thử bảo mật Bug Bounty 6 pha phi tuyến
  (Scope -> Recon -> Hunt -> Chain -> Validate -> Report) dựa trên tư duy
  Evidence-First Black-Box, quy tắc xoay vòng 20 phút và kỷ luật kiểm chứng thực tế.
---

# /bb-master — Bug Bounty Master Orchestrator (6-Phase Non-Linear Workflow)

Điều phối phiên kiểm thử bảo mật có ủy quyền theo nguyên tắc **Impact-First** và **Evidence-First**: chỉ tập trung vào lỗ hổng chứng minh được tác động thực tế, loại bỏ sớm các giả thuyết lý thuyết.

## 1. Cổng khởi động phiên (Phase 0 — Bắt buộc)

1. **Kiểm tra RoE**: Xác minh `.agents/state/RoE.md` đã tồn tại và ghi rõ In-Scope / Out-of-Scope / Rate Limit. Nếu chưa có → gọi `/roe`.
2. **PART 0 Mode Confirmation**: Khóa chế độ phiên (`Bug Bounty` / `WAPT` / `Internal Audit`). Nếu không rõ, mặc định dùng tiêu chuẩn khắt khe nhất là `Bug Bounty`.
3. **Define — Select — Execute**:
   - **Define**: Chọn 1 tài sản mục tiêu và 1 "Crown Jewel" (rò rỉ PII, vượt phân quyền, thao túng thanh toán/nghiệp vụ, chiếm quyền tài khoản).
   - **Select**: Chọn tối đa 1–2 nhóm lỗ hổng phù hợp bề mặt tính năng thay vì quét dàn trải.
   - **Setup**: Chuẩn bị sẵn 2 tài khoản kiểm thử hợp lệ của chính mình (Account A và Account B) để đối chiếu kiểm soát truy cập.

## 2. Bản đồ điều phối 6 pha phi tuyến

```text
[1. SCOPE & RECON] --> [2. MAP & RANK] --> [3. HUNT]
         ^                    |                |
         |                    v                v
         +------------ [4. CHAIN (A->B->C)] -> [5. VALIDATE & HYGIENE] -> [6. REPORT]
```

| Pha | Skill phụ trách | Đầu ra bắt buộc |
| :--- | :--- | :--- |
| **Pha 1–2: Scope, Recon & Surface Ranking** | `bb-recon` | Bản đồ tài sản in-scope, công nghệ, danh sách endpoint ưu tiên cao |
| **Pha 3: Active Feature & API Hunting** | `bb-web-api-hunt` | Dẫn chứng kiểm thử kèm HTTP request/response thực tế |
| **Pha 4: Impact Escalation & Cluster Chaining** | `bb-chain-builder` | Chuỗi A→B→C đã xác minh từng mắt xích (nếu lỗi đơn lẻ còn yếu) |
| **Pha 5: Triage Gate & Evidence Hygiene** | `bb-triage-validator` | Phán quyết `PASS / KILL / DOWNGRADE / CHAIN REQUIRED` + bằng chứng đã redact PII/token |
| **Pha 6: Platform Disclosure Report** | `bb-report-writer` | Báo cáo chuẩn HackerOne / Bugcrowd VRT / Intigriti / Immunefi + CVSS 3.1 + Remediation |

## 3. Kỷ luật thời gian & ghi chú phiên

- **Quy tắc 5 phút (Host Triage)**: Một host chỉ trả `401/403/404` đồng nhất sau 5 phút khảo sát → bỏ qua, chuyển host tiếp theo.
- **Đồng hồ xoay vòng 20 phút**: Sau 20 phút trên 1 endpoint/lớp lỗi không có tín hiệu bất thường → xoay sang endpoint hoặc lớp lỗi kế tiếp. Tối đa 45 phút cho 1 tham số để tránh sa lầy.
- **Ưu tiên phát hiện Critical ngay lập tức**: Nếu phát hiện dấu hiệu nghiêm trọng ngay đầu pha Recon, tạm dừng mở rộng bề mặt để xác minh đầy đủ, kiểm tra qua `bb-triage-validator` và lập báo cáo trước khi quay lại.
- **Tư duy điều tra Black-Box Evidence-First**:
  - Săn theo **tính năng & luồng nghiệp vụ** (đối chiếu API web vs mobile, API v1 vs v2, kiểm soát giữa các bước quy trình) thay vì chỉ nhìn từng endpoint rời rạc.
  - Ghi chép phiên làm việc có cấu trúc vào `notes.md` gồm 4 mục: `Interesting Leads`, `Anomalies`, `Confirmed Negatives / Dead Ends` (tránh lặp lại), `Verified Findings`.
- **Giao thức mở rộng kiểm tra khi cần sâu hơn**: Khi cần rà soát bổ sung trên bề mặt đã quét, nạp thêm 2–3 nhóm kiểm tra khác trong `bb-web-api-hunt/references/` và ghi nhận rõ các hạng mục đã kiểm tra âm tính để chứng minh độ phủ.
