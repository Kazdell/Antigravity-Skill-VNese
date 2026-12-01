# Tuyên Ngôn Thiết Kế (Design Manifesto)

> *"Giao diện không phải lớp trang trí phủ lên sản phẩm; mỗi quyết định thị giác phải phục vụ cấu trúc, sự rõ ràng và trải nghiệm sử dụng thật."*

Tài liệu này quy định những **Nguyên tắc Cốt lõi (Core Principles)** giúp giao diện đạt chuẩn tinh gọn, có chủ đích và dễ tiếp cận, đồng thời tôn trọng tuyệt đối thứ tự ưu tiên **Frozen Design System > `DESIGN.md` > `/anti-slop-design`**.

---

## I. Ba Triết Lý Cốt Lõi

### 1. Hệ Thống & Kỷ Luật Token (System First)
- Không thiết kế từng màn hình rời rạc và không hardcode mã màu/font rải rác.
- Dự án đã có vùng Design System đóng băng (`frontend.md` §3.1) bắt buộc tuân thủ hệ hiện hữu; dự án mới định nghĩa và khóa token trong `DESIGN.md`.
- Sự nhất quán có chủ đích luôn quan trọng hơn việc nhồi nhét hiệu ứng bắt mắt.

### 2. Sự Chủ Đích (Intentionality)
- Mọi thành phần, màu sắc, khoảng trống và chuyển động đều phải giải thích được lý do tồn tại trong một câu.
- Không dùng dữ liệu bịa đặt trông như thật (số liệu ảo, đánh giá giả, tên mẫu `John Doe`), không dùng emoji làm icon UI, không giữ nút hoặc liên kết chết.
- Chuyển động chỉ dùng để dẫn hướng sự chú ý hoặc phản hồi thao tác (150-250ms, chỉ animate `transform`/`opacity`), không chạy vòng lặp vô nghĩa và luôn tôn trọng `prefers-reduced-motion: reduce`.

### 3. Tiết Chế & Rõ Ràng (Restraint & Structural Clarity)
- **Phân cấp thị giác (Hierarchy):** Dùng tỷ lệ chữ, độ đậm và khoảng trắng để dẫn mắt thay vì đóng khung mọi thứ bằng viền dày hay đổ bóng nặng.
- **Bảng màu tiết chế:** Giới hạn 2-3 màu trung tính/cốt lõi và 1 màu nhấn duy nhất đặt đúng điểm tương tác chính.
- **Tiếp cận toàn diện (Accessibility First):** Mọi văn bản và thành phần tương tác phải đạt chuẩn tương phản WCAG AA (`4.5:1` cho chữ thường, `3.0:1` cho chữ lớn và viền/biểu tượng điều khiển) và vận hành trọn vẹn bằng bàn phím.

---

## II. Ba Bài Kiểm Tra Chất Lượng

### 1. Bài Test Tương Phản & Bề Mặt (Contrast & Surface)
- [ ] Mọi cặp chữ/nền đã kiểm định định lượng bằng `contrast-check.py` (không ước lượng bằng mắt).
- [ ] Dark mode (nếu có) dùng các tầng bề mặt xám có sắc độ rõ ràng, không phải nền đen đặc thiếu phân lớp, và giữ nguyên độ đọc ở mọi thành phần.
- [ ] Không lạm dụng glassmorphism, neon glow hay gradient tím-xanh mặc định; nếu dùng làm điểm nhấn có lý do rõ ràng, giới hạn tối đa 1-2 phần tử.

### 2. Bài Test Tương Tác & Xúc Giác (Interaction & Tactile)
- [ ] Mọi thành phần tương tác dùng đúng thẻ ngữ nghĩa (`<button>`, `<a href>`), có đủ trạng thái `hover`, `active`, `disabled` và `:focus-visible` rõ nét (`>= 3:1`).
- [ ] Vùng chạm mobile tối thiểu `44x44px`, không tràn ngang (`overflow-x: clip`).
- [ ] Mọi màn hình dữ liệu có đủ 3 trạng thái **Empty** (nêu lý do + hành động tiếp), **Loading** và **Error** (nêu nguyên nhân + cách khắc phục).

### 3. Bài Test Cấu Trúc Nội Dung (Content-Driven Composition)
- [ ] Bố cục được xây quanh nhiệm vụ chính của người dùng, không rập khuôn template (Hero + 3 thẻ đều nhau + Bento Grid + Marquee + Count-up).
- [ ] Chọn bộ font phù hợp bản sắc sản phẩm theo `DESIGN.md`, không sử dụng font hay bộ icon theo thói quen máy móc.

---

## III. Quy Trình Thực Hiện Chuẩn

1. **Xác định ranh giới:** Kiểm tra dự án có Frozen Design System hay `DESIGN.md` tại gốc trước khi viết dòng CSS đầu tiên.
2. **Dựng cấu trúc theo nội dung:** Sắp xếp thứ tự khối và thông tin theo quyết định mà người dùng cần thực hiện.
3. **Hoàn thiện trạng thái thật:** Xây đủ Empty, Loading, Error, bàn phím và responsive cho mọi breakpoint.
4. **Nghiệm thu:** Chạy kiểm tra tương phản (`contrast-check.py`) và đối chiếu Delivery Gate của `/anti-slop-design`.
