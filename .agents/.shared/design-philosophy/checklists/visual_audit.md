# Visual & Accessibility Audit Checklist

> check_type: manual_and_script_audit
> priority: critical

Dùng checklist này cùng `scripts/contrast-check.py` (trong skill `anti-slop-design`) để kiểm định độ đọc, phân tầng bề mặt và tính tiết chế thị giác.

## 1. Contrast & WCAG AA (Bắt Buộc Đo Định Lượng)
- [ ] **Normal Text (`>= 4.5:1`):** Toàn bộ nội dung chính, nhãn phụ, placeholder quan trọng và văn bản trên nút đạt tối thiểu `4.5:1`.
- [ ] **Large Text & UI Boundaries (`>= 3.0:1`):** Tiêu đề lớn (`>= 18px`), viền ô nhập liệu, icon chức năng và vòng `:focus-visible` đạt tối thiểu `3.0:1`.
- [ ] **Text Over Media/Gradient:** Không đặt chữ trực tiếp trên vùng sáng/tối không đồng nhất nếu chưa có lớp nền đệm (scrim) đạt tương phản tại điểm xấu nhất.

## 2. Surface Hierarchy & Restraint
- [ ] **Token Discipline:** Không có mã màu hex/rgb hay `font-family` cứng nằm ngoài hệ token (`DESIGN.md` hoặc Frozen Design System).
- [ ] **Surface Layering:** Phân biệt nền trang, bề mặt card và hộp thoại bằng độ sáng hoặc viền hairline nhất quán; tránh nền `#000000` phẳng thiếu phân tầng ở dark mode.
- [ ] **No Slop Stacking:** Không phủ đồng loạt glassmorphism, neon glow, đổ bóng nặng hay gradient tím-xanh lên nhiều thành phần cùng lúc.

## 3. Typography & Layout Hygiene
- [ ] **Clear Scale:** Cấp bậc tiêu đề (`H1`, `H2`, body, caption) tách bạch rõ ràng, dòng văn xuôi giữ độ rộng dễ đọc (`45-75ch`).
- [ ] **No Horizontal Overflow:** Không cuộn ngang ngoài ý muốn ở mọi kích thước màn hình (`320px` đến `1920px`).
- [ ] **Honest Content & States:** Không có số liệu/avatar bịa; đủ trạng thái Empty, Loading, Error rõ ràng.
