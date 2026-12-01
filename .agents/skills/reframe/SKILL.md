---
name: reframe
description: >-
  Quét điểm mù kỹ thuật (Tech stack, Version, Kiến trúc, Ràng buộc, Scope/OOS,
  YAGNI và RoE bảo mật được ủy quyền) rồi tái cấu trúc yêu cầu thô thành
  Sandwich Technical Prompt chặt chẽ trước khi thực thi.
---

# /reframe — Technical & Security Audit Blind-Spot Scan

Biến một ý tưởng ngắn hoặc yêu cầu kiểm thử/phát triển còn mơ hồ thành đặc tả kỹ thuật rõ ràng, không đoán mò, đúng tinh thần Karpathy, YAGNI và kỷ luật ủy quyền bảo mật.

---

## Quy Trình 4 Bước Gọn Sắc

1. **Quét Điểm Mù & Thiên Lệch Kỹ Thuật (Blind-Spot Scan)**:
   - **Track Software Dev**: Phiên bản ngôn ngữ/framework, kiến trúc phân hệ, hợp đồng API/DB, vùng Design System đóng băng, ràng buộc hiệu năng, và danh sách `Out-of-Scope (OOS)`.
   - **Track Security / Authorized Bug Bounty / RE**:
     - Xác minh `.agents/state/RoE.md` (In-Scope, Out-of-Scope, Safe Harbor, Rate Limit, tài khoản test sở hữu riêng Account A/B).
     - Chuyển mọi câu hỏi mơ hồ (VD: *"xem web/API này có lỗ hổng gì không"*) thành **phạm vi kiểm định cụ thể theo lớp lỗi** (AuthZ/IDOR, Auth/JWT/OAuth, Business Logic, Injection, Client-Side, SSRF, LLM/MCP, hoặc Static/Dynamic RE) kèm tiêu chí bằng chứng (`Observed` vs `Inferred`) và điều kiện dừng tối thiểu tác động (minimal-impact PoC).
   - Loại bỏ ngay các chi tiết over-engineering không được yêu cầu (YAGNI).
2. **Đối Chiếu Nhanh Ngữ Cảnh Có Sẵn (`<= 2` bước đọc)**:
   - Kiểm tra nhanh manifest dự án (`pom.xml`, `package.json`, `Cargo.toml`...), `.agents/rules/`, `.agents/state/RoE.md` hoặc `.agents/state/SERVICE_INDEX.md` để không hỏi lại điều đã có.
3. **Hỏi Làm Rõ Ngắn Gọn (2–4 Câu Trực Diện)** nếu thông tin quyết định (đặc biệt là In-Scope / tài khoản test / môi trường) chưa có.
4. **Xuất Sandwich Technical Prompt & Đề Xuất Chế Độ Chạy**:
   - **Top (Guardrails, RoE & Strictness)**: Mức độ chặt chẽ (`Ultra-Strict` cho security/DB migration/public API contract; `Baseline` cho dev chuẩn) + ranh giới In-Scope/Out-of-Scope & file đóng băng.
   - **Middle (Execution Chain)**: Chuỗi bước tuần tự/song song (`RoE -> Recon/Triage -> Hunt/Audit -> Validate -> Report` hoặc `Contract -> Core -> Verify`), kèm gợi ý tầng điều phối (`Direct Scalpel` hay `Native Swarm`).
   - **Bottom (Safety & Verification Gate)**: Điều kiện nghiệm thu (Evidence Provenance, Redaction, 7-Question Gate hoặc compile/lint/test) trước khi kết thúc.
