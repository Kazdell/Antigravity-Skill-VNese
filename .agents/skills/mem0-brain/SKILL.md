---
name: mem0-brain
description: >-
  Não bộ kỹ thuật cục bộ & Bộ lập chỉ mục mã nguồn Hybrid (Mem0 v2): kết hợp
  Tree-sitter AST + FTS5 + Vector RRF để tra cứu chính xác file:line và quản lý
  ký ức dự án có cấu trúc (ADR, Gotcha, Convention, Preference) kèm phát hiện
  lỗi thời theo file liên kết.
---

# /mem0-brain — Local Project Brain & Hybrid Code/Knowledge Indexer (Mem0 v2)

Kỹ năng vận hành **Mem0 Local v2** (`mem0_rust_server.exe`) cho Jarvis và các Swarm Workers. Lưu trữ hoàn toàn cục bộ trên SQLite WAL (`~/.mem0_rust/`), **không xả file rác vào Git repo dự án**.

---

## 1. Vai Trò Kép (Dual Role) Cho Jarvis

| Vai trò | Lưu trữ cục bộ | Cơ chế cốt lõi | Mục đích sử dụng |
|---|---|---|---|
| **(A) Hybrid Code & Docs Indexer** | `~/.mem0_rust/indexes/<project_hash>.db` | Tree-sitter AST Chunker + Markdown/Config Chunker + Incremental Sync (`mtime` + `SHA-256`) + **Hybrid RRF** (`SQLite FTS5 BM25` tách `camelCase`/`snake_case` + `Vector Cosine` đa ngôn ngữ Anh/Việt/Code + Symbol Boost) | Tra cứu nhanh tọa độ `file:start-end` & symbol để nhảy thẳng bằng `read_file` (**Direct Locus Jump**), tự sinh Project Architecture Map (< 1.500 token). |
| **(B) Structured Engineering Brain** | `~/.mem0_rust/brain.db` | Phân tầng `scope` (`global` / `project:<sha256_16>`), phân loại `kind` (`decision`, `gotcha`, `convention`, `preference`, `fact`), **Semantic Dedup/Upsert** (cosine ≥ `0.88`) & **Linked-File Staleness Detection** | Lưu giữ tri thức kỹ thuật bền vững xuyên phiên (ADR, root cause, bẫy hệ thống, quy ước dự án) và tự động cảnh báo `stale: true` khi mã nguồn liên quan đã thay đổi. |

> **Lưu ý hạ tầng**: Embedding mặc định dùng ONNX INT8 trực tiếp tối ưu RAM thấp (`bge-small-en-v1.5-q`, tắt CPU Memory Arena, 2 threads, tự xả model về ~12 MB sau 3 phút rảnh; đổi model qua `--model all-minilm-l6-v2-q` hoặc `--model paraphrase-multilingual-minilm-l12-v2-q`). Có thể truyền `--no-embed` hoặc `--mode lexical` để chạy thuần **AST + FTS5 BM25** (0MB RAM model, 100% offline).

---

## 2. Hai Chế Độ Vận Hành (MCP Mode & Zero-Daemon CLI Mode)

### Chế độ A — MCP Server Mode (Warm-Cache, MCP Spec `2025-03-26`)

Khuyến nghị cho phiên làm việc chính của Jarvis: giữ kết nối `BrainDb`, LRU cache `IndexDb` và `LazyEmbedder` ấm trong bộ nhớ (< 20ms/call; 0ms load model với `get_project_map`, `list_memories`, `forget` và đọc Resources).

#### Cấu hình MCP mẫu cho Antigravity (`mcp_config.json`)

```json
{
  "mcpServers": {
    "mem0-brain": {
      "command": "C:\\Users\\ACER\\Downloads\\Mem0ai - Rust\\target\\release\\mem0_rust_server.exe",
      "args": ["mcp"]
    }
  }
}
```

*(Tùy chọn thêm vào `"args"`: `"--no-embed"` để chạy siêu nhẹ chỉ FTS5+AST; `"--data-dir", "<path>"` để đổi thư mục DB; `"--model", "<name>"` để đổi model embedding).*

#### Danh sách 8 MCP Tools

