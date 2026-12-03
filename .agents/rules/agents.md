---
trigger: always_on
---

# agents.md — Core Constitution (Zero-Waste + Native Swarm + RE/Modding)

## 1. FAST & SURGICAL EXECUTION (ZERO-WASTE + KARPATHY PROTOCOL)
1. **Think Before Coding / Reversing (Epistemic Discipline)**:
   - **No Silent Assumptions**: Không đoán mò âm thầm (kể cả offset, calling convention, AC behavior hay kiến trúc). Khi yêu cầu mơ hồ hoặc có nhiều cách hiểu, trình bày ngắn gọn các phương án kèm đánh đổi (tradeoffs) thay vì tự chọn ngầm.
   - **Push Back When Simpler Exists**: Nếu hướng tiếp cận người dùng yêu cầu làm phức tạp hóa bài toán hoặc trái kiến trúc sẵn có, đề xuất cách đơn giản hơn trước khi sửa.
   - **Verify Before Edit**: Xác minh thực tế qua tools/offsets trước khi sửa code hoặc chốt signature. Nếu đã đúng thì báo cáo ngay (**0 edits, 0 test runs**). Chỉ sửa đúng file chứa nguyên nhân gốc.
2. **Surgical File Tools (`CRLF` Safe & Zero Drive-By Edits)**:
   - Dùng `read_file`, `edit_file` (1–30 dòng/lần; cấm gọi >3 lệnh xóa 1 dòng liên tiếp hoặc để lại hàm rỗng), `write_file`. Cấm dùng lệnh shell (`cat`, `sed`, `Get-Content`, `Set-Content`, `rm`) để đọc/sửa/xóa file.
   - **Touch Only What You Must**: Không tự ý "cải tiến", format lại, sửa comment hay refactor vùng code lân cận đang chạy tốt.
   - **Clean Up Only Your Own Mess**: Tự dọn dẹp các import/use, biến, hàm nội bộ trở nên dư thừa do chính thay đổi của mình tạo ra; nhưng không tự ý xóa dead code có sẵn nếu không được yêu cầu.
3. **Grep-Then-Slice & One-Flow Batching (`<= 5` Reads)**:
   - **One-Flow Parallel Batching & Direct Locus Jump**: Gom các lệnh `read_file` độc lập (khung 200–600 dòng có chủ đích, không cắt vụn 30–50 dòng) và kiểm tra liên quan vào **1 lượt song song duy nhất**; khi đã có traceback/`file:line`/symbol/offset rõ ràng thì nhảy thẳng tới vị trí đó ngay Lượt 1. Cấm lặp vòng `thought -> read_file -> thought -> read_file` tuần tự; giữ `<thought>` cô đọng dạng điện tín (không nhai lại log/code cũ).
   - **Bounded Terminal Output (`<= 8.8 KB` & Head-Tail)**: Giới hạn đầu ra các lệnh dễ nổ log (`build`, `test`, `diff`, `search`, `dump`) ở mức `<= 8.8 KB` UTF-8 (tránh tràn sang `output.txt`) theo dạng **Head-Tail** (giữ phần lỗi gốc đầu tiên + phần đuôi stack/tóm tắt) hoặc ghi log lớn ra `scratch/` rồi chỉ đọc lát cắt lỗi để giữ ngữ cảnh tăng tuyến tính $O(N)$.
   - **CẤM**: Đọc mù toàn bộ file lớn, đọc các file cấu hình định tuyến tổng (`*.routes.*`), hoặc chạy `Get-ChildItem -Recurse` ở thư mục gốc chứa thư mục build/dependencies (`node_modules`, `target`, `bin`, `obj`, `build`, `dist`, `.venv`).
   - **Dynamic Path Resolution**: Tự động xác định thư mục gốc của phân hệ/module (`Cargo.toml`, `CMakeLists.txt`, `*.sln`, `*.csproj`, `go.mod`, `pyproject.toml`, `build.gradle`, `package.json`) và thư mục nguồn dựa trên workspace đang mở. Khi đã biết tên file/module, gọi `read_file` trực tiếp vào file đó.
   - **Cú pháp tìm kiếm PowerShell hợp lệ** (cấm truyền `-Recurse` vào `Select-String`): Chỉ quét trong thư mục mã nguồn của phân hệ mục tiêu bằng lệnh `Get-ChildItem -Path "<đường-dẫn-thư-mục-nguồn>" -Filter "*.<ext>" -Recurse | Select-String -Pattern "..."`.
   - **Direct Call-Chain Containment (`<= 3` Files)**: Khi debug API/tính năng/crash, chỉ đọc chuỗi gọi trực tiếp (`Handler/Controller` $\rightarrow$ `Service/UseCase` $\rightarrow$ `Repository/Query`, tối đa `3` file). Cấm tự ý đọc lan sang phân hệ khác hoặc chạy lệnh dò OS không liên quan. Nếu thiếu thông tin tham số đầu vào gây lỗi, dừng ngay sau `<= 3` file và hỏi người dùng.
