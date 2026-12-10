# React / Tailwind v4 & Web Interface Guidelines Checklist

> Nạp **on-demand** khi chạy `/frontend-engineering audit` hoặc refactor sâu hiệu năng/A11y Frontend.

## 1. Web Interface Guidelines (16 Hạng Mục Kiểm Định)

| # | Hạng mục | Tiêu chuẩn bắt buộc (`FAIL` / `WARN`) |
|---|---|---|
| 1 | **Semantic HTML** | Hành động dùng `<button type="button">`, điều hướng dùng `<a href>`/`<Link>`; cấm `<div onClick>`. |
| 2 | **ARIA & Live Region** | Nút chỉ có icon bắt buộc `aria-label` + icon `aria-hidden="true"`; cập nhật bất đồng bộ dùng `aria-live="polite"`. |
| 3 | **Focus States** | Bắt buộc `:focus-visible` rõ (`>= 3:1`); cấm `outline-none` không có ring thay thế; sticky header không che focus (`scroll-margin-top`). |
| 4 | **Keyboard & Trap** | Điều hướng `Tab`/`Shift+Tab`/`Enter`/`Space`; đóng modal/drawer/popover bằng `Escape` và trả focus về nút kích hoạt. |
| 5 | **Forms & Input** | Có `<label htmlFor>`, `name`, `autocomplete`, `inputMode` đúng; **cấm chặn `paste`**; `spellCheck={false}` cho email/code/ID. |
| 6 | **Submit & Errors** | Khóa double-submit khi pending; lỗi hiển thị inline, nêu cách sửa cụ thể, tự focus vào trường lỗi đầu tiên; cảnh báo khi rời trang có thay đổi chưa lưu. |
| 7 | **Animation & Motion** | Chỉ animate `transform`/`opacity`; cấm `transition: all`; tôn trọng `prefers-reduced-motion: reduce`; chuyển động kéo-thả có thể ngắt giữa chừng. |
| 8 | **Typography** | `tabular-nums` cho cột số/giá/đồng hồ; `text-wrap: balance` cho heading; `min-w-0` trên flex child để `truncate` hoạt động; độ dài dòng đọc `< 75ch`. |
| 9 | **Images & Media (CLS)** | Mọi `<img>`/`<video>`/`<iframe>` có `width`/`height` hoặc `aspect-ratio`; hero image dùng `fetchpriority="high"` (không `loading="lazy"`). |
| 10 | **Layout & Safe Area** | `overflow-x: clip` (cấm `100vw`); tôn trọng `env(safe-area-inset-*)` trên mobile; kiểm ở 4 độ rộng `1440 / 1024 / 768 / 390`. |
| 11 | **Dark Mode & Surfaces** | Đặt `color-scheme: light dark` trên `<html>`; nền dark có phân lớp sắc độ rõ, không mất viền/tương phản. |
| 12 | **URL & Stateful UI** | Filter, tab, sort, phân trang đồng bộ lên URL query (`searchParams`/`nuqs`) để reload và chia sẻ link giữ đúng trạng thái. |
| 13 | **Large Lists** | Danh sách `> 50` dòng dùng virtualization (`@tanstack/react-virtual`) hoặc `content-visibility: auto`; không đọc layout (`getBoundingClientRect`) trong render loop. |
| 14 | **Links & Security** | Link mở tab mới `target="_blank"` luôn kèm `rel="noopener noreferrer"`; cấm `dangerouslySetInnerHTML`/`innerHTML` không sanitize. |
| 15 | **States & Truthfulness** | Đủ 3 trạng thái `Empty` (lý do + 1 CTA), `Loading` (skeleton khớp khung), `Error` (nguyên nhân + nút thử lại). |
| 16 | **Zoom & Contrast** | Chịu được zoom `200%` không mất chữ/vỡ layout; tương phản đạt WCAG AA (`4.5:1` text thường, `3.0:1` text lớn & control). |

## 2. React & Next.js Anti-Pattern -> Fix Nhanh

| Anti-Pattern | Fix Chuẩn |
|---|---|
| `await a(); await b();` (độc lập) | `const [resA, resB] = await Promise.all([a(), b()]);` |
| `import { Search } from 'lucide-react'` kéo barrel lớn trong bundler cũ | Direct import hoặc xác nhận `optimizePackageImports` đã bật |
| `useEffect(() => setFullName(a + b), [a, b])` | Tính thẳng `const fullName = `${a} ${b}`;` trong render |
| `<Table rows={items} />` render inline `function Row()` bên trong | Tách `Row` ra ngoài phạm vi render để không unmount mỗi lần state đổi |
| `{items.length && <List />}` | `{items.length > 0 ? <List /> : <EmptyState />}` |
| `array.sort(...)` mutate state/prop | `array.toSorted(...)` hoặc `[...array].sort(...)` |
| Props truyền nguyên bản ghi DB vào `'use client'` | Chỉ serialize đúng DTO field cần hiển thị |
| `isSmall`, `isPrimary`, `isOutline`, `isDanger` lộn xộn | CVA `variant: 'primary' | 'outline' | 'danger'`, `size: 'sm' | 'md' | 'lg'` |

## 3. Quy Trình Audit React Có Bằng Chứng (Read-Only -> Plan)
- **Recon & Scan**: Chạy `npx react-doctor@latest` (nếu có quyền chạy CLI) + đọc trực tiếp các file trọng yếu; không báo cáo bất kỳ dòng nào chưa xác minh tại `file:line`.
- **Phân hạng theo Đòn bẩy (`impact / effort`) — không chép nguyên severity máy móc**:
  - `HIGH`: Gây bug thực tế hoặc làm chậm mọi phiên dùng (stale closure/thiếu dep, `dangerouslySetInnerHTML` chưa sanitize, Provider value không ổn định re-render cả cây, allocation trên đường gõ phím, control chính thiếu accessible name).
  - `MEDIUM`: Lãng phí/lỗi có phạm vi hẹp (re-render thừa ở nhánh ấm, thiếu key ổn định, `useEffect` đáng lẽ là event handler, thiếu a11y ở UI phụ).
  - `LOW`: Vệ sinh mã (dead code, lặp logic nhỏ, memoize trên nhánh lạnh).
- **Kỷ luật sửa chuẩn**: Không tự bịa pattern/abstraction mới — luôn bám đúng exemplar có sẵn trong repo; tách riêng mục **Missed Opportunities** (Error Boundary, `<Suspense>`, optimistic UI, tách Context) vì đó là năng lực bổ sung, không phải lỗi.
- **Verify sau khi sửa**: Chạy lại `npx react-doctor@latest --scope changed` + kiểm tra trực quan trên React DevTools Profiler nếu liên quan re-render/timing.
