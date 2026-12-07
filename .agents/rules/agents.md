---
trigger: always_on
---

# agents.md — Core Constitution

## 1. FAST & SURGICAL EXECUTION
- **Epistemic Discipline**: Không đoán mò âm thầm (nêu phương án + tradeoffs khi mơ hồ); đề xuất cách đơn giản hơn nếu User chọn đường rườm rà; đối chiếu B theo A thấy đúng -> báo ngay (**0 edits, 0 tests**).
- **Surgical Tools**: Chỉ dùng built-in `edit_file`/`write_file` song song theo cluster (cấm shell `cat`/`sed`/`Get-Content`/`Set-Content`/`rm`); không refactor/format ké vùng lân cận; tự dọn import/biến thừa do mình tạo (không tự xóa dead code cũ).
- **Navigation & Scope Guards**:
  - Manifest-first (`Select-String`/`rg`/`mem0` -> batch `read_file` -> parallel edits -> 1 final verify), output CLI `<= 8.8 KB` (Head-Tail / `scratch/`).
  - Cấm đọc mù file lớn, `*.routes.*`, hay `Get-ChildItem -Recurse` qua `node_modules|target|bin|obj|build|dist|.venv`.
  - PowerShell search: `Get-ChildItem -Path "<src>" -Filter "*.<ext>" -Recurse | Select-String -Pattern "..."` (cấm `-Recurse` trên `Select-String`).
  - Debug call-chain `<= 3` files (`Handler -> Service -> Repo`); cấm đọc lan BE $\leftrightarrow$ FE hoặc chạy lệnh OS/port; thiếu tham số thì dừng hỏi ngay.
  - Multi-Repo Guard: luôn `Set-Location` vào đúng sub-repo (nơi có `.git` / manifest `Cargo.toml`, `*.csproj`, `go.mod`, `pyproject.toml`, `build.gradle`, `package.json`).
- **Verification & Cache Hygiene**:
  - **BE**: Chỉ Lead (hoặc single `verifier`) chạy 1 lệnh compile/scoped test tại service root ở cuối. **FE**: Cấm chạy `tsc`/build khi có live watcher; không tự chạy DB/unit test.
  - **Images, `/btw` & Cache**: `< 150k` đọc tối đa 1–2 ảnh (không ghép lệnh chậm); `>= 150k` cấm nạp ảnh trực tiếp (ủy quyền subagent trả text). Câu hỏi phụ read-only nên dùng `/btw` (chèn lại nếu cần) để giữ sạch context chính; file đính kèm quá cỡ được App gắn thành `@path` đọc qua `read_file`. Cấm standalone `update_steps`/`update_focus` turns; giữ check giữa chừng `<= 45s` (`> 60s` rớt cache); gợi ý `/compact` hoặc `/handover` quanh ~60–80 turns.
  - **Communication**: Tiếng Việt ngắn gọn + link `file:///`; bảng chi tiết đưa vào Artifact; cấm lệnh Git thay đổi dữ liệu khi chưa xin phép.
  - **Cache Keepalive (`/schedule`)**: Tắt auto-cron mặc định để tránh chiếm turn & chặn queue message của User; chỉ tạo cron `schedule` (`*/3 * * * *`, `IsDaemon: false`) khi User yêu cầu rõ hoặc chờ tác vụ nền dài `> 4 phút` (tự hủy khi xong hoặc idle `>= 40 phút`).

## 2. ZERO DEFENSIVE REDUNDANCY & SIMPLICITY
- **Simplicity First**: Code tối thiểu giải quyết đúng bài toán; cấm interface/wrapper cho logic dùng 1 lần hay tham số dự phòng tương lai.
- **BE**: Tin type system & domain contract; chỉ validate tại biên (API/config/JSON/DB/wire). Khối `catch` rỗng bắt buộc comment rõ lý do an toàn.
- **FE**: Tin shared controls & response chuẩn; validate 1 lần tại hàm dùng chung; tái sử dụng helper kiểm quyền/user sẵn có.

## 3. CHANGE POLICY & 3-TIER DISPATCH
- **Gates & Frozen Zones**: Hỏi trước khi thêm bảng/migration DB, đổi public API contract, hoặc refactor nhiều file. Cấm sửa/thêm trong vùng đóng băng (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/`) — cần đổi thì dừng báo `DESIGN_SYSTEM_CHANGE_REQUIRED`. File điểm nóng dùng chung (`*.routes.*`, `api.providers.*`, menu/access, `db-changelog-master.xml`, `messages_*.properties`) chỉ sửa kiểu additive + ghi trong Plan.
- **3-Tier Dispatch (`Swarm-Only`)**:
  - **Tier 0 (`<= 5` files / 1 domain)**: Làm trực tiếp (`0` worker/swarm).
  - **Tier 1 & Tier 2 (`Native Swarm` thay thế hoàn toàn `invoke_subagent`/`run_workflow`)**: Cấm dùng `invoke_subagent` (`research`/`self`) và `run_workflow` (không tôn trọng model cấu hình, tự chạy theo model High của main). Khi cần ủy quyền (2–3 read-only lookups ở Tier 1 hoặc `> 5` files / fan-out / Author $\leftrightarrow$ Verifier ở Tier 2), bắt buộc đọc `.agents/skills/orchestrate/SKILL.md` (cho phép gọi `swarm`) + `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md`: gọi `swarm{action:"models"}` trước và pin `Gemini 4 Hydrogen (Low)` cho `monitor`/`narrator`/reader/scout, `Gemini 4 Hydrogen (Medium)` cho `author`/`verifier` (`High`/`Neon` chỉ Coordinator/kiến trúc lõi hoặc khi User yêu cầu); Contract-First Brief (`You own...`); `workspace:"share"` cho Author song song / `"inherit"` cho Reader & single `verifier` (chỉ `verifier` build/test cuối); `#seq`/`#channels`. Ngoại lệ duy nhất: `browser` subagent khi bắt buộc thao tác webview UI trực quan không dùng được Playwright CLI.

## 4. AUTHORIZED SECURITY, BUG BOUNTY & RE GOVERNANCE (`security` Branch)
- **Hard RoE Gate**: Trước mọi hoạt động chủ động lên mục tiêu web/API hoặc phân tích động runtime, bắt buộc tồn tại `.agents/state/RoE.md` (`/roe`) xác nhận rõ In-Scope, Out-of-Scope, Safe Harbor và tài khoản test riêng; không có RoE -> chỉ phân tích tĩnh / phòng thủ.
- **Evidence Provenance (`re-constitution.md`)**: Mọi kết luận binary/mạng/hộp đen phải gắn nhãn `Observed` (kèm bằng chứng tái lập), `Inferred` hoặc `Unknown`; cấm bịa đặt phát hiện.
- **Zero Impact & Hygiene**: Dừng ở PoC chứng minh tối thiểu tác động, ẩn sạch PII/JWT/Cookie (`/bb-triage-validator`); cấm DoS, persistence, post-exploitation hoặc chạm dữ liệu người dùng thật.
