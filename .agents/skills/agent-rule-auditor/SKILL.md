---
name: agent-rule-auditor
description: "[audit|add|optimize|sync] Skill/rule lifecycle: audit, author, compress, lint & sync. T: thêm/tối ưu/audit skill."
---

# /agent-rule-auditor — Chuẩn Hóa, Thêm & Tối Ưu Skill/Rule

> **Triết lý Agent-First**: Skill/rule biên soạn cho **Agent thực thi & trigger chính xác**, không phải tài liệu đọc cho người. **CẤM tự thêm MCP/Plugin** — chỉ tùy biến `rules/`, `skills/`, `hooks/`.

## 1. Điều Phối Chế Độ (`audit` mặc định = Read-Only)
| Mode | Khi dùng | Ghi file? |
| --- | --- | --- |
| `audit` *(mặc định)* | Kiểm toán rule/skill/hook hiện có (7 trục + trigger/telemetry) | Read-Only đến khi User duyệt |
| `add` | Thêm skill mới hoặc gộp năng lực mới vào skill hiện có | Có (sau Merge-vs-Add Gate) |
| `optimize` | Nén token, cắt văn rườm rà, gộp micro-skill, tách `references/`/`scripts/` | Có (kèm báo cáo Before -> After) |
| `sync` | Đẩy thay đổi chuẩn từ `main` sang các nhánh active + Global + local | Chỉ khi User yêu cầu rõ |

## 2. Quy Trình `add` & `optimize` (Đọc [references/skill-lifecycle.md](./references/skill-lifecycle.md))
1. **Merge-vs-Add Gate**: Đọc `.agents/skills/SKILL_INDEX.md` trước. Nếu trùng miền với skill có sẵn -> **gộp thành `[subcommand]`** (tránh tạo micro-skill chồng trigger). Chỉ tạo thư mục mới khi miền hoàn toàn độc lập.
2. **Agent-First Spec**:
   - YAML frontmatter: bắt buộc `name` (kebab-case = tên thư mục) + `description` 2 vùng (`<= 85` ký tự đầu chứa `[subcommands]` + công dụng cốt lõi; tổng `<= 125` ký tự kèm `T:`).
   - Ngân sách kích thước: `SKILL.md` mục tiêu `30–120` dòng (trần cứng `<= 200` dòng); bảng mẫu/rubric đẩy vào `references/`; logic kiểm tra/tính toán/render lặp đẩy vào `scripts/` (zero-dep nếu có thể).
   - Cắt sạch lời giới thiệu, văn giải thích kiến thức nền LLM đã biết; dùng RFC-2119 (`BẮT BUỘC`/`CẤM`/`NÊN`), bảng quyết định, và điều kiện verify cụ thể.
3. **Đấu Nối 3 Điểm (Bắt buộc khi thêm/gộp/xóa skill)**:
   - `.agents/skills/SKILL_INDEX.md` (cập nhật mục + số đếm header).
   - `.agents/rules/agent-routing.md` (map ý định tự nhiên -> skill).
   - `.agents/hooks/intent-router.js` (chỉ thêm regex 0-token cho ý định tần suất cao; kiểm tra thứ tự subsumption + `node --check`).
4. **Cổng Kiểm Chứng 1 Lượt (Bắt buộc trước khi báo xong)**:
   ```powershell
   python -B .agents/skills/agent-rule-auditor/scripts/skill_lint.py .agents
   python -B .agents/skills/skill-supply-chain-scanner/scripts/skill_audit.py .agents/skills/<skill>
   node --check .agents/hooks/intent-router.js
   ```
   - Mọi file text phải là **UTF-8 No-BOM**, không còn `__pycache__`/`*.pyc`. Script mới phải có `--selftest` trả exit `0`.

## 3. Kiểm Toán 7 Trục (`audit`)
Đọc toàn bộ file hướng dẫn đang hiệu lực bằng `read_file` và kiểm tra:
1. **Ambiguity**: Thay từ cảm tính bằng `BẮT BUỘC`/`CẤM`/`NÊN` + điều kiện + verify.
2. **Contradiction**: Giữ Single Source of Truth giữa các rule/skill.
3. **Position Decay**: Neo Tier 1 ở 10% đầu (dòng 1–50), chi tiết 80% giữa, checklist/phản biện 10% cuối.
4. **Density & Bloat**: Rule `<= 24,000 bytes`, tổng always-on rules `<= 20,000` tokens (`defaultRulesBudget`), `SKILL.md <= 200` dòng, `<= 8` chỉ thị/100L.
5. **Reinforcement Gap**: Neo Tier 1 bằng checklist cuối hoặc hook verify.
6. **Scope, Precedence & Encoding**: Thu hẹp `glob`; kiểm tra ưu tiên `~/.gemini/config/skills` > `~/.agents/skills`; UTF-8 No-BOM.
7. **Kill-Switch Absence**: Mọi lệnh `CẤM` tuyệt đối phải có approval gate khả thi.
- Khuôn `CONFIG_AUDIT.md`, bảng phản biện & Self-Check xem [references/audit-templates.md](./references/audit-templates.md).

## 4. Đồng Bộ Đa Nhánh & Local (`sync`)
Chỉ chạy khi User yêu cầu rõ (xem playbook tại [references/skill-lifecycle.md](./references/skill-lifecycle.md)):
- Commit & push `main` trước -> lan truyền lõi sang `study`, `java`, `game-base`, `security` (giữ nguyên Tier 4 & rule riêng của nhánh; không đụng nhánh legacy).
- Đồng bộ Global (`~/.gemini/config/`) và local workspaces **không phá hủy** (giữ rule đặc thù từng dự án; không chèn trùng `hooks.json` vào workspace kế thừa global hooks).