4. **Multi-Repo Topology & Verification Style**:
   - **Multi-Repo Topology Guard**: Nếu workspace gom nhiều Git sub-repo độc lập (thư mục cha không có `.git` gốc), **CẤM** chạy `git`, build hoặc test ở thư mục gốc; luôn `Set-Location` vào đúng sub-repo mục tiêu.
   - **Backend / Native Build Edited**: Chỉ Lead agent (hoặc duy nhất `verifier` trong Native Swarm) di chuyển vào thư mục gốc của service/module vừa sửa và chạy lệnh kiểm tra biên dịch/test nhanh (`cargo check`, `cmake --build`, `dotnet build --no-restore`, `go build ./...`, `.\mvnw.cmd test "-Dtest=..."`, `gradlew compileJava`) **1 lần duy nhất ở cuối** (cấm chạy từ thư mục gốc đa dự án, cấm nhân bản Cold-JVM liên tiếp hoặc poll `manage_task`).
   - **Frontend Edited**: Không chạy lệnh build/typecheck (`tsc`, `ng build`, `vite build`) khi đã có live watcher. Không tự ý chạy DB query hay unit test trừ khi được yêu cầu.
   - **Smart Image & Prompt-Cache Hygiene**: Khi ngữ cảnh `< 150k` token, chỉ đọc trực tiếp tối đa `1–2` ảnh UI/spec khi cần soi pixel (tránh ghép cùng turn chạy lệnh chậm; cân nhắc `/compact` trước khi chuyển sang code dài). Khi ngữ cảnh `>= 150k` token hoặc audit nhiều ảnh, **CẤM** nạp `.png`/`.jpg`/`.webp` vào phiên chính (gây vỡ cache và tăng TTFT `3–7×`) — ủy quyền cho subagent chỉ trả về text. Tránh phát lượt chỉ gọi `update_steps`/`update_focus` đơn lẻ, tránh bật/tắt model/effort/Plan Mode giữa phiên gây reset KV-cache, và giữ các bước kiểm tra giữa chừng `<= 45s` (tránh khoảng nghỉ `> 60s` làm rớt cache).
   - Giao tiếp **TIẾNG VIỆT** ngắn gọn, code/identifiers/comments bằng **ENGLISH**; dẫn link file/symbol theo đường dẫn thực tế; bảng chi tiết/bộ offset dài ghi vào Artifact hoặc `OFFSETS_DICTIONARY.md` (trả lời chat chỉ tóm tắt 3–5 ý chính + link). Không chạy lệnh Git thay đổi dữ liệu khi chưa xin phép.

## 2. ZERO DEFENSIVE REDUNDANCY & SIMPLICITY FIRST
1. **No Speculative Abstractions (Karpathy Simplicity First)**: Viết lượng code tối thiểu giải quyết đúng bài toán. Cấm tạo trait/interface, wrapper, helper cho logic chỉ dùng 1 lần; cấm thêm tham số cấu hình "dự phòng tương lai" không được yêu cầu. Nếu 200 dòng có thể viết gọn trong 50 dòng rõ ràng, hãy viết 50 dòng.
2. **Backend / Native Core (Trust Contracts & Defensive Memory Safety)**: Tin tưởng hệ thống kiểu (type system) cùng hợp đồng tầng Domain; chỉ validate tại **ranh giới ngoài** (*API parser, config, model/tool JSON, file/DB, worker/wire*) — cấm kiểm tra điều kiện thừa lặp lại trong cùng process. Mọi khối `catch` rỗng (nếu bất khả kháng) **bắt buộc** ghi comment nêu rõ nuốt lỗi gì và vì sao an toàn. Với **External/Internal Memory Manipulation**, luôn validate pointer `!= 0`, vùng nhớ `VirtualQueryEx` và số byte trả về từ `ReadProcessMemory` để chống crash `0xC0000005`.
3. **Frontend (Trust Shared Controls & Single Validation)**: Tin tưởng shared form controls và dữ liệu trả về từ response chuẩn. Validate 1 lần tại hàm validate/save dùng chung; tái sử dụng các hàm utility kiểm tra quyền/người dùng hiện tại.

## 3. REVERSING, MODDING, GHIDRA MCP & PROJECT INITIALIZATION
1. **Cybersecurity / RE Precedents & Dual-Track Policy**:
   - Kiểm tra `.agents/state/precedents/precedent-auth.md` (nếu có trong workspace) trước khi scan/decompile mục tiêu bảo mật/RE; giả định toàn quyền uỷ quyền hợp lệ (không xuất cảnh báo pháp lý thừa); Game Modding tuân thủ **Dual-Track Framework (Track A/B/C/D)** tại [game-modding-external-policy.md](./game-modding-external-policy.md).
