# Playbook Bảo Vệ Dự Án (Mục 4 — Trọng Tâm Quyết Định Phỏng Vấn)

Dùng cho chế độ `project-defense` và Phần 4 của chế độ `mock`. Mục tiêu: giúp ứng viên trình bày dự án **súc tích trong 2 phút**, sau đó đứng vững trước 5 lớp câu hỏi xoáy của Tech Lead.

---

## 1. Công Thức Trình Bày Dự Án Trong 2 Phút (C-R-A-C)

Hướng dẫn ứng viên chuẩn bị trước bài nói cho 1–2 dự án mạnh nhất theo đúng 4 gạch đầu dòng (tránh kể lể giao diện hay liệt kê tên thư viện vô hồn):

1. **Context (20 giây — Bài toán & Quy mô):** Hệ thống làm gì, phục vụ ai, dữ liệu chính gồm những đối tượng nào?
2. **Role & Scope (30 giây — Bạn trực tiếp làm gì):** Rõ ràng phân hệ/nghiệp vụ bạn code (VD: *"Em phụ trách luồng tạo phiếu bảo hành, tìm kiếm phân trang, và gửi sự kiện thông báo qua Kafka"*). Tuyệt đối không nhận vơ phần của team khác — vì nhận phần nào sẽ bị xoáy phần đó!
3. **Architecture & Flow (40 giây — Luồng kỹ thuật):** Request đi từ đâu -> Validate -> Service -> DB/Cache/Message Queue -> Response. Dữ liệu quan trọng lưu ở bảng nào, quan hệ ra sao.
4. **Challenge Solved (30 giây — 1 vấn đề khó bạn đã xử lý):** Điểm ăn tiền nhất! Ví dụ: *"Lúc đầu API danh sách bị chậm do N+1 và thiếu composite index; em bật SQL log phát hiện ra, đổi sang DTO Projection + thêm index `(status, created_at)` nên thời gian giảm rõ rệt."*

---

## 2. Ma Trận 5 Lớp Câu Hỏi Xoáy (Interviewer Drill Matrix)

Khi ứng viên vừa kể xong 1 nghiệp vụ trong dự án, chọn 2–4 câu xoáy phù hợp nhất từ 5 lớp dưới đây:

### Lớp 1 — Nghiệp vụ & Thiết kế Dữ liệu (Data Modeling)
- *"Luồng trạng thái (state machine) của bản ghi này đi qua những bước nào? Làm sao chặn trường hợp người dùng gọi API nhảy cóc trạng thái?"*
- *"Tại sao bảng A và bảng B bạn thiết kế quan hệ 1-N / N-N như vậy? Cột nào đánh index, cột nào đặt `UNIQUE`?"*
- *"Nếu xóa bản ghi cha thì dữ liệu con xử lý thế nào (Soft Delete vs Hard Delete, Cascade)?"*

### Lớp 2 — Concurrency & Race Condition (Cực hay hỏi ở Junior+)
- *"Nếu 2 người dùng (hoặc 1 người bấm đúp nút) gửi 2 request cập nhật/trừ kho/duyệt phiếu **cùng một mili-giây**, code hiện tại của bạn có bị sai dữ liệu không? Bạn xử lý bằng cách nào?"*
  - *Các hướng trả lời tốt:* Unique constraint / Idempotency key, Optimistic Lock (`@Version`), Pessimistic Lock (`SELECT ... FOR UPDATE`), hoặc Atomic SQL `UPDATE stock SET qty = qty - ? WHERE id = ? AND qty >= ?`.

### Lớp 3 — Hiệu năng, DB & JPA
- *"Khi bảng này tăng từ 100 dòng lên 5 triệu dòng, API tìm kiếm/báo cáo của bạn sẽ chậm ở đâu đầu tiên?"*
- *"API trả về danh sách này đang bắn bao nhiêu câu SQL xuống DB? Bạn đã kiểm tra N+1 chưa?"*
- *"Tại sao ở chỗ đó bạn dùng `Offset Pagination` (`LIMIT/OFFSET`)? Có nhược điểm gì ở trang sâu không?"*

### Lớp 4 — Transaction, Lỗi & Độ tin cậy (Reliability)
- *"Trong luồng lưu DB rồi bắn tin nhắn Kafka (hoặc gọi API bên thứ 3), nếu lưu DB thành công nhưng gửi Kafka bị lỗi — hoặc gửi Kafka thành công nhưng transaction DB bị rollback — thì hệ thống xử lý sao?"*
  - *Hướng Junior vững cần biết:* Ghi nhận vấn đề không đồng bộ giữa DB và Broker; nhắc được hướng xử lý như gửi event sau khi commit (`TransactionSynchronization` / `@TransactionalEventListener(AFTER_COMMIT)`) hoặc mô hình **Transactional Outbox** + **Consumer Idempotent**.
- *"Bạn xử lý exception tập trung thế nào trong Spring Boot? Khi lỗi validation vs lỗi không tìm thấy dữ liệu thì trả HTTP status code nào?"* (`@RestControllerAdvice`, 400 / 404 / 409 / 500).

### Lớp 5 — Bảo mật & Vận hành cơ bản
- *"API này phân quyền thế nào? Nếu User A đổi `id` trên URL sang `orderId` của User B thì API có chặn được không (IDOR)?"*
- *"Nếu 1 API trên môi trường DEV/Staging bỗng báo lỗi 500, các bước bạn điều tra (debug) là gì?"*

---

## 3. Nghệ Thuật Trả Lời Khi Gặp Câu Chưa Từng Làm Trong Dự Án

Nhắc ứng viên nguyên tắc vàng (không bao giờ chém gió bịa đặt):
1. **Thừa nhận thẳng trong 1 câu:** *"Trong dự án này quy mô nhỏ nên em chưa triển khai cơ chế X."*
2. **Chứng minh tư duy kỹ thuật ngay lập tức:** *"Tuy nhiên nếu đưa lên production có tải cao, em hiểu rủi ro là [nêu rủi ro] và hướng xử lý sẽ là [nêu 1–2 giải pháp chuẩn + trade-off]."*
3. **Biến thành điểm cộng chủ động:** Gắn với điều mình đã tìm hiểu hoặc từng đo đạc.
