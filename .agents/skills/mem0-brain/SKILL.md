---
name: mem0-brain
description: "[index | search | remember | recall] Bộ não dự án & chỉ mục Hybrid Mem0 v2 (ADR, Gotcha, tra file:line)."
---

# /mem0-brain — Local Project Brain & Hybrid Indexer (Mem0 v2)

Vận hành `mem0_rust_server.exe` lưu SQLite WAL tại `~/.mem0_rust/` (0 file rác trong Git). Embedding mặc định ONNX INT8 (`bge-small-en-v1.5-q`, tự xả về ~12 MB sau 3 phút rảnh); truyền `--no-embed` / `--mode lexical` để chạy thuần AST+FTS5 (0MB RAM model).

## 1. Dual Role
- **Hybrid Indexer (`indexes/<project_hash>.db`)**: Tree-sitter AST + Markdown chunker + sync incremental (`mtime`+`SHA-256`) + Hybrid RRF (`FTS5 BM25` + `Vector Cosine`) -> trả tọa độ `file:start-end` & symbol map (`< 1.500` tokens).
- **Engineering Brain (`brain.db`)**: Lưu `kind` (`decision`, `gotcha`, `convention`, `preference`, `fact`), `scope` (`global` / `project:<sha256_16>`), dedup cosine `>= 0.88`, và phát hiện `stale: true` khi `linked_files` thay đổi.

## 2. MCP Mode vs Zero-Daemon CLI Mode
- **MCP (`mcp_config.json`)**: `"command": "C:\\Users\\ACER\\Downloads\\Mem0ai - Rust\\target\\release\\mem0_rust_server.exe", "args": ["mcp"]` *(tùy chọn `"--no-embed"`, `"--data-dir"`, `"--model"`).*
  - **8 Tools**: `index_project` | `search_code` (`file:L1-L2`, auto-sync) | `get_project_map` (0ms) | `remember` (`linked_files` SHA-256) | `recall` (trả kèm `stale`/`stale_files`) | `update_memory` | `forget` (`confirm: true` khi xóa cả scope) | `list_memories` (0ms).
  - **3 Resources**: `mem0://projects` | `mem0://project/{hash}/map` | `mem0://project/{hash}/memories`.
- **Zero-Daemon CLI** *(khuyên dùng cho Swarm/Subagents, luôn kèm `--format compact`)*:
  ```powershell
  mem0_rust_server.exe index "<repo>" --mode hybrid --format compact
  mem0_rust_server.exe search-code "<query>" "<repo>" -k 5 [--lang rust --path-prefix "src/core"] --format compact
  mem0_rust_server.exe map "<repo>" --max-depth 3 --format compact   # hoặc --write-service-index
  mem0_rust_server.exe remember "<ADR/Gotcha>" --project "<repo>" --kind gotcha --title "<tên>" --tags "a,b" --files "src/a.rs" --importance 4 --format compact
  mem0_rust_server.exe recall "<query>" --project "<repo>" -k 5 --format compact
  mem0_rust_server.exe list|update|forget|status|dashboard [--port 8899 --host 127.0.0.1]
  ```

## 3. Kỷ Luật Bộ Nhớ & Tác Chiến
1. **High-Signal Only**: Chỉ lưu `decision`/`gotcha`/`convention`/`preference` giúp tránh mất 15+ phút debug ở phiên sau; luôn gắn `linked_files` (relative path). **CẤM** lưu chat log, build log tạm, nội dung đọc sẵn bằng `read_file`, hoặc việc đang làm dở (`handover` mới làm việc đó).
2. **Stale Gate (`stale: true`)**: Không tin ngay ký ức bị đánh dấu stale -> dùng `read_file` kiểm tra `stale_files` trên đĩa -> `update_memory` (hoặc `forget`) cho khớp sự thật.
3. **Luồng chuẩn**: Đầu tác vụ gọi song song `get_project_map` + `recall` -> `search_code` lấy tọa độ -> `read_file` `200–400` dòng (**Direct Locus Jump**). Cuối tác vụ chỉ `remember` tri thức bền vững.
