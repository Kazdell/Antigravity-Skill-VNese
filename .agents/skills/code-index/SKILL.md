---
name: code-index
description: >-
  Lập và cập nhật chỉ mục dự án đa service (0 tiến trình chạy nền): kết hợp bản
  đồ kiến trúc cố định (.agents/state/SERVICE_INDEX.md) với Mem0 v2 Hybrid
  AST+FTS5+Vector CLI hoặc Semble CLI tự động cache/auto-update theo SHA-256.
---

# /code-index — Multi-Service Index Map & Hybrid / Semantic Code Search

Hệ thống chỉ mục đa lớp (**0 tiến trình chạy nền**) giúp Jarvis biết chính xác vị trí mọi service, endpoint, module và nhảy thẳng tới `file:line`. Hỗ trợ song song **Mem0 v2** (Hybrid AST + FTS5 + Vector RRF) và **Semble CLI**.

---

## 1. Index Nằm Ở Đâu & Cơ Chế Tự Cập Nhật

Dự án sử dụng **các vị trí chuẩn cố định ngoài Git repo** (không xả rác vào mã nguồn):

1. **Bản đồ Kiến trúc Cố định (`.agents/state/SERVICE_INDEX.md`) & Multi-Repo Atlas Pattern**:
   - Đặt cố định tại `<workspace_root>/.agents/state/SERVICE_INDEX.md`.
   - Lưu danh mục các service/sub-repos, danh sách feature modules (`XxxApi`), REST base paths (`@RequestMapping` / route), và Frontend routes chính kèm timestamp + Git HEAD ngắn để phát hiện index cũ.
   - **Với hệ thống Multi-Repo lớn (`>= 3` repos)**: Có thể tổ chức đồng bộ bộ tài liệu chỉ mục 3 lớp ở gốc workspace: `SERVICE_INDEX.md` (tra cứu máy/route nhanh) + `WORKSPACE_ATLAS.md` (bản đồ hạ tầng đa-repo & conventions) + `MODULE_BLUEPRINT.md` (bản đồ feature 4 tầng Spec/BE/FE + Delta + `OOS`) và `NEW_CHAT_PROMPT.md` (prompt nạp ngữ cảnh phiên mới, luôn cập nhật cùng `SERVICE_INDEX.md`).
   - **Khi nào đọc**: Jarvis kiểm tra `Test-Path .agents/state/SERVICE_INDEX.md` ngay đầu tác vụ lớn để nắm toàn cảnh các service chỉ trong 1 lần `read_file`.

