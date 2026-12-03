---
name: master
description: >-
  Siêu kỹ năng đường ống khép kín đầu-cuối (Unified Master Pipeline): Bắc cầu
  /code-index + /reframe + /grill-me -> /plan -> /orchestrate + /create + /goal
  (Unified 3-Tier Native Swarm) -> /audit. Chỉ cần gõ ý tưởng thô.
---

# /master — Unified End-to-End Master Pipeline (`Index + Reframe + Grill-Me -> Plan -> Swarm/Goal -> Audit`)

Đường ống điều phối khép kín từ một **ý tưởng thô ngắn gọn** đến khi kiểm chứng bàn giao hoàn chỉnh, kết hợp **Zero-Overhead Execution**, **Unified 3-Tier Native Swarm** và tự động móc nối **Domain Skills** của từng Workspace.

---

## Pha 1: Định Vị Context (`../code-index/SKILL.md`) + Quét Điểm Mù (`../reframe/SKILL.md`) + `/grill-me`

1. **Tự Động Định Vị Ngữ Cảnh (User không cần đính kèm `@file` thủ công)**:
   - Nếu dự án có `.agents/state/SERVICE_INDEX.md`, đọc ngay file đó + dùng `semble search` (theo [../code-index/SKILL.md](../code-index/SKILL.md)) để định vị chính xác các file/API liên quan trong `<= 3` bước gộp song song.
   - Nhận diện các **Workspace Domain Skills** hiện có (VD: các skill nghiệp vụ của dự án; hoặc `mod-plan`, `AC_Bypass_Strategy`, `Reverse_Engineering_Offsets` ở workspace Modding).
2. **Quét Điểm Mù Kỹ Thuật (`[../reframe/SKILL.md](../reframe/SKILL.md)`)**:
   - Kiểm tra các điểm mù kiến trúc, version, hợp đồng API/DB, ràng buộc bảo mật/hiệu năng (hoặc Track A/B/C nếu là RE) và lược bỏ chi tiết thừa theo YAGNI.
3. **Kích Hoạt `<GRILL_ME>`** *(Bỏ qua nếu User ghi `[skip-interview]` hoặc mọi nhánh đã rõ 100%)*:
   - Không hỏi những gì đã tự đọc được từ codebase/index.
   - Với mọi nhánh nghiệp vụ, kiến trúc hoặc phạm vi cần chốt: dùng `ask_question` đi từng điểm quyết định rõ ràng (luôn đặt phương án khuyến nghị lên đầu kèm tiền tố `(Recommended)`) cho đến khi thống nhất hoàn toàn mới sang Pha 2.

---

## Pha 2: Thiết Kế Kiến Trúc & Khóa Hợp Đồng Biên (`../plan/SKILL.md`)

1. Đọc và áp dụng [../plan/SKILL.md](../plan/SKILL.md) để ghi kế hoạch vào Artifact `implementation_plan.md`:
   - **Blast Radius & File Ownership**: Liệt kê chính xác các phân hệ/repo và tách quyền sở hữu file độc lập (cấm để 2 worker sửa chung 1 file).
   - **Boundary Contract**: Chốt cứng API endpoint, DTO, DB schema, bảng file dùng chung, hoặc `evidence_id` / struct layout và `OOS` trước khi viết code.
   - **3-Tier Dispatch Choice**: Chọn rõ **Tầng 0** (`<= 5` files — Direct Scalpel), **Tầng 1** (Read-Only Parallel Scouts — chỉ dùng cho tác vụ *Input lớn – Answer nhỏ*), hoặc **Tầng 2** (`> 5` files / Đa phân hệ — **bắt buộc dùng `swarm` tool**, không dùng `invoke_subagent` thay thế).
2. Trình bày kế hoạch gọn gàng chờ User duyệt trước khi sửa lớn (trừ khi User chỉ định chạy thẳng `[auto]`).

---

## Pha 3: Thực Thi Điều Phối & Bám Đích `<GOAL>` (`../orchestrate/SKILL.md` + `../create/SKILL.md`)

1. Thực thi theo [../orchestrate/SKILL.md](../orchestrate/SKILL.md) kết hợp [../create/SKILL.md](../create/SKILL.md) và các **Domain Skills** của Workspace:
   - **Tầng 0 (`<= 5` files)**: Jarvis trực tiếp chỉnh sửa gọn sắc trong 1 luồng (`0` subagent).
   - **Tầng 2 (`> 5` files / Multi-Repo / BE+FE / RE đa tầng)**: **Skill này + `orchestrate/SKILL.md` TRỰC TIẾP CHỈ THỊ gọi `swarm` tool** — **CẤM tự hạ cấp xuống `invoke_subagent`**. Đọc `C:\Users\ACER\.gemini\antigravity\builtin\skills\native_swarm\SKILL.md` và khởi chạy **Native Swarm** (`swarm{action:"title"}`, `swarm{action:"add"}` với `workspace: "share"` cho Author sửa/build song song, `workspace: "inherit"` cho Reader/Verifier, Single-Verifier Build Ownership, worker `monitor` canh kẹt tự động, in dòng `open_board` nguyên văn và kết thúc lượt để nhận `#seq` qua `swarm_wait`). Trong `brief` của mỗi Author, nhúng sẵn context đã định vị ở Pha 1, Contract ở Pha 2 và tên Domain Skill tương ứng.
2. **Kích Hoạt `<GOAL>` (Autonomous Goal Persistence)**:
   - Theo dõi sát danh sách nghĩa vụ (`Obligation Checklist`) đã cam kết ở Pha 2; không dừng nửa chừng khi chưa đạt 100%. Nếu Verifier hoặc trình biên dịch báo lỗi/lệch Contract, tự động điều phối sửa dứt điểm đến khi đạt `100% PASS`.

---

## Pha 4: Thẩm Định Chéo, Kiểm Chứng Biên Dịch & Bàn Giao (`../audit/SKILL.md`)

1. Áp dụng [../audit/SKILL.md](../audit/SKILL.md) (kết hợp [../mr-review/SKILL.md](../mr-review/SKILL.md) nếu cần bảng chấm MR sâu) để kiểm tra bảo mật, clean code và tuân thủ quy ước kiến trúc trên `git diff`.
2. **Land Work, Update Index & Scoped Verify**:
   - Nếu chạy Swarm trên `workspace: "share"`, gộp sạch thay đổi đã duyệt về nhánh chính trước khi đóng Swarm (`[done]`).
   - Nếu có thêm mới module / `@RestController` / route lớn và dự án đang dùng `.agents/state/SERVICE_INDEX.md`, cập nhật bổ sung vào file đó.
   - Chạy **1 lệnh kiểm tra biên dịch / lint / scoped test cuối cùng** trên đúng phân hệ vừa thay đổi (đóng sạch phiên binary/debugger nếu làm RE); tự sửa dứt điểm nếu lỗi build trước khi báo cáo kết quả ngắn gọn kèm link file.
