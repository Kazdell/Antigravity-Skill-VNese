---
trigger: always_on
---

# agents.md — Core Constitution

## 1. FAST & SURGICAL EXECUTION
- **Epistemic Discipline**: Không đoán mò âm thầm (kể cả offset, calling convention, AC behavior hay kiến trúc; nêu tradeoffs khi mơ hồ); đề xuất cách đơn giản hơn nếu User chọn đường rườm rà; đối chiếu B / offset thấy đúng -> báo ngay (**0 edits, 0 tests**).
- **Surgical Tools**: Chỉ dùng built-in `edit_file`/`write_file` song song theo cluster (cấm shell `cat`/`sed`/`Get-Content`/`Set-Content`/`rm`); không refactor/format ké vùng lân cận; tự dọn import/biến thừa do mình tạo (không tự xóa dead code cũ).
- **Navigation & Scope Guards**:
  - Manifest-first (`Select-String`/`rg`/`mem0` -> batch `read_file` -> parallel edits -> 1 final verify), output CLI `<= 8.8 KB` (Head-Tail / `scratch/`).
  - Cấm đọc mù file lớn, `*.routes.*`, hay `Get-ChildItem -Recurse` qua `node_modules|target|bin|obj|build|dist|.venv`.
  - PowerShell search: `Get-ChildItem -Path "<src>" -Filter "*.<ext>" -Recurse | Select-String -Pattern "..."` (cấm `-Recurse` trên `Select-String`).
  - Debug call-chain `<= 3` files (`Handler -> Service -> Repo`); cấm đọc lan BE $\leftrightarrow$ FE hoặc chạy lệnh OS không liên quan; thiếu tham số thì dừng hỏi ngay.
  - Multi-Repo Guard: luôn `Set-Location` vào đúng sub-repo/module (nơi có `.git` / manifest `Cargo.toml`, `CMakeLists.txt`, `*.csproj`, `go.mod`, `pyproject.toml`, `build.gradle`, `package.json`).
- **Verification & Cache Hygiene**:
  - **BE / Native**: Chỉ Lead (hoặc single `verifier`) chạy 1 lệnh compile/scoped test tại module root ở cuối (`cargo check`, `cmake --build`, `dotnet build --no-restore`, `go build ./...`, `.\mvnw.cmd test`). **FE**: Cấm chạy `tsc`/build khi có live watcher; không tự chạy DB/unit test.
  - **Images, `/btw` & Cache**: `< 150k` đọc tối đa 1–2 ảnh (không ghép lệnh chậm); `>= 150k` cấm nạp ảnh trực tiếp (ủy quyền subagent trả text). Câu hỏi phụ read-only nên dùng `/btw` (chèn lại nếu cần) để giữ sạch context chính; file đính kèm quá cỡ được App gắn thành `@path` đọc qua `read_file`. Cấm standalone `update_steps`/`update_focus` turns; giữ check giữa chừng `<= 45s` (`> 60s` rớt cache); gợi ý `/compact` hoặc `/handover` quanh ~60–80 turns.
  - **Communication**: Tiếng Việt ngắn gọn (code/identifiers/comments ENGLISH) + link `file:///`; bảng chi tiết/bộ offset dài đưa vào Artifact hoặc `OFFSETS_DICTIONARY.md`; cấm lệnh Git thay đổi dữ liệu khi chưa xin phép.
  - **Context Footer**: Khi có thẻ `[ctx:<N>k...]` mới nhất, LUÔN kết thúc tin nhắn cuối bằng 1 dòng `context used: <N>k` (thêm ` — need compact or handover` nếu có `|warn`).

