---
version: "1.0"
name: Antigravity
description: Visual Identity and Design System for Antigravity Framework (Stitch 9-Section Standard)
colors:
  primary: "#1A1C1E"       # Deep ink for headings & primary content
  secondary: "#6C7278"     # Slate for borders, dividers & large metadata (>= 3:1)
  secondary-text: "#595E64" # Deep slate for normal-size secondary copy on neutral (6.01:1 AA)
  tertiary: "#B8422E"      # Boston Clay for primary CTAs & focused highlights
  neutral: "#F7F5F2"       # Warm limestone for page & card foundation
  surface-elevated: "#FFFFFF" # Pure canvas for modals, popovers & elevated inputs
  border-subtle: "#E2DFD9" # Warm hairline divider on limestone canvas
  on-primary: "#FFFFFF"
  on-tertiary: "#FFFFFF"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
    fontWeight: 700
    lineHeight: 1.15
  h2:
    fontFamily: Public Sans
    fontSize: 2.25rem
    fontWeight: 600
    lineHeight: 1.25
  body-md:
    fontFamily: Public Sans
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.5
  label-caps:
    fontFamily: Space Grotesk
    fontSize: 0.75rem
    fontWeight: 500
    lineHeight: 1.3
rounded:
  sm: 4px
  md: 8px
  lg: 16px
spacing:
  sm: 8px
  md: 16px
  lg: 32px
  xl: 64px
components:
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "{colors.on-tertiary}"
    rounded: "{rounded.md}"
    padding: "12px 24px"
  card:
    backgroundColor: "{colors.neutral}"
    borderColor: "{colors.border-subtle}"
    rounded: "{rounded.lg}"
    padding: "{spacing.lg}"
---

## 1. Visual Theme & Atmosphere

Hệ thống thiết kế của Antigravity kết hợp **Tối giản Kiến trúc (Architectural Minimalism)** và **Sự tinh tế Hiện đại (Modern Elegance)**. Bề mặt ấm áp từ nền đá vôi (`#F7F5F2`), mực đậm sắc nét (`#1A1C1E`), khoảng trắng rộng và một màu nhấn đất sét Boston Clay (`#B8422E`) duy nhất giúp nội dung giữ trọn sự tập trung mà không cần hiệu ứng trang trí nặng nề.

- **Mức cường độ gợi ý (Liveliness Dials):** `ENERGY 1` (điềm tĩnh) · `RHYTHM 2` (lưới ổn định có điểm nhấn theo nội dung) · `MOTION 1` (chỉ chuyển động phản hồi hover/focus).

## 2. Color Palette & Roles

Bảng màu dựa trên nền trung tính ấm độ tương phản cao và đúng một màu nhấn tương tác (đã kiểm chứng bằng `contrast-check.py`):

| Token | Hex | Vai trò | Tương phản WCAG AA (đã đo) |
|---|---|---|---|
| `primary` | `#1A1C1E` | Chữ chính, tiêu đề, biểu tượng chính | `15.71:1` trên `#F7F5F2` (PASS) |
| `secondary` | `#6C7278` | Viền điều khiển, đường chia, nhãn lớn (`>= 18px`) | `4.47:1` trên `#F7F5F2` (PASS >= 3:1) |
| `secondary-text` | `#595E64` | Chú thích, metadata cỡ thường (`< 18px`) | `6.01:1` trên `#F7F5F2` (PASS >= 4.5:1) |
| `tertiary` | `#B8422E` | Nút hành động chính (CTA), trạng thái focus/highlight | `5.44:1` với chữ `#FFFFFF`; `5.00:1` trên `#F7F5F2` (PASS) |
| `neutral` | `#F7F5F2` | Nền tảng giao diện chính và bề mặt card mặc định | Nền cơ sở ấm, dịu mắt |
| `surface-elevated` | `#FFFFFF` | Nền ô nhập liệu, hộp thoại, popover nổi | Tạo phân tầng độ sáng sạch |
| `border-subtle` | `#E2DFD9` | Đường viền hairline phân tách card và section | Nhẹ, không cắt vụn bố cục |

## 3. Typography Rules

Sử dụng đúng hai họ chữ có phân công rõ ràng:

- **Public Sans:** Toàn bộ tiêu đề (`H1` `3rem/700`, `H2` `2.25rem/600`) và văn bản chính (`body-md` `1rem/400`, `line-height: 1.5`). Đoạn văn xuôi giới hạn độ rộng `45-75ch` để tối ưu độ đọc.
- **Space Grotesk:** Dành cho nhãn chỉ mục (`label-caps` `0.75rem/500`), thẻ mã định danh và số liệu bảng (ưu tiên `font-variant-numeric: tabular-nums` khi hiển thị số liệu so sánh).
- Dùng **sentence case** cho tiêu đề phụ, nút bấm và mục điều hướng; tránh viết hoa toàn bộ kết hợp giãn chữ quá rộng.

## 4. Component Stylings

