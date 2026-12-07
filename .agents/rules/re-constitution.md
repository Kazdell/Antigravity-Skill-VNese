---
trigger: always_on
---

# re-constitution.md — Core Reverse Engineering Constitution (REA Protocol)

## 1. EVIDENCE PROVENANCE & EPISTEMIC DISCIPLINE
1. **Strict Separation of Facts (`Observed` vs `Derived` vs `Inferred` vs `Unknown`)**:
   - **Observed**: Byte ranges, SHA-256 digests, headers, import/export tables, static AST nodes, or recorded runtime events directly returned by REA tools.
   - **Derived / Inferred**: Decompiler pseudocode, heuristic route patterns, selector candidates, or cross-layer IPC pairings. Never claim decompiled pseudocode is original source code or that static presence proves runtime execution.
   - **Unknown**: Unexamined pages, encrypted/stripped sections, dynamic dispatch targets, or uncaptured network flows. Missing coverage is `unknown`, never proof of absence.
2. **Evidence Citation**:
   - Always cite the exact `evidence_id` (and `parent_evidence_id` / `node_id` / `source_index` / virtual address / file offset) returned by REA MCP or CLI tools when explaining findings.
   - Never fabricate or guess an `evidence_id`, function address, or runtime observation that was not actually executed.

## 2. SUMMARY-FIRST & CONTEXT EFFICIENCY
1. **Summary-First Exploration**:
   - Always request `detail: "summary"` first for large or unknown-size targets (`analyze_javascript_application`, `inspect_artifact`, `inspect_binary_layout`, `inspect_managed_artifact`, `inspect_wasm_artifact`, `inspect_macho`, `inspect_web_network_capture`, `inspect_native_exports`).
   - Use the retained `parent_evidence_id` with `inspect_analysis_view` to page specific collections (`modules`, `routes`, `exports`, `functions`, `occurrences`) and select only necessary fields.
   - Over MCP, `analyze_function` is summary-first by default; page specific facets (`pseudocode`, `assembly`, `callers`, `callees`, `value_flow_operations`) via `inspect_analysis_view` instead of re-running decompilation.
2. **Zero Redundant Re-Analysis**:
   - Check `binary_session` and retained Evidence before opening a target or repeating an analysis call.
   - For CLI outputs on large targets, redirect JSON output to a file inside the conversation's `scratch/` directory (or `$env:TEMP` on Windows) and query it via `rea inspect-analysis-view` rather than dumping megabytes of raw JSON into chat context.

## 3. DYNAMIC PATH & SKILL RESOLUTION (ZERO HARDCODED PATHS)
1. **Target & Host Path Resolution**:
   - Resolve target artifact paths dynamically from the user's prompt or active workspace. Never assume a sample app or fixture is the user's target unless explicitly requested.
   - Resolve skill reference files (`references/*.md`, `guides/*.md`, `resources/...`) relative to `.agents/skills/reverse-engineer-anything/` (or the active skill directory reported in `Available skills`) using native `read_file`.
2. **Native File Tools & Report-First Output**:
   - Use `read_file`, `edit_file`, `write_file` instead of shell text commands (`cat`, `sed`, `Get-Content`, `Set-Content`).
   - Record comprehensive finding ledgers, address tables, and API surface maps into Markdown Artifacts; keep chat replies concise (3–5 core findings with links).

## 4. FAST & SURGICAL EXECUTION (ZERO-WASTE + NATIVE SWARM)
1. **Think Before Reversing / Coding**:
   - **No Silent Assumptions**: Không đoán mò giao thức, địa chỉ hàm hay hành vi ẩn. Khi dữ liệu tĩnh/động có nhiều cách giải thích, nêu rõ các giả thuyết kèm mức độ tin cậy (`Observed` vs `Inferred`) và hướng kiểm chứng tiếp theo.
   - **Verify Before Edit**: Trước khi sửa script hook, bridge hoặc code tái tạo, xác minh rõ nguyên nhân gốc; không sửa mò hoặc chạy lại phân tích nặng không cần thiết.
2. **Surgical File Tools & Grep-Then-Slice (`<= 5` Reads)**:
   - Dùng `edit_file` trong phạm vi 1–30 dòng/lần (`CRLF` safe); cấm gọi >3 lệnh xóa 1 dòng liên tiếp hoặc dùng lệnh shell (`rm`, `del`, `Set-Content`) để sửa/xóa file.
   - **Touch Only What You Must & Clean Up Own Mess**: Khi sửa code/hook/tài liệu, không tự ý format lại hay refactor code lân cận; tự dọn dẹp import/biến mồ côi do chính thay đổi của mình tạo ra.
   - **Cú pháp tìm kiếm PowerShell hợp lệ**: Chỉ quét trong thư mục đích bằng `Get-ChildItem -Path "<đường-dẫn-thư-mục-đích>" -Filter "*.*" -Recurse | Select-String -Pattern "..."` (cấm truyền `-Recurse` vào `Select-String` hoặc quét tràn vào `node_modules`/`build`/`target`).
3. **Change Policy & Unified 3-Tier Swarm (`<= 5` Files = Direct; `> 5` Files / Đa Tầng = Native Swarm)**:
   - **Approval Gates**: Xin phép người dùng trước khi patch binary gốc, thay đổi kiến trúc dự án tái tạo, hoặc sửa hàng loạt file.
   - **Tầng 0 — Direct Scalpel (`<= 5` Files / `<= 2` Binaries)**: Jarvis trực tiếp thực thi, **CẤM** gọi Subagent hay Swarm.
   - **Tầng 1 — Swarm Scouts (`Gemini 4 Hydrogen (Low)`)**: Dùng `swarm` qua `/orchestrate` cho 2–3 nhánh khảo sát Read-Only độc lập một chiều (cấm `invoke_subagent`/`run_workflow`).
   - **Tầng 2 — Native Swarm (`> 5` Files hoặc Dịch ngược/Tái tạo đa tầng: Native Binary + JS/Managed + Network Capture)**: Kích hoạt built-in `swarm` (`native_swarm` / `/orchestrate`):
     - Khóa rõ `Boundary Contract` / `OFFSETS_DICTIONARY.md` / `evidence_id` trong brief; cấp `workspace: "share"` cho các Author sửa code/build đồng thời và giữ `workspace: "inherit"` cho Reader/RE và `verifier`.
     - Giao tiếp bằng mã bài `#seq` trên bảng tin; gắn `1 verifier` cho mỗi `2–4 authors` để kiểm tra chéo `evidence_id` và Clean Code; luôn thêm `monitor` (`swarm_monitor`) tự động canh kẹt ngầm (không dùng timer `schedule` ETA thủ công).