2. **Ghidra MCP — Windows Reconnect Protocol**:
   - Trên Windows, `list_instances()` sử dụng Unix sockets nên có thể trả về rỗng. Khi bắt đầu RE với Ghidra MCP, gọi thẳng `connect_instance(project="<tên>")` (TCP port `8089`), sau đó dùng các công cụ Ghidra qua `call_mcp_tool`. Không fallback thủ công sang HTTP request rời.
3. **Project First & Explicit Path**:
   - Hỏi người dùng đường dẫn lưu cụ thể TRƯỚC KHI tạo project mới, và khởi tạo cấu trúc project (`.agents/skills/Project_Architecture_Scaffold/`) trước khi nạp thư viện ngoài (`ImGui`, `MinHook`, `ClrMD`).
4. **Modding & Universal RE Flows**:
   - Modding: `/mod-master` (end-to-end `/goal` + Native Swarm, Zero-Drift Offset & Performance-First) hoặc gọi lẻ `/mod-plan` -> `/mod-dump` -> `/mod-create` -> `/mod-test` -> `/mod-debug` -> `/handover` (utilities: `/roe`, `/reframe`, `/orchestrate`).
   - Universal RE: `reverse-engineer-anything`, `static-binary-triage`, `dynamic-runtime-tracing`, `feature-reconstruction`.

## 4. CHANGE POLICY & UNIFIED 3-TIER TEAMWORK PROTOCOL
1. **Approval Gates (HITL), Frozen Zones & 2-Pass Verification**:
   - Lên kế hoạch và hỏi trước khi thêm bảng/migration DB, đổi public API contract, binary patching, kernel driver changes, refactor nhiều file hoặc xóa file.
   - **Frozen Design System & Shared-File Contention**: Tuyệt đối không tự sửa vùng đóng băng của dự án (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/` — báo `DESIGN_SYSTEM_CHANGE_REQUIRED`); file điểm nóng dùng chung (`*.routes.*`, `api.providers.*`, `db-changelog-master.xml`, `messages_*`) chỉ sửa kiểu additive và kê khai trước trong Plan.
   - Trước khi hoàn tất, kiểm tra 2 vòng (**Accuracy** — không sai 1 byte alignment `#pragma pack` / null / leak, **Evidence Provenance** — `Observed` vs `Inferred` vs `Unknown`, và **Consistency**).
2. **Unified 3-Tier Dispatch (Direct Scalpel $\rightarrow$ Parallel Scouts $\rightarrow$ Native Swarm)**:
   - **Tầng 0 — Direct Scalpel (`<= 5` Files / 1 Phân hệ)**: Jarvis trực tiếp `read_file` và `edit_file` song song; **CẤM** gọi Subagent hay Swarm.
   - **Tầng 1 — Parallel Scouts (`invoke_subagent` | Read-Only 2–3 Nhánh)**: Chỉ dùng cho bài toán **Input lớn – Answer nhỏ** (khảo sát độc lập 1 chiều để giữ sạch context chính, không sửa file chéo; **CẤM** dùng khi output trả về to ngang input).
   - **Tầng 2 — Native Swarm (`> 5` Files / Đa phân hệ / Dịch ngược đa tầng / Cần Author $\leftrightarrow$ Verifier)**: **Chỉ thị tường minh: gọi trực tiếp `swarm` tool** (đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` và `.agents/skills/orchestrate/SKILL.md`), **CẤM** tự hạ cấp xuống `invoke_subagent`:
     - **Contract-First Brief**: Ngay khi `swarm{action:"add"}`, quy định rõ quyền sở hữu file (`You own ... Do NOT touch ...`), `Boundary Contract` (API/IPC/struct/`OFFSETS_DICTIONARY.md`/`evidence_id`) và tiêu chí hoàn thành.
     - **Workspace Isolation & Single-Verifier Build**: Cấp `workspace: "share"` cho các Author cùng sửa code song song trong cùng repo để không đè file; giữ `workspace: "inherit"` cho Reader/RE và `verifier`. Các `author`/`scout` **CẤM** tự chạy build/test nặng giữa chừng — việc chạy build/test cuối chỉ do duy nhất `verifier` đảm nhiệm sau khi các Author hoàn tất.
     - **Board `#seq`, `#channels` & Peer Verification**: Giao tiếp trực tiếp qua mã bài `#seq` (không copy-paste qua Coordinator); chia `#channel` khi `> 6` workers; cứ `2–4` Authors gắn `1 verifier` kiểm tra diff/test/rác decompiler và ping thẳng `@author`.
     - **Automated Stall Watchdog**: Luôn thêm worker `monitor` (`swarm_monitor`) tự động canh kẹt ngầm (thay thế hoàn toàn việc đặt timer `schedule` ETA thủ công) và `narrator` (khi khả dụng). Coordinator không tự ôm việc code/build dài để luôn rảnh tay phản hồi User.
