---
name: shrink
description: "[scan | cut | fix | weigh] Quét & tỉa dead code, dead file, unused dep, dead asset, code clone & cân build (khóa số lượng test)."
---

# /shrink — Thu Nhỏ Codebase An Toàn (Test-Gated Pruning)

> **Mode Lock**: Mặc định `/shrink` (`scan`) và `/shrink weigh` là **100% Read-Only**. Chỉ `/shrink cut` | `/shrink fix` mới được sửa/xóa file.
> **Thứ tự khi đi kèm `/audit`**: Nếu cùng 1 lượt gọi cả `/shrink` và `/audit` (bất kể thứ tự gõ), **LUÔN chạy `/shrink` trước $\rightarrow$ `/audit` sau** để không tốn công refactor code sắp bị xóa.

## 1. Bảng Chế Độ
| Lệnh | Quyền sửa | Chức năng |
|---|---|---|
| `/shrink` *(hoặc `/shrink scan`)* | **Read-Only** | Quét toàn repo (dead code, dead file, unused dep, dead asset, code clones), phân tầng `Keep / Risky / Safe` (`--lib` vs `--app`), không sửa file. |
| `/shrink cut` \| `/shrink fix` | **Write** *(khóa test)* | Chạy vòng lặp cắt an toàn theo kiểm chứng test + gộp code clone + báo cáo trước/sau. |
| `/shrink weigh` | **Read-Only** | Cân dung lượng build (`dist/`, `build/`, `.next/`, `target/release/`, `bin/Release/`): phân rã theo đuôi, top file nặng nhất, bắt `.map` source maps lọt prod và file đóng gói trùng. |

## 2. Hai Chế Độ Thực Thi (Ưu Tiên CLI/MCP Nếu Có)
- **CLI / MCP Mode** *(khi máy có cài `shrink-anything` hoặc MCP `shrink_*`)*:
  1. `shrink-anything scan` (`--all` / `--json`) -> kiểm tra ứng viên & chế độ `--lib` / `--app`.
  2. `shrink-anything cut -- <check>` (thêm `--size dist` nếu đo build; ưu tiên build + full test suite).
  3. Đọc `.shrink/TASK.md` (hoặc `shrink_task`) -> tự tay gộp **Duplicates** & thẩm định **Risky** bằng `edit_file` (diff nhỏ nhất).
  4. `shrink-anything verify` sau mỗi nhóm sửa -> `shrink-anything report` (kèm hướng dẫn `shrink-anything undo [--all]`).
- **Pure-Agent Mode** *(khi không cài CLI — chạy trực tiếp trên mọi repo)*:
  1. **Baseline Test-Count Lock**: Chạy lệnh check chuẩn (`npm test`, `cargo test`, `pytest`, `go test ./...`, `dotnet test`, `.\mvnw.cmd test`) **trước khi xóa gì**. Nếu baseline đang fail -> **DỪNG**. Ghi nhận số test gốc `tests_before`. Vùng không có test bao phủ -> chỉ báo cáo, không tự xóa mù.
  2. **Conservative Name-Counting & Triage**: Nạp [references/shrink-heuristics.md](./references/shrink-heuristics.md). Quét tên xuyên cả template/HTML/Vue/YAML/SQL/README. Chỉ xếp `Safe` khi mọi lần xuất hiện nằm trong chính định nghĩa và không dính vùng ngoại lệ (`Keep`/`Risky`).
  3. **Batch-then-Bisect & Cascade**:
     - Tách riêng nhóm **unused dependencies** (vì cần sync lockfile/`go mod tidy`) và nhóm **code/file/asset `Safe`**.
     - Cắt theo batch -> kiểm cú pháp/biên dịch + chạy check. Nếu fail -> **chia đôi nhị phân (binary bisect)** để cô lập đúng 1 nhát cắt làm hỏng và hoàn tác (*put back*) nguyên vẹn.
     - Lặp thêm `1–2` vòng (*cascade*) vì xóa hàm/file A có thể làm B hoặc package C trở thành mồ côi.
  4. **Duplicates & Risky**: Giữ 1 bản chuẩn cho code clone, chỉ đổi caller (không viết lại style). Với `Risky` (public member, framework convention, reflection), chỉ xóa khi chứng minh không có đường vào ẩn; còn nghi ngờ thì giữ lại và ghi rõ lý do.
  5. **Báo Cáo Trước/Sau**: Xuất bảng `lines | files | dependencies | assets/build size | ước tính tokens`, số test (`tests_before -> tests_after`), danh sách đã giữ/hoàn tác và lệnh khôi phục (`git checkout` / `shrink-anything undo --all`).

## 3. Rào Chắn Bắt Buộc
- **Test Immutability & Count Lock**: **CẤM** sửa, xóa hoặc skip file test để làm check pass; từ chối kết quả nếu `tests_after < tests_before`.
- **Frozen Zones & Library Safety**: Cấm chạm `shared/ui/`, `shared/utils/`, `core/`, `src/scss/` và cấm cắt public exports của thư viện (`--lib` / `--aggressive`) khi User chưa duyệt.
- **Game Engine Guard**: Bỏ qua quét dead asset trong dự án Unity (`ProjectSettings/`) và Unreal (`*.uproject`) vì tham chiếu bằng GUID.