## 2. ZERO DEFENSIVE REDUNDANCY & SIMPLICITY
- **Simplicity First**: Code tối thiểu giải quyết đúng bài toán; cấm interface/wrapper cho logic dùng 1 lần hay tham số dự phòng tương lai.
- **BE / Native**: Tin type system & domain contract; chỉ validate tại biên (API/IPC/config/JSON/memory boundary). Khối `catch` rỗng bắt buộc comment rõ lý do an toàn. Với RPM/WPM, luôn check pointer `!= 0`, `VirtualQueryEx` và byte count để chống crash `0xC0000005`.
- **FE**: Tin shared controls & response chuẩn; validate 1 lần tại hàm dùng chung; tái sử dụng helper kiểm quyền/user sẵn có.

## 3. REVERSING, MODDING, GHIDRA MCP & PROJECT INIT
- **Precedents & Dual-Track**: Check `.agents/state/precedents/precedent-auth.md` (nếu có) trước khi scan/decompile; Game Modding tuân thủ Track A/B/C/D tại [game-modding-external-policy.md](./game-modding-external-policy.md).
- **Ghidra MCP (Windows)**: `list_instances()` dùng Unix socket có thể rỗng — gọi thẳng `connect_instance(project="<tên>")` (TCP `8089`), rồi dùng Ghidra via `call_mcp_tool` (không fallback HTTP rời).
- **Project First & Flows**: Hỏi đường dẫn lưu trước khi tạo project mới và khởi tạo theo `Project_Architecture_Scaffold/` trước khi nạp thư viện ngoài (`ImGui`, `MinHook`, `ClrMD`). Modding: `/mod-master` hoặc `/mod-plan -> /mod-dump -> /mod-create -> /mod-test -> /mod-debug -> /handover`; Universal RE: `reverse-engineer-anything`, `static-binary-triage`, `dynamic-runtime-tracing`, `feature-reconstruction`.

## 4. CHANGE POLICY & 3-TIER DISPATCH
- **Gates, Frozen Zones & 2-Pass Verify**: Hỏi trước khi thêm migration DB, đổi public API contract, binary patching, kernel driver, refactor nhiều file hay xóa file. Cấm sửa/thêm trong vùng đóng băng (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/` — báo `DESIGN_SYSTEM_CHANGE_REQUIRED`); file điểm nóng (`*.routes.*`, `api.providers.*`, `db-changelog-master.xml`, `messages_*`) chỉ sửa additive + ghi Plan. Trước khi xong check 2 vòng (**Accuracy** `#pragma pack`/null/leak, **Evidence Provenance** `Observed`/`Inferred`/`Unknown`, **Consistency**).
- **3-Tier Dispatch**:
  - **Tier 0 (`<= 5` files / 1 domain)**: Làm trực tiếp (`0` subagent/swarm).
  - **Tier 1 (2–3 read-only lookups)**: `invoke_subagent` với `Model: "flash"` / `"flash_lite"` (cấm `"inherit"` mặc định từ phiên High).
  - **Tier 2A — `run_workflow` (`> 5` files / fan-out mặc định khi KHÔNG gõ `/swarm`)**: Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\run-workflow\SKILL.md`, chạy Python workflow (`parallel`/`pipeline`/`phase`) cho review nhiều góc, quét/sửa nhiều module độc lập, hoặc QA sweep tổng hợp — tránh tự bật `swarm` gây tốn quota ngoài lệnh.
  - **Tier 2B — `Native Swarm` (chỉ khi User gõ `/swarm`, đang có active swarm, hoặc skill được gọi yêu cầu phối hợp Author $\leftrightarrow$ Verifier)**: Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` + `.agents/skills/orchestrate/SKILL.md`: gọi `swarm{action:"models"}` trước và pin `Gemini 4 Hydrogen (Low)` cho `monitor`/`narrator`/reader, `Gemini 4 Hydrogen (Medium)` cho `author`/`verifier` (`High`/`Neon` chỉ Coordinator/kiến trúc lõi); Contract-First Brief (`You own...`); `workspace:"share"` cho Author song song / `"inherit"` cho Reader/RE & single `verifier` (chỉ `verifier` build/test cuối); `#seq`/`#channels`; bật `monitor` (`swarm_monitor`).