| Tool | Tham số chính | Công dụng |
|---|---|---|
| `index_project` | `{ project_path, mode?: "hybrid" \| "lexical" }` | Đồng bộ incremental theo `mtime` + `SHA-256`, trả thống kê `added/updated/deleted/skipped`. |
| `search_code` | `{ project_path, query, limit?, lang?, path_prefix?, mode? }` | Hybrid RRF search trả tọa độ `file:L1-L2`, `symbol`, `score`, `preview` (tự động incremental sync nếu dự án chưa index hoặc đã đổi). |
| `get_project_map` | `{ project_path, max_depth? }` | Trả bản đồ kiến trúc tổng quan (module tree, ngôn ngữ, entrypoints, routes) — **0ms, không nạp embedder**. |
| `remember` | `{ content, scope?, project_path?, kind?, title?, tags?, linked_files?, importance? }` | Lưu/upsert ký ức thông minh có chống trùng (cosine ≥ `0.88`) và chụp snapshot `SHA-256` cho `linked_files`. |
| `recall` | `{ query, project_path?, scope?, kind?, tags?, limit? }` | Hybrid search ký ức (tự gộp `project` + `global` khi truyền `project_path`), trả kèm cờ `stale` & `stale_files`. |
| `update_memory` | `{ id, content?, title?, tags?, linked_files?, project_path?, importance? }` | Cập nhật ký ức đã có theo `id` (cập nhật nội dung/tag/mức quan trọng và làm mới snapshot `linked_files`). |
| `forget` | `{ id?, scope?, project_path?, confirm? }` | Xóa ký ức theo `id` hoặc dọn theo `scope`/`project_path` (**bắt buộc `confirm: true`** khi xóa cả scope). |
| `list_memories` | `{ scope?, project_path?, kind?, limit?, offset? }` | Liệt kê ký ức có lọc/phân trang — **0ms, không nạp embedder**. |

#### Danh sách 3 MCP Resources

- `mem0://projects` — Danh sách các dự án đã lập chỉ mục (đường dẫn, số file/chunk, git HEAD).
- `mem0://project/{hash}/map` — Bản đồ kiến trúc cô đọng của dự án theo `{hash}` (16 ký tự hex đầu của SHA-256 đường dẫn chuẩn hóa).
- `mem0://project/{hash}/memories` — Toàn bộ ADR, Gotchas, Conventions của dự án đó.

---

### Chế độ B — Zero-Daemon CLI Mode (0MB RAM Chạy Nền)

Khuyến nghị cho tác vụ nhanh, môi trường không bật MCP, hoặc **Swarm Workers / Subagents** gọi song song qua SQLite WAL (an toàn đa tiến trình). Luôn dùng `--format compact` để tối ưu token đầu ra (dạng `src/foo.rs:12-45 [fn bar] (0.91)`).

```powershell
# 1. Lập chỉ mục / cập nhật incremental cho 1 repo (hoặc dùng --mode lexical cho 0MB RAM model)
mem0_rust_server.exe index "<repo_path>" --mode hybrid --format compact

# 2. Tra cứu mã nguồn Hybrid AST + FTS5 + Vector (lọc theo ngôn ngữ / thư mục con)
mem0_rust_server.exe search-code "<mô tả nghiệp vụ hoặc tên symbol>" "<repo_path>" -k 5 --format compact
mem0_rust_server.exe search-code "OrderService" "<repo_path>" -k 5 --lang rust --path-prefix "src/core" --format compact

# 3. Xem bản đồ kiến trúc hoặc đồng bộ thẳng ra .agents/state/SERVICE_INDEX.md
mem0_rust_server.exe map "<repo_path>" --max-depth 3 --format compact
mem0_rust_server.exe map "<repo_path>" --write-service-index

# 4. Lưu ký ức kỹ thuật có cấu trúc (luôn gắn --files khi liên quan tới mã nguồn)
mem0_rust_server.exe remember "<nội dung ADR/Gotcha>" --project "<repo_path>" --kind gotcha --title "<tiêu đề ngắn>" --tags "db,sqlite" --files "src/storage/brain_db.rs" --importance 4 --format compact

# 5. Truy hồi ký ức dự án + global (kiểm tra cờ stale trong kết quả)
mem0_rust_server.exe recall "<chủ đề / triệu chứng lỗi>" --project "<repo_path>" -k 5 --format compact

# 6. Quản trị nhanh (liệt kê, cập nhật, xóa, trạng thái, dashboard local 127.0.0.1:8899)
mem0_rust_server.exe list --project "<repo_path>" --kind decision --limit 20 --format compact
mem0_rust_server.exe update "<memory_id>" --content "<nội dung mới>" --tags "arch,v2"
mem0_rust_server.exe forget --id "<memory_id>"
mem0_rust_server.exe forget --scope "project:<hash>" --yes
mem0_rust_server.exe status --format compact
mem0_rust_server.exe dashboard --port 8899 --host 127.0.0.1
```

