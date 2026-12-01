---
name: reframe
description: >-
  Quét điểm mù kỹ thuật (Tech stack, Version, Kiến trúc, Ràng buộc, Scope/OOS và
  YAGNI) rồi tái cấu trúc yêu cầu thô thành Sandwich Technical Prompt chặt chẽ
  trước khi thực thi.
---

# /reframe — Technical Blind-Spot Scan & Sandwich Prompting

Biến một ý tưởng ngắn hoặc yêu cầu còn mơ hồ thành đặc tả kỹ thuật rõ ràng, không đoán mò, đúng tinh thần Karpathy & YAGNI.

---

## Quy Trình 4 Bước Gọn Sắc

1. **Quét Điểm Mù & Thiên Lệch Kỹ Thuật (Blind-Spot Scan)**:
   - Kiểm tra các thông số cốt lõi chưa rõ: Phiên bản ngôn ngữ/framework, kiến trúc phân hệ, hợp đồng API/DB, vùng Design System đóng băng, ràng buộc bảo mật/hiệu năng, và danh sách `Out-of-Scope (OOS)`.
   - Nếu có cả tài liệu Spec và Prototype UI, kiểm tra sớm khả năng xung đột bố cục vs dữ liệu/validation.
   - Loại bỏ ngay các chi tiết over-engineering không được yêu cầu (YAGNI).
2. **Đối Chiếu Nhanh Ngữ Cảnh Có Sẵn (`<= 2` bước đọc)**:
   - Kiểm tra nhanh manifest dự án (`pom.xml`, `package.json`, `Cargo.toml`...) và `.agents/rules/` hoặc `.agents/state/SERVICE_INDEX.md` để không hỏi lại điều đã có trong repo.
3. **Hỏi Làm Rõ Ngắn Gọn (2–4 Câu Trực Diện)** nếu thông tin quyết định chưa tồn tại trong codebase.
4. **Xuất Sandwich Technical Prompt & Đề Xuất Chế Độ Chạy**:
   - **Top (Guardrails & Strictness)**: Mức độ chặt chẽ (`Ultra-Strict` cho DB migration/security/public API contract; `Baseline` cho tính năng chuẩn; `Creative` cho mẫu giao diện) + các file đóng băng cấm chạm vào.
   - **Middle (Execution Chain)**: Chuỗi bước tuần tự/song song từ Data/Contract -> Core Logic -> Integration/Verify, kèm gợi ý tầng điều phối (`Direct Scalpel` hay `Native Swarm`).
   - **Bottom (Safety & Verification Gate)**: Điều kiện nghiệm thu biên dịch/lint/test ngắn gọn trước khi hoàn tất.
