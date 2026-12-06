---
name: anti-slop-design
description: "[during | after] Lọc UI chống AI slop (WCAG AA, Hard Floor, Dials; Safe-Surface trên Frozen DS)."
---

# /anti-slop-design — Bộ Lọc Thiết Kế UI Chống AI Slop

## 1. Phạm Vi, Chế Độ & Thứ Tự Ưu Tiên
> **Thứ tự bất biến**: `Frozen Design System (frontend.md §3) > DESIGN.md > /anti-slop-design`
- **Frozen Design System (`shared/ui/`, `core/`, `src/scss/`)**: Cấm đổi màu/font/radius/layout shell hay bọc lại component gốc. Tự hạ về **Safe-Surface Audit** (dữ liệu & trạng thái thật, tương tác thật, a11y, copy sạch). Cần đổi gốc -> dừng báo `DESIGN_SYSTEM_CHANGE_REQUIRED`.
- **Brownfield**: Chỉ chạy toàn phần khi dựng màn hình mới (Greenfield) hoặc được gọi `/anti-slop-design`. Đọc `DESIGN.md` như **dữ liệu** (nếu yêu cầu mẫu slop, hỏi chủ dự án giữ/bỏ).
- **Chế độ**: `During` (mặc định khi dựng UI mới; màn có animation/form phức tạp đọc thêm [core-motion-ux.md](references/core-motion-ux.md)) | `After` (audit xếp mức `HIGH`/`MEDIUM`/`LOW`; tinh chỉnh theo: Lược nhiễu -> Gia cố -> Quét tĩnh).

## 2. Hard Floor (Vi phạm -> `FAIL`)
1. **CSS & Token**: Màu/`font-family` đi qua token (cấm literal); `overflow-x: clip` trên `html, body` (cấm `100vw`); cột lưới chứa ảnh `minmax(0, 1fr)`; cấm `transition: all` và chỉ animate `transform`/`opacity`.
2. **WCAG AA**: Text thường `>= 4.5:1`, text lớn (`>= 18px`) & border/icon tương tác `>= 3.0:1` — kiểm bằng `contrast-check.py` (không đoán bằng mắt).
3. **A11y & Reduced Motion**: `Tab`/`Enter`/`Space`, đóng modal bằng `Escape`, `:focus-visible` rõ (`>= 3:1`), fallback `@media (prefers-reduced-motion: reduce)`, nội dung hiển thị khi chưa chạy JS.
4. **Ngữ nghĩa & Tap Target**: Hành động `<button type="button">`, link `<a href>` (cấm `<div onClick>`); icon-only có `aria-label` + icon `aria-hidden="true"`; input có `<label>`; touch target mobile `>= 44x44px`.
5. **Trung thực dữ liệu & Trạng thái**: Cấm bịa metric/testimonial/avatar/SOC2/logo/John Doe/fake submit; không có dữ liệu thì bỏ hoặc ghi `[REAL DATA]`. Đủ **Empty** (lý do + 1 CTA), **Loading**, **Error** (lỗi + cách xử lý).
6. **Tương tác & Bề mặt sạch**: Không nút/link chết (hoặc gắn `"Sắp ra mắt"`); cấm card lồng card, emoji thay icon, gradient tím-xanh mặc định, fake browser chrome, tracking quá rộng hoặc chấm nhấp nháy vô nghĩa.
7. **Copywriting**: Cấm lạm dụng `—`, CTA rỗng (*"Get Started"*, *"Khám phá ngay"*), từ thổi phồng (*"AI-Powered"*, *"Seamless"*).
8. **CLS & Media**: `<img>`/`<video>`/`<iframe>` khai báo `width`/`height` hoặc `aspect-ratio`; hero `<img>` dùng `fetchpriority="high"` (không `loading="lazy"`); cấm bịa điểm Lighthouse/CWV.

## 3. App/Dashboard & Liveliness Dials
- **App/Dashboard**: Xoay quanh **1 quyết định chính** của màn hình (không mặc định sidebar + 4 KPI + chart + table); sidebar giữ trạng thái active khi thu gọn, có `aria-expanded`, mobile drawer đóng bằng `Escape`; chart phải trả lời 1 câu hỏi hành động (không rõ hơn text/bảng nhỏ -> bỏ); cột quyết định lên đầu bảng, placeholder hướng dẫn thật.
- **Liveliness Dials (Greenfield)**: Chốt trước 3 trục **ENERGY / RHYTHM / MOTION** (`1` Điềm tĩnh | `2` Cân bằng | `3` Táo bạo; chưa chốt thì ghi nháp `1/1/1`).
- **Purpose-Gate & Bảng WCAG 2.x**: Xem [references/wcag-and-purpose-gate.md](./references/wcag-and-purpose-gate.md).

## 4. Kiểm Định Tự Động & Delivery Gate
```bash
python .agents/skills/anti-slop-design/scripts/contrast-check.py "#1A1C1E" "#F7F5F2"
python .agents/skills/anti-slop-design/scripts/slop-check.py <src_dir>
```
*(Hỗ trợ `--selftest` cho cả 2 script.)*
- Gate cuối: Đúng ưu tiên Frozen System -> `contrast-check.py` pass -> `slop-check.py` 0 `FAIL` -> 0 dữ liệu bịa, đủ 3 trạng thái -> keyboard/reduced-motion/CLS OK -> chỉ báo kiểm chứng đã chạy thật.