2. **Hybrid AST + FTS5 + Vector Index Của Mem0 v2 (`mem0_rust_server.exe` — Khuyến Nghị Hạng Nhất)**:
   - Tự băm SHA-256 đường dẫn chuẩn hóa (16 ký tự hex đầu) và lưu SQLite WAL tại:
     `~/.mem0_rust/indexes/<project_hash>.db`
   - **Ưu điểm vượt trội**: Chunker theo **Tree-sitter AST** (Rust, TS/JS, Python, Java, C#, Go) + Markdown/Config; truy vấn **Hybrid RRF** kết hợp `FTS5 BM25` (tách `camelCase`/`snake_case` bắt trúng chính xác tên hàm/symbol) với `Vector Cosine` đa ngôn ngữ Anh/Việt/Code.
   - **Incremental Sync 2 tầng**: So sánh `(mtime, size)` để skip 0ms file chưa đổi, kiểm tra `SHA-256` trước khi re-chunk/re-embed; hỗ trợ `--mode lexical` / `--no-embed` khi cần 0MB RAM model.
   - Xem thêm vai trò **Structured Engineering Brain** (ADR, Gotcha, Staleness Detection) và chế độ MCP tại `.agents/skills/mem0-brain/SKILL.md`.

3. **Semantic Vector Index Tự Động Của `semble.exe`**:
   - Trên Windows, `semble` tự băm SHA-256 đường dẫn tuyệt đối của thư mục và lưu tại:
     `%LOCALAPPDATA%\semble\Cache\<sha256_path>\index`
   - **Tự động Update 100%**: Mỗi khi gọi `semble search`, nó tự đối chiếu `mtime` và danh sách file thực tế với `metadata.json`. Nếu có file mới/sửa/xóa, nó **tự động rebuild & lưu lại index mới**; nếu không đổi, nó đọc thẳng từ đĩa trong vài ms.

- **Mẹo tốc độ cho Multi-Repo**: Với cả **Mem0 v2** và **Semble**, luôn truyền đường dẫn **từng sub-repo cụ thể** (VD: `<workspace>/backend-service` hoặc `<workspace>/frontend-web`) thay vì cả thư mục mẹ khổng lồ, để khi sửa FE thì cache index của BE vẫn còn nguyên hiệu lực.

---

## 2. Chế Độ Chạy Khi User Gọi `/code-index` Hoặc `/code-index update`

Thực hiện gộp song song trong 1–2 lượt (chọn **Mem0 v2** nếu có sẵn `mem0_rust_server.exe`, hoặc **Semble** như luồng truyền thống):

### Nhánh A — Với Mem0 v2 (Tự Động Sinh Map + Hybrid Index)
```powershell
# 1. Đồng bộ incremental index cho từng sub-repo (thêm --mode lexical nếu muốn siêu nhanh không nạp model)
mem0_rust_server.exe index <subrepo_path> --mode hybrid --format compact

# 2. Tự động sinh / cập nhật trực tiếp .agents/state/SERVICE_INDEX.md từ AST + metadata dự án
mem0_rust_server.exe map <subrepo_path> --write-service-index
```

### Nhánh B — Với Semble + Quét Thủ Công (Luồng Chuẩn Hiện Có)
1. **Quét nhanh khung sườn các Service/Repo**:
   - Liệt kê các sub-repos, trích xuất nhanh danh sách feature packages, `@RestController` / `@RequestMapping`, public `*Api.java` interfaces và `*.routes.ts` (giới hạn output gọn gàng).
2. **Ghi / Cập nhật `.agents/state/SERVICE_INDEX.md`** (`Overwrite: true`, kèm timestamp cập nhật gần nhất + Git HEAD ngắn của từng repo để biết khi nào index cũ).
3. **Warm-up Cache `semble` cho từng Service chính**:
   ```powershell
   semble search "api controller entry" <subrepo_path> -k 3 --content code
   ```

---

## 3. Cú Pháp Chuẩn Khi Tra Cứu Mã Nguồn Hàng Ngày

### Tùy Chọn 1 — Mem0 v2 CLI (Hybrid AST + FTS5 + Vector RRF)

```powershell
# 1. Tìm code Hybrid (mặc định top 5, đầu ra siêu gọn file:start-end [symbol] cho Direct Locus Jump):
mem0_rust_server.exe search-code "<mô tả nghiệp vụ / tên hàm / lỗi>" <target_repo_path> -k 5 --format compact

# 2. Lọc chính xác theo ngôn ngữ hoặc thư mục con (hoặc chạy thuần Lexical 0MB RAM model):
mem0_rust_server.exe search-code "<tên symbol / logic>" <target_repo_path> -k 5 --lang rust --path-prefix "src/core" --format compact
mem0_rust_server.exe search-code "<tên symbol chính xác>" <target_repo_path> -k 5 --mode lexical --format compact

# 3. Xem nhanh bản đồ kiến trúc module/entrypoints (< 1.500 token, 0ms không nạp embedder):
mem0_rust_server.exe map <target_repo_path> --max-depth 3 --format compact
```

### Tùy Chọn 2 — Semble CLI (Semantic Vector Search)

```powershell
# 1. Tìm code theo ngữ nghĩa / nghiệp vụ (mặc định top 5, tự động dùng/cập nhật cache):
semble search "<mô tả nghiệp vụ / tên API / logic>" <target_repo_path> -k 5 --content code

# 2. Tìm cả trong tài liệu (.md) và cấu hình (.yml/.json):
semble search "<từ khóa cấu hình / quy ước>" <target_repo_path> -k 5 --content all

# 3. Tìm các đoạn code tương tự hoặc liên quan quanh 1 tọa độ đã biết:
semble find-related <relative_file_path> <line_number> <target_repo_path> -k 5
```

Sau khi có tọa độ `file` + `line` từ **Mem0 v2** hoặc **Semble**, dùng `read_file` nhảy thẳng vào cửa sổ `200–400` dòng quanh vị trí đó (`Direct Locus Jump`).
