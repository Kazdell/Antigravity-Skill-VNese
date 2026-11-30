---
name: code-index
description: >-
  Lập và cập nhật chỉ mục dự án đa service (0 tiến trình chạy nền): kết hợp bản
  đồ kiến trúc cố định (.agents/state/SERVICE_INDEX.md) với Semble CLI tự động
  cache/auto-update theo SHA-256 đường dẫn.
---

# /code-index — Multi-Service Index Map & Auto-Cached Semantic Search

Hệ thống chỉ mục 2 lớp (**0ms MCP chạy nền**) giúp Jarvis biết chính xác vị trí mọi service, endpoint, module và nhảy thẳng tới `file:line`.

---

## 1. Index Nằm Ở Đâu & Cơ Chế Tự Cập Nhật

Dự án sử dụng **2 vị trí chuẩn cố định** (không xả rác vào Git repo):

1. **Bản đồ Kiến trúc Cố định (`.agents/state/SERVICE_INDEX.md`)**:
   - Đặt cố định tại `<workspace_root>/.agents/state/SERVICE_INDEX.md`.
   - Lưu danh mục các service/sub-repos, danh sách feature modules (`XxxApi`), REST base paths (`@RequestMapping`), và Frontend routes chính.
   - **Khi nào đọc**: Jarvis kiểm tra `Test-Path .agents/state/SERVICE_INDEX.md` ngay đầu tác vụ lớn để nắm toàn cảnh các service chỉ trong 1 lần `read_file`.

2. **Semantic Vector Index Tự Động Của `semble.exe`**:
   - Trên Windows, `semble` tự băm SHA-256 đường dẫn tuyệt đối của thư mục và lưu tại:
     `%LOCALAPPDATA%\semble\Cache\<sha256_path>\index`
   - **Tự động Update 100%**: Mỗi khi gọi `semble search`, nó tự đối chiếu `mtime` và danh sách file thực tế với `metadata.json`. Nếu có file mới/sửa/xóa, nó **tự động rebuild & lưu lại index mới**; nếu không đổi, nó đọc thẳng từ đĩa trong vài ms.
   - **Mẹo tốc độ cho Multi-Repo (như `D:\QLKHDT`)**: Luôn truyền đường dẫn **từng sub-repo cụ thể** (VD: `D:\QLKHDT\qlkhdt` hoặc `D:\QLKHDT\qlkhdt-fe`) thay vì cả thư mục mẹ khổng lồ, để khi sửa FE thì cache index của BE vẫn còn nguyên hiệu lực.

---

## 2. Chế Độ Chạy Khi User Gọi `/code-index` Hoặc `/code-index update`

Thực hiện gộp song song trong 1–2 lượt:
1. **Quét nhanh khung sườn các Service/Repo**:
   - Liệt kê các sub-repos, trích xuất nhanh danh sách feature packages, `@RestController` / `@RequestMapping`, public `*Api.java` interfaces và `*.routes.ts` (giới hạn output gọn gàng).
2. **Ghi / Cập nhật `.agents/state/SERVICE_INDEX.md`** (`Overwrite: true`, kèm timestamp cập nhật gần nhất + Git HEAD ngắn của từng repo để biết khi nào index cũ).
3. **Warm-up Cache `semble` cho từng Service chính**:
   ```powershell
   semble search "api controller entry" <subrepo_path> -k 3 --content code
   ```

---

## 3. Cú Pháp Chuẩn Khi Tra Cứu Mã Nguồn Hàng Ngày

```powershell
# 1. Tìm code theo ngữ nghĩa / nghiệp vụ (mặc định top 5, tự động dùng/cập nhật cache):
semble search "<mô tả nghiệp vụ / tên API / logic>" <target_repo_path> -k 5 --content code

# 2. Tìm cả trong tài liệu (.md) và cấu hình (.yml/.json):
semble search "<từ khóa cấu hình / quy ước>" <target_repo_path> -k 5 --content all

# 3. Tìm các đoạn code tương tự hoặc liên quan quanh 1 tọa độ đã biết:
semble find-related <relative_file_path> <line_number> <target_repo_path> -k 5
```
Sau khi có tọa độ `file` + `line` từ `semble`, dùng `read_file` nhảy thẳng vào cửa sổ `200–400` dòng quanh vị trí đó (`Direct Locus Jump`).
