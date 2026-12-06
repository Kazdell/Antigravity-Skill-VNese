---
trigger: glob
glob: "**/*.{ts,tsx,js,jsx,html,vue,svelte,scss,css}"
---

# FRONTEND RULES

1. **Zero-Waste Navigation & Build**:
   - Cấm đọc `*.routes.*`/`router.*` hay quét đệ quy `node_modules|dist|build|.next|.angular`. Định vị bằng `Select-String` (mã màn hình/selector/i18n key trong `src/`) rồi `read_file` trực tiếp.
   - Cấm tự chạy `tsc`/`npm run build`/`ng build`/`next build` khi dev server / live watcher đang chạy (trừ khi User yêu cầu).
2. **Data-Access, Shared Utils & State**:
   - Luồng `Component -> Facade -> Abstract Api -> MockApi | HttpApi`; chọn Mock/Http tại **1 file provider duy nhất** (Component cấm inject `HttpClient`/`XxxApi`; ngoài `mock/` cấm import từ `mock/`).
   - Request tự xử lý lỗi inline phải gắn cờ tắt toast toàn cục (VD: `silentHttpErrors`) để chống double-toast. Validate tập trung 1 lần tại `validate()`/`onSubmit()`.
   - Tái sử dụng helpers kiểm tra user/quyền (`canEdit`, `canApprove`), format ngày/tiền, tải file từ `shared/utils` / `core` (cấm nhân bản parse token/check quyền cục bộ).
   - Làm phẳng `if-else`/ternary trong code & template; hủy subscription bằng `takeUntilDestroyed` / `DestroyRef` / `async` pipe (tránh nested `subscribe()`, dùng `switchMap`/`forkJoin`/`finalize`); dùng `ngx-translate` / message keys khi dự án bật i18n.
3. **Frozen Design System, Surgical Edits & Slop Gate**:
   - Thứ tự thiết kế: `Frozen Design System > DESIGN.md > /anti-slop-design`. Cấm sửa/thêm trong `shared/ui/`, `core/`, `src/scss/` gốc (nếu buộc đổi -> dừng báo `DESIGN_SYSTEM_CHANGE_REQUIRED`). Khi có vùng đóng băng, `/design-md` chỉ chạy `extract` và `/anti-slop-design` tự hạ về **Safe-Surface Audit**.
   - Cấm hardcode hex/rgb (dùng `var(--*)`/SCSS token), đặt prefix class riêng. Sửa gọn bằng `edit_file`; cấm formatter `--write` lên `core/`/`layout/`; tự dọn import/biến thừa; dùng i18n & hằng số trạng thái chung.
   - Motion/UX: entrance `ease-out` (`cubic-bezier(0.32, 0.72, 0, 1)`), form hỗ trợ `Enter` & không chặn `paste`, cột số dùng `tabular-nums`, đóng modal trả focus; animation/form phức tạp đọc `.agents/skills/anti-slop-design/references/core-motion-ux.md`. Khi sửa cụm UI ngoài vùng đóng băng, chạy `python .agents/skills/anti-slop-design/scripts/slop-check.py <src_dir>` 1 lần cuối.