*(Cờ toàn cục áp dụng cho mọi subcommand: `--no-embed` tắt nạp model vector, `--data-dir <path>` chỉ định thư mục dữ liệu riêng).*

---

## 3. Kỷ Luật Bộ Nhớ Nghiêm Ngặt (Strict Memory Discipline)

Với các model ngữ cảnh lớn có auto-compact gốc, lưu tràn lan làm **nhiễu tín hiệu và giảm chất lượng suy luận**. Bắt buộc tuân thủ 3 nguyên tắc thép:

1. **CHỈ Lưu Tri Thức Kỹ Thuật Tín Hiệu Cao (High-Signal Only)**:
   - `decision`: Quyết định kiến trúc (ADR), lý do chọn thiết kế/thư viện, các đánh đổi (trade-offs) đã chốt.
   - `gotcha`: Nguyên nhân gốc của lỗi khó tìm, bẫy cấu hình, hành vi ngầm của thư viện/DB/OS.
   - `convention`: Quy ước dự án, ranh giới module, file đóng băng (Frozen List), chuẩn API/naming.
   - `preference`: Sở thích kỹ thuật bền vững của người dùng (ngôn ngữ, công cụ build, phong cách code).
   - **Bắt buộc gắn `linked_files`** (đường dẫn tương đối so với gốc repo, VD: `["src/auth.rs", "Cargo.toml"]`) cho mọi ký ức gắn với mã nguồn cụ thể.

2. **TUYỆT ĐỐI KHÔNG Xả Rác Vào Brain**:
   - **CẤM** lưu lịch sử trò chuyện, bản tóm tắt từng lượt chat, log build/test nhất thời, hoặc các sự kiện vặt vãnh.
   - **CẤM** chép lại nội dung code/doc vốn đã đọc được dễ dàng bằng `search_code` / `read_file`.
   - **CẤM** gọi `remember` cho việc đang làm dở mang tính tạm thời (dùng `handover` hoặc task checklist thay thế).

3. **Cổng Kiểm Chứng Độ Tươi (`stale: true` Verification Gate)**:
   - Khi `recall` trả về bất kỳ bản ghi nào có **`stale: true`** (kèm `stale_files`):
     1. **KHÔNG được tin ngay** nội dung ký ức đó để ra quyết định sửa code.
     2. Bắt buộc dùng `read_file` đối chiếu trực tiếp các file trong `stale_files` trên đĩa.
     3. Sau khi xác minh: nếu quy tắc/thiết kế vẫn đúng hoặc có điều chỉnh, gọi `update_memory` / `remember` (gắn lại `linked_files` để làm mới `SHA-256`); nếu đã lỗi thời hoàn toàn, gọi `forget` để dọn sạch Brain.

---

## 4. Quy Trình Tác Chiến Nhanh Cho Jarvis

1. **Đầu tác vụ (khi vào repo quen hoặc tác vụ đa file)**:
   - Gọi song song `get_project_map` + `recall` (hoặc CLI `map` + `recall --format compact`) để nạp khung kiến trúc và mọi ADR/Gotcha đã biết trong 1 lượt.
   - Dùng `search_code` lấy đúng tọa độ `file:L1-L2`, sau đó dùng `read_file` nhảy thẳng vào cửa sổ `200–400` dòng (**Direct Locus Jump**).
2. **Cuối tác vụ (sau khi đã xác minh xong)**:
   - Tự hỏi: *"Nếu phiên chat sau mở lại repo này, biết điều này có giúp tránh mất 15+ phút debug hoặc tránh phá vỡ kiến trúc không?"*
   - Chỉ gọi `remember` (kèm `kind`, `tags`, `linked_files`) khi câu trả lời là **CÓ**.
