---
trigger: glob
glob: "**/*.{ts,tsx,js,jsx,html,vue,svelte,scss,css}"
---

# FRONTEND.MD — Frontend Clean Code & Zero-Waste Rules

## 1. ZERO-WASTE NAVIGATION & VERIFICATION
1. **Scoped Component Discovery**:
   - **CẤM** đọc các file cấu hình định tuyến tổng (`*.routes.*`, `router.*`) hoặc quét đệ quy vào `node_modules`, `dist`, `build`, `.next`, `.angular`.
   - Khi sửa màn hình/component cụ thể, dùng `Select-String` tìm theo mã màn hình, selector, hoặc i18n key trong thư mục nguồn (`src/`) rồi gọi `read_file` trực tiếp vào các file của component đó.
2. **No Unsolicited Build / Typecheck**:
   - **CẤM** tự ý chạy lệnh build/typecheck (`npx.cmd tsc`, `npm run build`, `ng build`, `next build`) sau khi sửa file Frontend khi dev server / live watcher đang chạy, trừ khi người dùng yêu cầu tường minh.

## 2. ZERO DEFENSIVE REDUNDANCY, DATA-ACCESS & SHARED UTILITIES (DRY)
1. **Data-Access Abstraction & Anti Double-Toast**:
   - Tách biệt rõ tầng gọi dữ liệu theo luồng `Component -> Facade -> Abstract Api -> MockApi | HttpApi`; chọn cài đặt Mock/Http tại **duy nhất 1 file provider** (Component cấm inject trực tiếp `HttpClient`/`XxxApi`; code ngoài `mock/` cấm import từ `mock/`).
   - Khi ứng dụng có Global HTTP Exception Interceptor tự động hiện toast lỗi, mọi request cần tự bắt mã lỗi để xử lý inline phải gắn cờ tắt toast mặc định (VD: `silentHttpErrors`) để **chống double-toast**.
   - **Single Validation Point**: Thực hiện validate dữ liệu tập trung **1 lần duy nhất** tại hàm `validate()` / `onSubmit()` dùng chung trước khi gửi request; cấm rải check điều kiện trùng lặp ở nhiều sự kiện UI trung gian.
2. **Reuse Shared User / Permission & Format Helpers**:
   - Bắt buộc tái sử dụng các hàm utility kiểm tra người dùng hiện tại, quyền thao tác (`canEdit`, `canApprove`, actor check), định dạng ngày tháng/tiền tệ và xử lý tải file sẵn có trong bộ `shared/utils` hoặc `core` của dự án.
   - **CẤM** nhân bản logic parse token/user info hoặc viết lại hàm kiểm tra quyền cục bộ trong từng component.
3. **Clean Reactive State & Resource Cleanup**:
   - Làm phẳng logic xử lý dữ liệu và tránh lồng ghép `if-else` / ternary nhiều tầng trong cả code logic lẫn template.
   - Quản lý vòng đời bất đồng bộ an toàn (hủy subscription/listener/timer khi component unmount; tránh lồng callback/subscribe nhiều cấp).

## 3. FROZEN DESIGN SYSTEM, SURGICAL EDITS & HYGIENE
1. **Frozen Design System & Token Discipline**:
   - **Thứ tự ưu tiên thiết kế bất biến**: `Frozen Design System (vùng đóng băng của dự án) > DESIGN.md (tại project root) > /anti-slop-design Filter`.
   - Tuyệt đối không tự sửa/thêm component trong vùng Design System đóng băng (`shared/ui/`, `core/`, `src/scss/` gốc); nếu bắt buộc phải đổi thì dừng sửa vùng đó và báo `DESIGN_SYSTEM_CHANGE_REQUIRED`.
   - Trên dự án có vùng Design System đóng băng, `/design-md` chỉ được chạy chế độ `extract` (đọc-chỉ để tài liệu hóa token sẵn có) và `/anti-slop-design` tự hạ về chế độ **Safe-Surface Audit** (chỉ kiểm tra dữ liệu trung thực, trạng thái Empty/Loading/Error, tương tác thật, accessibility và copywriting mà không đổi token/component gốc).
   - Cấm hardcode mã màu (hex/rgb) trong CSS/SCSS/Tailwind — luôn dùng design token (`var(--*)` / SCSS variables) và đặt class có tiền tố riêng tránh đụng utility class toàn cục.
2. **Minimal Diff, Formatter Safety & Unused Imports (`CRLF` Safe)**:
   - Dùng `edit_file` chỉ sửa đúng block UI/logic mục tiêu; không tự ý format lại toàn bộ file template, **cấm chạy formatter `--write`** trùm lên thư mục nền (`core/`, `layout/`).
   - Luôn tự dọn sạch import và biến thừa trong phần mình sửa (đặc biệt khi linter dự án tắt rule `noUnusedImports`).
3. **i18n & Constants Consistency**:
   - Không hardcode chuỗi thông báo/nhãn giao diện nếu dự án đang dùng i18n; tái sử dụng các hằng số trạng thái/enum dùng chung giữa các màn hình cùng nghiệp vụ.
4. **Motion, Micro-UX & Slop Gate (Core)**:
   - Entrance dùng `ease-out` (`cubic-bezier(0.32, 0.72, 0, 1)`, tránh `ease-in`), form hỗ trợ `Enter` và không chặn `paste`, cột số dùng `tabular-nums`, đóng modal trả focus về nút mở; khi làm animation/form phức tạp đọc thêm `.agents/skills/anti-slop-design/references/core-motion-ux.md`.
   - Sau khi sửa cụm file HTML/CSS/Component bằng `edit_file` / `write_file` (Greenfield hoặc màn hình không nằm trong vùng đóng băng), chạy `python .agents/skills/anti-slop-design/scripts/slop-check.py <src_dir>` 1 lần qua `run_command` trước khi bàn giao.
