---
name: code-index
description: "[init | update] Lập & cập nhật SERVICE_INDEX.md + tra mã đa repo (Mem0 v2 Hybrid / Semble CLI)."
---

# /code-index — Multi-Service Index & Hybrid Code Search

## 1. Vị Trí Lưu & Tự Cập Nhật (Ngoài Git Source)
- **Kiến trúc cố định**: `.agents/state/SERVICE_INDEX.md` (services, `*Api`, REST paths, FE routes + timestamp + short HEAD). Multi-repo `>= 3` repos có thể kèm `WORKSPACE_ATLAS.md`, `MODULE_BLUEPRINT.md`, `NEW_CHAT_PROMPT.md`. Đọc `SERVICE_INDEX.md` đầu tác vụ lớn.
- **Mem0 v2 (`mem0_rust_server.exe`, ưu tiên)**: SQLite WAL `~/.mem0_rust/indexes/<sha256_16>.db`. Tree-sitter AST + Hybrid RRF (`FTS5 BM25` + `Vector Cosine`), incremental `(mtime, size)` -> `SHA-256`; `--mode lexical`/`--no-embed` cho 0MB RAM. (ADR/Gotcha/MCP xem `../mem0-brain/SKILL.md`).
- **Semble (`semble.exe`)**: Cache `%LOCALAPPDATA%\semble\Cache\<sha256_path>\index`, tự kiểm `mtime` & rebuild khi search.
- *Mẹo Multi-Repo*: Truyền path từng sub-repo riêng (BE/FE tách nhau) để không làm invalid cache lẫn nhau.

## 2. Cập Nhật (`/code-index` | `/code-index update`) & Tra Cứu
- **Mem0 v2**:
  ```powershell
  mem0_rust_server.exe index <subrepo> --mode hybrid --format compact
  mem0_rust_server.exe map <subrepo> [--max-depth 3 --format compact | --write-service-index]
  mem0_rust_server.exe search-code "<query>" <repo> -k 5 [--lang rust --path-prefix "src/core"] [--mode lexical] --format compact
  ```
- **Semble** (nếu không dùng Mem0): cập nhật `.agents/state/SERVICE_INDEX.md` + chạy:
  ```powershell
  semble search "<query>" <repo> -k 5 --content code   # hoặc --content all
  semble find-related <relative_file> <line> <repo> -k 5
  ```
Sau khi có `file:line`, gọi `read_file` nhảy thẳng `200–400` dòng quanh vị trí đó (**Direct Locus Jump**).
