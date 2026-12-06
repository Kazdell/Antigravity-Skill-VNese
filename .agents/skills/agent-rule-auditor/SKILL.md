---
name: agent-rule-auditor
description: "Kiểm toán rule/skill (AGENTS.md, .agents/rules, SKILL.md) bắt mơ hồ, mâu thuẫn, Position Decay & bloat; xuất CONFIG_AUDIT.md."
---

# /agent-rule-auditor — Kiểm Toán Rule & Skill

Read-Only cho tới khi User duyệt áp dụng bản vá.

## 1. Kiểm Toán 7 Trục
Đọc toàn bộ file hướng dẫn đang hiệu lực bằng `read_file` rồi kiểm tra:
1. **Ambiguity**: Bỏ từ cảm tính (*"cẩn thận"*, *"hợp lý"*) -> thay bằng RFC-2119 (`BẮT BUỘC`/`CẤM`/`NÊN`) + điều kiện + hành động + verify.
2. **Contradiction**: So quy tắc đá nhau giữa các file -> giữ Single Source of Truth.
3. **Position Decay**: Không chôn rule Tier 1 dưới dòng 200 -> bố cục **10% đầu (Tier 1) -> 80% giữa (Chi tiết) -> 10% cuối (Checklist/Phản biện)**.
4. **Density & Bloat**: Không nhồi `> 8` chỉ thị/100L; không để file rule `> 24,000 bytes` (`24 KB` bị cắt đuôi) hay tổng rules vượt `defaultRulesBudget` (`20,000` tokens -> quá ngưỡng sẽ tụt thành path pointer); `SKILL.md > 200` dòng tách `references/`; gộp mảnh siêu nhỏ, cắt lặp.
5. **Reinforcement Gap**: Neo Tier 1 ở đầu file + checklist cuối hoặc hook verify.
6. **Scope, Precedence & Encoding**: Thu hẹp `glob`; kiểm tra chồng lấn giữa `~/.gemini/config/skills` (ưu tiên cao hơn) và `~/.agents/skills` (chuẩn cross-tool App `v2.36+`); trên Windows đảm bảo rules/`hooks.json`/`plugin.json` là **UTF-8 không BOM** (`v2.33+`).
7. **Kill-Switch Absence**: Lệnh cấm tuyệt đối phải nêu ngoại lệ/approval gate khả thi.

## 2. Phân Tầng 3 Cấp & Trigger Audit
- **Tier 1 (5–8 rules, 100%, dòng 1–50)**: Security, mất dữ liệu, vùng đóng băng, làm hỏng build/repo.
- **Tier 2 (8–15 rules, >= 80%)**: Kiến trúc, chất lượng code, workflow.
- **Tier 3**: Style/format (ưu tiên đẩy về linter).
- **Trigger & Telemetry**: `SKILL.md` bắt buộc có YAML **`name`** kebab-case (thiếu `name` có nguy cơ đè nhau thành `SKILL`) + **`description` chuẩn 2 vùng** (85 ký tự đầu đặt `[subcommands]` nếu có + công dụng cốt lõi hiển thị trọn trên popup `/`; tổng `<= 125` ký tự giữ đủ từ khóa auto-trigger). Nếu có `transcript.jsonl`: kiểm tra dead skill, tràn `output.txt`, rớt cache (`> 60s` hoặc nạp ảnh ở `>= 150k`).

## 3. Xuất Báo Cáo & Smoke Test
- Mẫu Excuse Rebuttal, Self-Check & khuôn `CONFIG_AUDIT.md` xem [references/audit-templates.md](./references/audit-templates.md).
- **Smoke Test sau khi áp dụng**: Phiên mới yêu cầu *"Liệt kê nguyên văn Top 5 Tier 1 rules của dự án"* -> phải trích đúng phần đầu file.
