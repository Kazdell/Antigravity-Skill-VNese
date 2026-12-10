# Skill & Rule Lifecycle Playbook (`add` · `optimize` · `sync`)

## 1. Quy Tắc Nén Agent-First (Cắt Bỏ vs. Giữ Lại)

| Hạng mục | Cắt bỏ (Lãng phí token) | Giữ lại (Tăng độ chính xác Agent) |
| --- | --- | --- |
| Mở đầu / giải thích | Văn giới thiệu, triết lý chung, kiến thức nền LLM đã biết | Phạm vi, chế độ (`[sub1\|sub2]`), ràng buộc `CẤM`/`BẮT BUỘC` |
| Phân mảnh skill | Nhiều skill nhỏ trùng miền hoặc trùng trigger | 1 skill gom subcommand + bảng điều phối rõ ràng |
| Logic kiểm tra lặp | Bắt LLM tự tính điểm, tự đếm dòng, tự dựng HTML dài | Đẩy vào `scripts/*.py` / `*.js` (zero-dep, `--selftest`) |
| Bảng mẫu / rubric dài | Dán nguyên 300 dòng mẫu vào `SKILL.md` | Tách vào `references/*.md`, liên kết tương đối từ `SKILL.md` |
| Hướng dẫn công cụ | Mô tả cách dùng `read_file`/`git` cơ bản | Cờ đặc thù, thứ tự lệnh, edge case đã từng lỗi thực tế |

## 2. Chuẩn Kỹ Thuật & Ngân Sách (`agy-customizations`)

- **Cấu trúc thư mục**:
  ```text
  .agents/skills/<kebab-name>/
  ├── SKILL.md          # Bắt buộc: 30–120L (trần cứng <= 200L)
  ├── references/       # Tùy chọn: rubric, template, playbook dài
  └── scripts/          # Tùy chọn: validator, generator (chạy bằng python -B)
  ```
- **Frontmatter `SKILL.md`**:
  - `name`: bắt buộc `kebab-case`, khớp chính xác tên thư mục.
  - `description`: 2 vùng — `<= 85` ký tự đầu chứa `[subcommands]` + giá trị cốt lõi (hiển thị trọn trên popup `/`); tổng `<= 125` ký tự gồm hậu tố `T: <từ khóa VN/EN>`.
- **Ngân sách Rules**:
  - Mỗi file `.agents/rules/*.md` `<= 24,000 bytes` (quá giới hạn sẽ bị cắt đuôi).
  - Tổng `always_on` + global rules `<= 20,000` tokens (`defaultRulesBudget`). Rule chỉ dùng cho quy trình đặc thù đặt `trigger: model_decision` hoặc đưa vào skill.
- **Vệ sinh (Hygiene)**:
  - **UTF-8 No-BOM** trên toàn bộ `rules/`, `skills/`, `hooks/`, `hooks.json`.
  - Chạy script Python bằng **`python -B`**; **CẤM** để sót `__pycache__` hoặc `*.pyc`/`*.pyo` trong `.agents/` (tránh `SC-OPAQUE-BYTECODE`).
  - **CẤM tự thêm MCP server / plugin** trừ khi User yêu cầu rõ.

## 3. Quy Trình Đấu Nối 3 Điểm (0-Token Routing)

Mỗi khi thêm, gộp, đổi tên hoặc xóa skill:
1. **`SKILL_INDEX.md`**: Cập nhật đúng Tier + cập nhật bộ đếm `(N Skills · M Rules · K Hooks)` ở dòng 1.
2. **`agent-routing.md`**: Thêm/sửa dòng map ý định tự nhiên -> tên skill + chế độ mặc định (Read-Only hay Mutating).
3. **`hooks/intent-router.js`**:
   - Chỉ thêm route cho ý định tần suất cao (tránh phình regex).
   - Chuẩn hóa không dấu tiếng Việt (`stripVietnameseDiacritics`).
   - Kiểm tra thứ tự subsumption trong `matchRoutes()` (route rộng hơn/chuyên sâu hơn đặt trước và chặn route con trùng lặp).
   - Kiểm chứng cú pháp bằng `node --check .agents/hooks/intent-router.js`.

