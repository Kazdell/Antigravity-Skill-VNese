---
name: repomix-pack
description: >-
  Đóng gói mã nguồn có chọn lọc bằng Repomix qua PowerShell để tạo file ngữ cảnh
  gọn, sạch secret dùng riêng cho Gemini Web App hoặc LLM ngoài. CHỈ kích hoạt
  khi người dùng yêu cầu đóng gói/xuất code gửi lên Gemini Web hoặc LLM ngoài;
  CẤM dùng thay cho code-index, Mem0 v2 hoặc Direct Locus Jump trong IDE.
---

# /repomix-pack — Đóng Gói Ngữ Cảnh Cho Gemini Web App (`pwsh` + Repomix)

Công cụ cầu nối một chiều đưa ngữ cảnh mã nguồn từ máy cục bộ lên **Gemini Web App** (`arch-planner`, `qa-checker`, `api-helper`, `bug-hunter`, `ui-designer`, `java-tutor`) mà không làm loãng ngữ cảnh hay lộ secret.

---

## 1. Rào Chắn Phạm Vi (Ưu Tiên Cao Nhất)

1. **CẤM dùng trong luồng đọc code của Antigravity IDE:** Khi làm việc trực tiếp trong IDE, bắt buộc dùng `/code-index` (`Mem0 v2` / `Semble`) và `read_file` theo `Direct Locus Jump`. Tuyệt đối không dùng Repomix để thay thế việc đọc file cục bộ.
2. **Chống phình ngữ cảnh (Targeted `--include` First):** Không đóng gói mù toàn bộ repo lớn nếu tác vụ chỉ chạm 1–2 phân hệ. Luôn khoanh hẹp `--include` hoặc thư mục con mục tiêu trước khi chạy.
3. **Không xả rác vào Git Repo:** Mặc định xuất file kết quả vào thư mục `scratch/` của phiên (hoặc đường dẫn ngoài repo do người dùng chỉ định). Nếu xuất trong workspace, không tự ý `git add`.
4. **Giữ nguyên kiểm tra Secret:** Không truyền cờ bỏ qua cơ chế kiểm tra secret mặc định của Repomix nếu chưa có xác nhận tường minh từ người dùng.

---

## 2. Chọn Đúng Profile Đóng Gói

| Profile | Cờ Repomix khuyến nghị | Dùng cho Gemini Skill nào |
|---|---|---|
| **A. Kiến trúc & Hợp đồng (Nén AST)** | `--compress --style xml` *(giữ chữ ký hàm, DTO, interface, type; cắt thân hàm chi tiết)* | `arch-planner`, `api-helper`, `reframe` |
| **B. Review & Debug logic sâu** | `--style xml` *(không dùng `--compress` trên các file lõi cần soi từng dòng; khoanh `--include` hẹp)* | `qa-checker`, `bug-hunter`, `java-tutor` (`code-lab`), `ui-designer` |
| **C. Khảo sát kích thước trước** | `--token-count-tree` | Kiểm tra nhanh thư mục nào nặng token trước khi chọn `--include` |

---

## 3. Quy Trình Thực Thi Bằng PowerShell (`pwsh`)

### Bước 1: Xác định phạm vi & đường dẫn xuất
- Chốt thư mục nguồn mục tiêu (`<target-dir>`) và danh sách `--include` (VD: `"backend/src/main/java/com/app/orders/**,frontend/src/app/orders/**"`).
- Đặt file đích ở `scratch/repomix-<tên-gọn>.xml` (hoặc `.md` nếu người dùng muốn đọc trực tiếp).

### Bước 2: Chạy 1 lệnh PowerShell duy nhất (tự fallback `npx` nếu `repomix` chưa nằm trong `PATH`)
- **Profile A (Nén AST cho kiến trúc/API):**
```powershell
$cmd = if (Get-Command repomix -EA 0) { "repomix" } else { "npx" }
$pre = if ($cmd -eq "npx") { @("-y", "repomix") } else { @() }
$out = "<scratch-dir>\repomix-pack.xml"
& $cmd @pre "<target-dir>" --include "<glob1>,<glob2>" --compress --style xml --output $out 2>&1 | Select-Object -Last 40
```

- **Profile B (Giữ nguyên thân hàm cho review/debug hẹp):**
```powershell
$cmd = if (Get-Command repomix -EA 0) { "repomix" } else { "npx" }
$pre = if ($cmd -eq "npx") { @("-y", "repomix") } else { @() }
$out = "<scratch-dir>\repomix-review.xml"
& $cmd @pre "<target-dir>" --include "<glob1>,<glob2>" --style xml --output $out 2>&1 | Select-Object -Last 40
```

### Bước 3: Kiểm tra kết quả & Bàn giao
1. Nếu Repomix báo cảnh báo phát hiện **secret / credential** (`suspicious files`), **DỪNG** — thông báo ngay file bị gắn cờ, tuyệt đối không đưa file chứa secret lên Web chat.
2. Trả lại người dùng:
   - Link `file://` tới tệp `.xml`/`.md` vừa tạo để kéo thẳng vào Gemini Web App.
   - Thống kê thực tế từ output Repomix (tổng số file, tổng số token).
   - Gợi ý đúng Gemini Skill tương ứng (`arch-planner`, `qa-checker`, `api-helper`, `bug-hunter`, `ui-designer`, `java-tutor`).

---

## 4. Tự Kiểm Cuối
- [ ] Tác vụ thực sự phục vụ gửi ngữ cảnh ra Gemini Web / LLM ngoài (không phải đọc code trong IDE)?
- [ ] Đã khoanh vùng `--include` gọn vừa đủ ngữ cảnh và xuất file sạch vào `scratch/`?
- [ ] Đã xác minh output Repomix không cảnh báo rò rỉ secret?
