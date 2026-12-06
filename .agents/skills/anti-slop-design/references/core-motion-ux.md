# Core Motion Physics & Micro-UX Craft

> Tệp tham chiếu nạp **on-demand** khi màn hình có animation, form nhập liệu, modal/drawer hoặc bảng số liệu. Luôn tuân thủ thứ tự ưu tiên: `Frozen Design System > DESIGN.md > tài liệu này`.

---

## 1. Motion Physics Core (Từ `emilkowalski/skills`)

1. **Chọn đúng đường cong Easing:**
   - Mọi phần tử **xuất hiện / mở ra (enter / reveal)** phải dùng **`ease-out`** để phản hồi ngay từ khung hình đầu tiên. Khuyến nghị curve chuẩn: `cubic-bezier(0.32, 0.72, 0, 1)`.
   - **Cấm** dùng `ease-in` hoặc `ease` mặc định cho UI entrance (gây cảm giác ì và chậm trễ giả tạo).
2. **Trần thời lượng (Duration Ceiling):**
   - Micro-interaction, tooltip, dropdown, hover/tab: `<= 200ms–300ms`.
   - Drawer, sheet, modal lớn: tối đa `400ms–500ms`.
3. **Frequency Guard (Kiểm soát tần suất thao tác):**
   - Các nút/menu được người dùng bấm lặp lại hàng chục đến hàng trăm lần mỗi ngày hoặc kích hoạt bằng phím tắt: **không gắn animation thừa**, ưu tiên phản hồi tức thì.
4. **Interruptibility (Khả năng ngắt chuyển động):**
   - Với thao tác kéo-thả (drag/swipe) hoặc chuyển trạng thái có thể bị người dùng đổi hướng giữa chừng, dùng spring physics (`bounce` nhẹ `0.1–0.3`) thay vì CSS keyframe cứng.
   - Chỉ animate `transform` và `opacity` (compositor-friendly).

---

## 2. Micro-UX & Browser Craft (Từ `vercel-labs/web-design-guidelines`)

1. **Form & Nhập liệu:**
   - Input đơn hoặc form chuẩn phải hỗ trợ nhấn `Enter` để submit tự nhiên.
   - **Cấm** chặn thao tác dán (`paste`) trên bất kỳ ô nhập nào (kể cả ô xác nhận email/mật khẩu/OTP).
   - Thông báo lỗi validation phải chỉ rõ **cách sửa**, không chỉ báo chung chung `"Không hợp lệ"`.
   - Nút đang gọi API submit phải khóa double-submit và hiển thị trạng thái chờ rõ ràng.
2. **Focus Management:**
   - Khi mở modal/drawer/popover: giữ focus bên trong vùng đang mở; khi đóng bằng nút hoặc `Escape`, **trả focus về đúng nút kích hoạt ban đầu**.
   - Vùng cuộn / sticky header không được che khuất phần tử đang nhận `:focus-visible`.
3. **Số liệu & Độ ổn định bố cục:**
   - Cột số liệu trong bảng, giá tiền, counter, đồng hồ/timestamp bắt buộc dùng `font-variant-numeric: tabular-nums` để chữ số không rung bề ngang khi cập nhật.
   - Chuẩn hóa ký tự hiển thị nhất quán (`10 MB` có khoảng trắng không ngắt, dấu gạch/ngoặc kép sạch).
