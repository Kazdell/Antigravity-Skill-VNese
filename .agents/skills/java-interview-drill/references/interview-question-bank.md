# Ngân Hàng Câu Hỏi Phỏng Vấn Junior Java Backend & Tiêu Chí Chấm

Chỉ dùng để chọn câu hỏi và chấm điểm trong chế độ `mock` / `rapid-fire`. Không copy nguyên bảng này trả cho ứng viên trước khi họ tự trả lời.

---

## Phần 1: Java Core, OOP & Design Patterns

### Q1. So sánh `equals()` với `==` trong Java?
- **Đạt (3/5):** Nêu được `==` so sánh địa chỉ tham chiếu (với Object) và giá trị (với primitive), còn `equals()` so sánh nội dung.
- **Nổi bật (5/5):** Nêu thêm `Object.equals()` mặc định dùng `==` nên class tự viết phải override; lấy ví dụ **String Pool** (`"a" == "a"` vs `new String("a")`) hoặc **Integer Cache (`-128..127`)**; chủ động nhắc **hợp đồng `equals()` – `hashCode()`**.
- **Câu hỏi xoáy (Follow-up):** *"Nếu bạn override `equals()` cho class `User` nhưng quên override `hashCode()`, đưa `User` làm key trong `HashMap` thì chuyện gì xảy ra?"*

### Q2. Mô tả Singleton Pattern và lấy ví dụ?
- **Đạt (3/5):** Đảm bảo 1 class chỉ có duy nhất 1 instance; có `private` constructor, biến `static` và hàm `getInstance()`; nêu ví dụ Logger/Config.
- **Nổi bật (5/5):** Phân tích được **rủi ro đa luồng** ở Lazy Singleton; biết cách sửa bằng **Double-Checked Locking (kèm `volatile`)**, **Bill Pugh Static Holder** hoặc **Enum Singleton**; phân biệt được GoF Singleton vs Spring Bean Singleton scope.
- **Câu hỏi xoáy (Follow-up):** *"Tại sao Double-Checked Locking bắt buộc phải có từ khóa `volatile`? Và có cách nào phá vỡ Singleton ngoài đa luồng không?"* *(Đáp án: Instruction reordering; Reflection / Serialization / Cloning).*

### Q3. Trình bày nguyên lý SOLID và lấy ví dụ thực tế?
- **Đạt (3/5):** Đọc đúng tên và ý chính 5 chữ S-O-L-I-D.
- **Nổi bật (5/5):** Mỗi chữ gói gọn 1 câu + đưa được ví dụ thực tế trong dự án Java/Spring (đặc biệt **O** với Strategy/PaymentProcessor và **D** với Service phụ thuộc Repository interface).
- **Câu hỏi xoáy (Follow-up):** *"Trong dự án bạn vừa làm, bạn đã áp dụng chữ nào trong SOLID rõ nhất? Nếu không áp dụng chữ đó thì code gặp vấn đề gì khi thêm tính năng mới?"*

### Q4 (Bổ sung). `HashMap` hoạt động thế nào khi bị trùng `hashCode`?
- **Đạt (3/5):** Tính hash -> chọn bucket -> nếu trùng thì nối vào LinkedList và dùng `equals()` để so khớp key.
- **Nổi bật (5/5):** Biết từ Java 8 bucket vượt ngưỡng `TREEIFY_THRESHOLD = 8` (và table >= 64) chuyển sang **Red-Black Tree** ($O(\log n)$); biết lý do nên dùng key immutable (`String`, `Integer`).

---

## Phần 2: Database & SQL

### Q5. Index trong Database hoạt động theo cơ chế nào? Ưu và nhược điểm là gì?
- **Đạt (3/5):** Dùng cấu trúc cây (B-Tree) giúp tìm kiếm nhanh hơn Full Table Scan; ưu: `SELECT` nhanh; nhược: tốn bộ nhớ và chậm `INSERT`/`UPDATE`/`DELETE`.
- **Nổi bật (5/5):** Giải thích được B+Tree ($O(\log n)$, ít I/O đĩa, node lá liên kết hỗ trợ range query/sort); phân biệt **Clustered vs Non-Clustered Index** (hoặc Covering Index); nêu được **Leftmost Prefix** cho Composite Index và cách kiểm tra bằng `EXPLAIN`.
- **Câu hỏi xoáy (Follow-up):**
  1. *"Bảng có Composite Index `(status, created_at)`. Nếu query chỉ lọc `WHERE created_at >= '2026-01-01'` thì index có chạy không? Vì sao?"*
  2. *"Có phải cột nào trong mệnh đề `WHERE` cũng nên đánh index không? Ví dụ cột `gender` hay `is_deleted`?"*

### Q6 (Bổ sung). Transaction & ACID — khi nào dùng `@Transactional`?
- **Đạt (3/5):** Nêu được 4 chữ A-C-I-D và vai trò rollback khi có lỗi giữa chừng (VD: chuyển tiền trừ bên A, cộng bên B).
- **Nổi bật (5/5):** Biết `@Transactional` mặc định chỉ rollback với `RuntimeException`, biết bẫy **self-invocation** (gọi `this.method()` cùng class không qua Proxy), và biết dùng `readOnly = true` cho luồng chỉ đọc để tối ưu dirty-checking Hibernate.

---

## Phần 3: Spring Boot & JPA/Hibernate

### Q7. IoC và DI là gì? Có những loại IoC / DI nào?
- **Đạt (3/5):** Hiểu IoC là giao quyền tạo/quản lý object cho Spring Container; DI là cách tiêm phụ thuộc vào class; kể được 3 kiểu DI (Constructor, Setter, Field).
- **Nổi bật (5/5):** Bao phủ **cả 2 nghĩa** hay bị hỏi gộp: (1) 2 loại IoC Container (`BeanFactory` lazy vs `ApplicationContext` eager + AOP/Event) và (2) 3 loại DI — giải thích rõ vì sao **Constructor Injection** được khuyên dùng hơn Field Injection (`final`, dễ test, phát hiện circular dependency sớm).
- **Câu hỏi xoáy (Follow-up):** *"Mặc định Bean trong Spring có scope là gì? Nếu bạn khai báo một biến instance `private int count;` trong `@Service` và tăng nó mỗi request thì điều gì sẽ xảy ra?"* *(Đáp án: Race condition vì Bean singleton dùng chung giữa mọi HTTP thread).*

### Q8. Lỗi N+1 query trong JPA/Hibernate là gì và xử lý thế nào?
- **Đạt (3/5):** Mô tả đúng tình huống 1 query lấy N cha + N query lấy con; nêu ít nhất 2 cách sửa (`JOIN FETCH`, `@EntityGraph`).
- **Nổi bật (5/5):** Nêu đủ 4 hướng (`JOIN FETCH`, `@EntityGraph`, `@BatchSize` / `default_batch_fetch_size`, **DTO Projection**); cảnh báo được **bẫy `JOIN FETCH` collection + `Pageable` phân trang trên RAM** và nhắc mặc định `@ManyToOne` là `EAGER`.
- **Câu hỏi xoáy (Follow-up):** *"Nếu màn hình danh sách đơn hàng cần phân trang 20 dòng/trang (`Pageable`) kèm danh sách sản phẩm trong đơn, bạn dùng `JOIN FETCH` luôn được không? Nên xử lý thế nào cho an toàn?"* *(Đáp án: Không nên `JOIN FETCH` trực tiếp với `Pageable` trên `@OneToMany`; nên dùng `@BatchSize` / query 2 bước lấy ID phân trang trước rồi `JOIN FETCH WHERE id IN (:ids)` / hoặc DTO Projection).*