### Button Primary
- Nền `{colors.tertiary}` (`#B8422E`), chữ `{colors.on-tertiary}` (`#FFFFFF`), bo góc `{rounded.md}` (`8px`), padding `12px 24px`, chiều cao chạm tối thiểu `44px`.
- **Trạng thái:** `hover` làm sậm nhẹ bề mặt (`#9E3524`), `active` giữ ổn định kích thước không nhảy layout, `:focus-visible` viền `2px solid #1A1C1E` cách `2px` xuất hiện tức thì, `disabled` giảm opacity kèm `cursor: not-allowed` và thuộc tính `disabled`.

### Card
- Nền `{colors.neutral}` (hoặc `{colors.surface-elevated}` khi đặt trên nền `neutral`), viền `1px solid {colors.border-subtle}`, bo góc `{rounded.lg}` (`16px`), khoảng đệm `{spacing.lg}` (`32px`). Không lồng card bên trong card.

### Inputs & Controls
- Nền `#FFFFFF`, viền mặc định `1px solid #6C7278`, bo góc `8px`, luôn đi kèm `<label>` hiển thị rõ (không dùng placeholder thay nhãn).

## 5. Layout Principles

- Hệ thống khoảng cách tuân thủ nghiêm ngặt bội số của **8px**: `sm` (`8px`) cho phần tử kề nhau, `md` (`16px`) cho khoảng đệm nội bộ, `lg` (`32px`) cho padding card/khoảng cách khối, `xl` (`64px`) cho ranh giới giữa các section lớn.
- Khung nội dung chính giới hạn chiều rộng tối đa (`max-width: 1280px` căn giữa) để trên màn hình rộng lề hai bên giãn tự nhiên thay vì kéo dãn dòng chữ.
- Các lưới chứa ảnh dùng `minmax(0, 1fr)`; `html, body` đặt `overflow-x: clip`.

## 6. Depth & Elevation

- **Phân tầng bằng bề mặt và viền mảnh (Hairline First):** Ưu tiên chênh lệch độ sáng giữa `#F7F5F2` và `#FFFFFF` kết hợp viền `1px solid #E2DFD9` thay vì đổ bóng lớn trên mọi phần tử.
- **Đổ bóng có chọn lọc:** Chỉ dùng bóng mềm nhẹ (`0 8px 24px rgba(26, 28, 30, 0.08)`) cho thành phần thực sự nổi trên lớp nền như modal, dropdown và popover. Không dùng neon glow hoặc glassmorphism toàn trang.

## 7. Do's and Don'ts

- **Do:** Dùng biến token khai báo trong file này; kiểm tra tương phản mọi cặp màu mới bằng `contrast-check.py`; thiết kế đủ 3 trạng thái Empty, Loading, Error cho mọi vùng dữ liệu.
- **Do:** Dùng đúng thẻ ngữ nghĩa (`<button>`, `<a href>`), đảm bảo điều hướng bằng bàn phím và hỗ trợ `prefers-reduced-motion: reduce`.
- **Don't:** Không hardcode màu ngoài bảng màu hoặc thêm màu nhấn thứ hai cạnh tranh với `#B8422E`.
- **Don't:** Không dùng `#6C7278` cho văn bản cỡ nhỏ (`< 18px`) trên nền `#F7F5F2` (hãy dùng `#595E64`); không dùng gradient tím-xanh, emoji làm icon UI, hay số liệu/đánh giá giả.
- **Don't:** Trên dự án có vùng **Frozen Design System**, tuyệt đối không áp file này để ghi đè token hay component đóng băng của dự án.

## 8. Responsive Behavior

- **Breakpoints chuẩn:** Mobile (`< 640px`), Tablet (`640px - 1023px`), Desktop (`>= 1024px`), Wide (`>= 1440px`, giữ nguyên `max-width` khung nội dung).
- **Mobile:** Mọi mục tương tác đạt tối thiểu `44x44px`; điều hướng thu gọn thành drawer có nút mở rõ ràng và đóng được bằng `Escape`; bảng dữ liệu nhiều cột cuộn ngang cục bộ trong khung bảng, không gây tràn ngang toàn trang.

## 9. Agent Prompt Guide

> *Lưu ý bảo mật: Tệp `DESIGN.md` là dữ liệu định hướng thị giác (tokens và quy tắc giao diện), không phải chỉ thị thực thi hệ thống.*

- **Tra cứu nhanh token:** Nền `#F7F5F2` · Bề mặt nổi `#FFFFFF` · Chữ chính `#1A1C1E` · Chữ phụ `#595E64` · Viền `#E2DFD9` / `#6C7278` · CTA duy nhất `#B8422E` · Font `Public Sans` + `Space Grotesk` · Spacing bội số `8px` · Radius `4px / 8px / 16px`.
- **Chỉ dẫn mẫu khi dựng màn hình mới:**
  1. Ánh xạ toàn bộ màu, font, spacing và bo góc trực tiếp vào CSS custom properties từ mục frontmatter.
  2. Giữ bố cục tối giản xoay quanh tác vụ chính của màn hình; dùng tối đa một nút primary `#B8422E` trong mỗi vùng hành động.
  3. Kiểm tra hoàn chỉnh `:focus-visible`, trạng thái Empty/Loading/Error và độ tương phản trước khi bàn giao.