## 4. Cổng Kiểm Chứng Bắt Buộc (Verify-Once)

```powershell
python -B .agents/skills/agent-rule-auditor/scripts/skill_lint.py --selftest
python -B .agents/skills/agent-rule-auditor/scripts/skill_lint.py .agents
python -B .agents/skills/skill-supply-chain-scanner/scripts/skill_audit.py .agents/skills/<skill-name>
node --check .agents/hooks/intent-router.js
```
Tiêu chí đạt: `skill_lint.py` `0 FAIL`, `skill_audit.py` phán quyết `SAFE` (`0 CRITICAL/HIGH`), `node --check` exit `0`, script mới vượt qua `--selftest`.

## 5. Playbook Đồng Bộ Đa Nhánh & Local (`sync` — Chỉ Khi User Duyệt)

### A. Kiến trúc nhánh `Antigravity-Skill-VNese`
- **Single Source of Truth**: `main` (41 core skills · 12 rules · 5 hooks).
- **4 nhánh active nhận lõi từ `main`** (giữ nguyên toàn bộ Tier 4 skills, branch rules, và phần nối thêm trong `agents.md`, `agent-routing.md`, `SKILL_INDEX.md`):
  - `study`: +2 skills (`java-backend-tutor`, `java-interview-drill`).
  - `java`: +9 Spring Boot 4 / Java 21 / Vauthz / JPA / Kafka skills.
  - `game-base`: +17 Modding/RE skills, +5 RE rules, +section 4 trong `agents.md`.
  - `security`: +14 Bug Bounty/RE skills, +5 Security/RE rules, +section 4 trong `agents.md`.
- **Nhánh legacy (KHÔNG ĐỤNG)**: `Browser-Use`, `resume-previous-task-progress`.
- Trước khi commit từng nhánh: xóa `__pycache__`, chạy `skill_lint.py .agents`, xác nhận đúng số đếm `skills/rules/hooks`.

### B. Đồng bộ Global & Dự án Local (Zero-Duplication Architecture)
- **Global (`~/.gemini/config/`) — Single Machine-Wide Source**:
  - `AGENTS.md`: Hiến pháp lõi toàn cục (Simplicity, Frozen Zones, Swarm-Only, Goldfish-By-Default).
  - `rules/`: 11 rule lõi `model_decision`/`glob` từ `main` (`agent-routing`, `ai-agentic`, `backend`, `business-analysis`, `commit-convention`, `debug`, `frontend`, `infrastructure`, `planning-architect`, `security`, `testing-mandatory`) — 0 token always-on cho tới khi trigger.
  - `skills/`: 41 core skills từ `main` (xóa skill deprecated; giữ skill ngoài repo nếu có).
  - `hooks/` + `hooks.json`: 5 core hooks (`global-*`).
  - `.shared/`: DNA tham chiếu dùng chung.
- **Dự án Local (CHỈ giữ file đặc thù dự án — CẤM nhân bản file trùng Global)**:
  - Mọi workspace (`D:\Modding`, `D:\book-studio`, `D:\QLKHDT`, `Study`, `SecBrain`, `Template`) tự kế thừa toàn bộ core rules/skills/hooks từ `~/.gemini/config/`.
  - **CHỈ** giữ lại các file tùy biến/đặc thù dự án (`project-constitution.md`, `rust-core.md`, `web-frontend.md`, `backend-modulith.md`, `frontend-angular.md`, `qlkhdt-*`, `Modding` 18 RE skills + 8 custom rules, `SecBrain` custom rules/`workflows/`, `Study` 2 tutor skills).
  - **CẤM** chèn trùng `hooks.json`, core skills, hoặc core rules giống hệt Global vào workspace local.
