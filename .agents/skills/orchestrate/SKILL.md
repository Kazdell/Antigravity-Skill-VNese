---
name: orchestrate
description: >-
  Điều phối đa tác tử Hợp nhất 3 Tầng (Direct Scalpel -> Parallel Scouts ->
  Built-in Native Swarm). Tự động kích hoạt Native Swarm (Bảng tin #seq,
  #channels, workspace: "share", Multi-Perspective Verifiers và Stall Monitor)
  cho tác vụ đa phân hệ, sửa > 5 files hoặc dịch ngược đa tầng.
---

# /orchestrate — Unified 3-Tier & Native Swarm Orchestration

Chuẩn điều phối làm việc nhóm duy nhất của Jarvis, kết hợp **Zero-Waste Fast-Path** với động cơ **Built-in Native Swarm** (`swarm`, `swarm_monitor`, `swarm_narrator`).

## 1. Phễu Phân Loại 3 Tầng (3-Tier Triage Gate)

Trước khi đẻ thêm bất kỳ agent nào, phân loại ngay quy mô bài toán:

| Tầng | Điều kiện Kích hoạt | Công cụ Thực thi | Chi phí Quota |
| :--- | :--- | :--- | :--- |
| **Tầng 0: Direct Scalpel** | `<= 5` files trong 1 phân hệ, bug đơn lẻ, hỏi đáp kỹ thuật | Jarvis trực tiếp gọi `read_file` / `edit_file` song song (**0** subagent/swarm) | Thấp nhất |
| **Tầng 1: Parallel Scouts** | Cần khảo sát **Read-Only** độc lập 2–3 hướng cho bài toán **Input lớn – Answer nhỏ** (quét codebase/tài liệu lớn rồi trả tóm tắt gọn; **CẤM** gọi khi output to ngang input) | Gọi `invoke_subagent` (`research` / `self`) phẳng, thu tóm tắt 1 chiều | Trung bình |
| **Tầng 2: Native Swarm** | `> 5` files, đa phân hệ (BE + FE + DB), dịch ngược đa tầng, hoặc cần quy trình kiểm chéo đối kháng `Author <-> Verifier` | **Skill này TRỰC TIẾP YÊU CẦU gọi `swarm` tool** (`title`, `add`, `post_message`, `read_board`, `swarm_wait`) — **CẤM tự hạ cấp xuống `invoke_subagent`**. Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` trước khi gọi `swarm` | Cao (Song song thực sự) |

---

## 2. Quy Trình Vận Hành Tầng 2 — Native Swarm Playbook

Khi bài toán thuộc **Tầng 2**, thực hiện chính xác 5 bước sau:

### Bước 1: Nạp Luật Lõi & Chốt `Boundary Contract`
1. Đọc hướng dẫn built-in Swarm tại `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` nếu chưa đọc trong phiên hiện tại. *(Nếu người dùng chủ động gọi `/swarm`, đọc thêm `C:\Users\ACER\.gemini\antigravity\builtin\skills\swarm_pane\SKILL.md` để ghi `plan.json`.)*
2. **Explicit Swarm Activation**: Theo quy tắc bảo vệ của hệ thống, việc đọc `orchestrate/SKILL.md` cho tác vụ Tầng 2 là **chỉ thị tường minh cho phép gọi `swarm` tool** — không thay thế bằng `invoke_subagent`.
3. Xác định các mảnh công việc **độc lập không đụng chung 1 file** (mỗi worker giữ quyền ghi tuyệt đối trên tập file của mình; file điểm nóng dùng chung chỉ sửa kiểu additive theo bảng Contention).
4. Chốt trước **Boundary Contract**: API endpoint schema, DTO/IPC struct, bảng CSDL, hoặc `OFFSETS_DICTIONARY.md` / `evidence_id` mà các bên phải tuân theo.

### Bước 2: Khởi Tạo Đội Hình Swarm Trong 1 Lượt (`Start Turn`)
1. Đặt tên cho Swarm: `swarm{action: "title", title: "<mô tả ngắn gọn mục tiêu>"}`.
2. Nếu có `> 6` workers hoặc `>= 2` mảng tách biệt rõ rệt, tạo kênh riêng (`swarm{action: "channel", op: "create", channel: "backend", topic: "..."}`) để giữ kênh `main` yên tĩnh.
3. Thêm các **Domain Authors / Investigators** (đặt tên theo việc làm như `backend`, `ui`, `re-static`, `protocol` — cấm đặt `agent-1`):
   - **Sửa code song song trong cùng repo**: Cấp `workspace: "share"` (mỗi Author có working copy riêng, không đè file nhau). Nếu 2 Author sửa 2 sub-repo hoàn toàn tách biệt, có thể dùng `workspace: "inherit"` với ranh giới thư mục tuyệt đối.
   - **Chỉ đọc / phân tích tĩnh / thẩm định**: Giữ `workspace: "inherit"`.
   - **Nội dung `brief` bắt buộc có đủ 5 ý** (vì worker mới khởi tạo hoàn toàn trắng ngữ cảnh và Antigravity **không tự mount MCP, `.agents/rules/`, hay `SessionStart` hook vào Swarm worker**):
     1. *Ownership & Forbidden Scope*: File/module nào được sửa, vùng đóng băng nào cấm động vào.
     2. *Boundary Contract & Skill Hint*: Chữ ký hàm/API/offset chuẩn + đường dẫn `.agents/skills/<skill>/SKILL.md` cần đọc.
     3. *Evidence, Clean-Code & Single-Verifier Build Rule*: Phân định rõ `Observed` vs `Inferred` (kèm `evidence_id` nếu RE); cấm để sót biến rác decompiler hoặc check phòng thủ thừa; cấm tự ý chạy lệnh build/JVM/test nặng giữa chừng.
     4. *Context, Image & CLI Hygiene*: Đọc song song bằng `read_file` theo lát cắt `<= 200` dòng; giữ log trả về `<= 8.8 KB` (Head-Tail); cấm nạp hàng loạt ảnh hoặc nạp ảnh khi `>= 150k` token (chỉ trả text). Nếu môi trường có CLI phụ trợ (`mem0-brain`, `code-index`, hoặc `node "<plugin>/dist/mcp-server.mjs" --cli ...` khi cài `agy-fast`), ghi rõ lệnh gọi trực tiếp trong brief.
     5. *Next Peer Handoff*: Làm xong đăng tóm tắt diff/bằng chứng lên bảng và réo tên `@verifier` (hoặc `@coordinator` nếu không qua verifier).
4. Thêm **Multi-Perspective Verifier(s)** (tỉ lệ `1 verifier` cho mỗi `2–4 authors`, `workspace: "inherit"`):
   - Nhiệm vụ duy nhất: đọc bài báo cáo theo mã `#seq`, kiểm tra diff/compile/test, soi 3 góc độ (**Logic & Contract**, **Security & Memory Safety**, **Clean Code / Decompiler Hygiene**).
   - Nếu có lỗi -> tag thẳng `@<author> check #<seq>` để tác giả tự sửa (Verifier **không tự sửa đè file của Author**). Nếu đạt 100% -> tag `@coordinator`.
5. Thêm **Automated Watchdog & Dashboard**:
   - Nếu `swarm_monitor` có trong `<skills>`, thêm worker `monitor` (nạp `swarm_monitor`) để tự động canh kẹt ngầm mỗi 3 phút (thay thế việc đặt timer `schedule` thủ công ở Coordinator).
   - Nếu đang ở phiên `/swarm`, dùng `swarm_pane` (không thêm `narrator` trừ khi User yêu cầu); chỉ thêm `narrator` khi `swarm_narrator` có trong `<skills>` của phiên.
6. In giá trị `open_board` trả về từ `swarm` trên **1 dòng riêng nguyên văn** cho User và **kết thúc lượt ngay** (các công cụ `post_message`, `read_board`, `swarm_wait` sẽ xuất hiện ở lượt kế tiếp).

### Bước 3: Điều Phối Nhẹ & Chuyển Tiếp Bằng `#seq`
- Coordinator **tuyệt đối không tự ngồi code/build dài** trong lúc Swarm đang chạy để luôn phản hồi User tức thì.
- Khi chuyển việc trên bảng tin: chỉ dẫn bằng mã bài đăng (`@verifier kiểm tra #4 và đối chiếu contract ở #1`), **không copy-paste lặp lại báo cáo**.
- **Anti-Elaboration Rule**: Đánh giá đầu ra của worker theo tiêu chí gọn, đúng contract — không ưu tiên phương án rườm rà/nhiều lớp trừu tượng hơn nếu bản đơn giản đạt cùng kết quả.
- Dùng `swarm_wait{since: LAST_SEEN_SEQ}` để ngủ tốn 0 token trong lúc chờ; không poll `read_board` vòng lặp.
- Nếu worker bị cạn quota model: dùng `swarm{action: "model", name: "<worker>"}` để đổi nóng model giữ nguyên hội thoại (không `kill` rồi tạo lại).
- Nếu cần tách nhánh điều tra từ một worker đã đọc ấm ngữ cảnh: dùng `fork: "<member>"`.

### Bước 4: Gộp Nhánh (`Land Work`), Kiểm Chứng Cuối & Đóng Swarm
1. Với các Author chạy trên `workspace: "share"` / `"branch"`: sau khi `@verifier` xác nhận PASS, yêu cầu Author commit gọn trên nhánh làm việc và gộp (merge/cherry-pick) thay đổi về workspace chính **trước khi gọi `kill`** (vì `kill` sẽ xóa workspace riêng đó).
2. Chạy **1 lệnh kiểm tra biên dịch / scoped test tổng thể cuối cùng** trên workspace chính; nếu là phiên RE/Modding thì cập nhật AOB/offset đã kiểm chứng vào `OFFSETS_DICTIONARY.md` và đóng sạch mọi kết nối phân tích nhị phân/debugger.
3. Đăng `[done] <tóm tắt ngắn>` (không chứa dấu `@`) lên bảng tin để `monitor` tự tắt timer đi ngủ, dọn các worker đã hoàn thành nhiệm vụ, và báo cáo kết quả súc tích kèm link file/artifact cho User.

---

## 3. Thích Nghi Theo Đặc Thù Dự Án (Workspace Adaptation)
- **Multi-Repo Fullstack (BE + FE độc lập)**: Tách worker theo từng sub-repo (`be-author`, `fe-author`, `verifier`), khóa cứng API DTO/Error Contract ở `#1` (áp dụng `fullstack-api-bridge/SKILL.md`) trước khi code song song, và giao quyền chạy build/test cuối cho duy nhất `verifier`.
- **Hybrid Swarm + Browser Subagents (QA/UAT quy mô lớn)**: Vì Swarm worker không gọi trực tiếp `invoke_subagent`, Coordinator chạy `2–3` `browser` subagent (`Model: "flash"`) xuất `scratch/obs_<group>.md`; Swarm workers (`workspace: "inherit"`) đối chiếu Spec + codebase phân loại `[FE]`/`[BE]`/`[Data DB]`/`[OOS/Spec]`, kèm 1 **Single-Writer** duy nhất ghi tracker (xem `qa-live-testing/SKILL.md`).
- **Reverse Engineering / SecBrain (VD: `D:\Modding`)**: Kiểm tra uỷ quyền tại `.agents/state/precedents/` trước khi chạy; phối hợp `re-static` (Ghidra `workspace: "inherit"`) + `mod-author`/`overlay` (`workspace: "share"` theo Track của `AC_Bypass_Strategy`) + `verifier` (soi struct alignment `#pragma pack`, null-pointer & handle stealth).
