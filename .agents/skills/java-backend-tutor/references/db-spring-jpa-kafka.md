# Chặng 2: Database Index, Spring Boot (IoC/DI), JPA N+1 & Kafka

Tài liệu tra cứu nhanh cho chế độ `concept` và `code-lab`. Chỉ nạp mục phù hợp câu hỏi hiện tại.

---

## 1. Database Index (Cơ chế, Ưu/Nhược điểm & Bẫy)

### Cơ chế hoạt động
- Index giống **mục lục cuối sách**: thay vì quét toàn bộ bảng (**Full Table Scan**, $O(n)$), DB duyệt cấu trúc dữ liệu riêng (phổ biến nhất là **B+Tree**) với độ phức tạp $O(\log n)$ để nhảy thẳng tới vị trí dòng dữ liệu.
- **Vì sao DB dùng B+Tree thay vì Binary Tree hay Hash?**
  - B+Tree có nhiều khóa trên 1 node -> cây rất thấp (3–4 tầng chứa hàng chục triệu dòng -> ít thao tác đọc đĩa I/O).
  - Các lá (leaf node) liên kết tuần tự nhau -> cực mạnh cho truy vấn khoảng (`BETWEEN`, `>`, `<`, `ORDER BY`).
  - Hash Index chỉ hỗ trợ so sánh bằng (`=`), không dùng được cho range hay sort.
- **Clustered vs Non-Clustered Index (đặc biệt trên MySQL InnoDB):**
  - **Clustered Index (Primary Key):** Dữ liệu thực của dòng nằm ngay tại node lá. Mỗi bảng chỉ có **1** Clustered Index.
  - **Non-Clustered / Secondary Index:** Node lá lưu `(indexed_column, primary_key)`. Khi cần cột khác không có trong index, DB phải tra ngược về Clustered Index (**Bookmark Lookup / Key Lookup**). Nếu query chỉ lấy các cột đã nằm sẵn trong index gọi là **Covering Index** (siêu nhanh, không cần tra ngược bảng).

### Ưu & Nhược điểm
- **Ưu điểm:** Tăng tốc mạnh `WHERE`, `JOIN`, `ORDER BY`, `GROUP BY`; đảm bảo tính duy nhất (`UNIQUE INDEX`).
- **Nhược điểm:**
  1. **Tốn dung lượng lưu trữ** (đĩa + RAM buffer pool).
  2. **Làm chậm lệnh ghi (`INSERT`, `UPDATE`, `DELETE`)** vì mỗi thay đổi dữ liệu đều phải cập nhật lại cấu trúc cây index (thậm chí tách/gộp page).
  3. Tạo quá nhiều index có thể khiến Query Optimizer chọn nhầm index.

### 5 Trường hợp Index KHÔNG được dùng (hoặc dùng kém hiệu quả)
1. **Vi phạm Leftmost Prefix trên Composite Index:** Có index `(a, b, c)` -> query `WHERE b = ?` hoặc `WHERE c = ?` sẽ không dùng được index (nhưng `WHERE a = ?` và `WHERE a = ? AND b = ?` thì dùng được).
2. **Dùng hàm/biểu thức lên cột được đánh index:** `WHERE YEAR(created_at) = 2025` -> phải đổi sang range `WHERE created_at >= '2025-01-01' AND created_at < '2026-01-01'`.
3. **`LIKE '%abc'`** (wildcard ở đầu) không dùng được B-Tree index; `LIKE 'abc%'` thì dùng được.
4. **Cột có độ phân tán thấp (Low Cardinality):** Ví dụ cột `gender` hoặc `is_deleted` chỉ có 2 giá trị -> DB thường bỏ qua index và quét bảng nhanh hơn.
5. **Ép kiểu ngầm (Implicit Type Conversion):** Cột `phone` là `VARCHAR` nhưng query `WHERE phone = 0912345678` (số).

*Cách chứng minh thực tế:* Dùng `EXPLAIN` / `EXPLAIN ANALYZE` kiểm tra `type` (`ALL` = full scan, `ref`/`range`/`const` = có dùng index) và `key`.

---

## 2. Spring Boot: IoC, DI & "Các loại IoC"

### IoC (Inversion of Control) và DI (Dependency Injection)
- **IoC (Đảo ngược quyền điều khiển):** Nguyên lý thiết kế — thay vì code của bạn tự `new` và quản lý vòng đời các phụ thuộc, bạn giao quyền tạo, lắp ráp và quản lý vòng đời object (**Bean**) cho **Spring Container**.
- **DI (Tiêm phụ thuộc):** Là **cách triển khai cụ thể phổ biến nhất của IoC** — Spring Container tự động "tiêm" các dependency cần thiết vào class lúc khởi tạo.
- **Lợi ích:** Giảm sự phụ thuộc chặt (loose coupling), dễ thay thế implementation, cực dễ viết Unit Test (truyền mock vào).

### Xử lý câu hỏi hay gặp: "Các loại IoC?"
Người phỏng vấn hay ghi tắt câu này và có thể kỳ vọng **1 trong 2 ý sau** — nên trả lời ngắn gọn bao phủ cả hai:

1. **Các loại IoC Container trong Spring:**
   - **`BeanFactory`**: Container cơ bản nhất, dùng **Lazy Loading** (chỉ tạo bean khi `getBean()` được gọi). Ít tính năng, phù hợp môi trường tài nguyên hạn chế.
   - **`ApplicationContext`** *(phổ biến trong Spring Boot)*: Kế thừa `BeanFactory`, mặc định dùng **Eager Loading** cho singleton bean (phát hiện lỗi cấu hình ngay khi khởi động), bổ sung AOP, Event Publishing, i18n, tích hợp Web/Spring Boot Auto-Configuration.
2. **Các loại Dependency Injection (3 cách tiêm):**
   - **Constructor Injection *(Khuyên dùng)***: Tiêm qua hàm tạo. Cho phép khai báo field `final` (bất biến), bắt buộc đủ dependency mới tạo được object, phát hiện sớm Circular Dependency, viết Unit Test không cần Spring context.
   - **Setter Injection**: Tiêm qua hàm `set...()`. Phù hợp với dependency tùy chọn (optional) hoặc có thể đổi lại.
   - **Field Injection (`@Autowired` trực tiếp trên field) *(Tránh dùng)***: Ngắn gọn nhưng không dùng được `final`, giấu sự phụ thuộc (vi phạm SRP mà khó thấy), khó unit test (phải dùng Reflection/SpringRunner), dễ che giấu Circular Dependency.

### Chủ đề hay hỏi xoáy kèm theo
- **Bean Scopes:** `singleton` (mặc định — 1 instance/ApplicationContext, **chú ý không lưu mutable user state trong Service/Controller!**), `prototype` (mỗi lần yêu cầu tạo mới), `request`, `session`, `application` (web).
- **`@Component` vs `@Service` vs `@Repository`:** Đều đăng ký Bean; riêng `@Repository` có thêm **Persistence Exception Translation** (chuyển ngoại lệ SQL/JDBC sang hệ thống `DataAccessException` thống nhất của Spring).
- **Bẫy `@Transactional`:** Spring dùng Dynamic Proxy (JDK Proxy / CGLIB). Nếu method `A()` gọi trực tiếp `this.B()` trong **cùng một class**, `@Transactional` trên `B()` sẽ **không có tác dụng** (self-invocation bypass proxy).

---

## 3. Lỗi N+1 trong Hibernate / Spring Data JPA

### Bản chất vấn đề
Khi tải một danh sách $N$ entity cha (ví dụ `1` câu query lấy `100` `Order`), sau đó trong vòng lặp truy cập vào quan hệ con (`order.getItems()`, mặc định `@OneToMany` là `LAZY`), Hibernate lại bắn thêm **$N$ câu SQL riêng lẻ** (`100` câu `SELECT * FROM order_item WHERE order_id = ?`).
Tổng cộng: **$1 + N$ câu query** -> nghẽn DB và tăng độ trễ mạng cực nặng.

*(Bẫy phụ: `@ManyToOne` và `@OneToOne` mặc định trong JPA là `EAGER`! Khi chạy JPQL `SELECT c FROM Comment c`, Hibernate vẫn có thể sinh N+1 query để tải các `Post` cha nếu không `JOIN FETCH` — luôn nên đặt `FetchType.LAZY` cho `@ManyToOne` và chủ động fetch khi cần.)*

### 4 Cách xử lý chuẩn & Trade-off

| Cách xử lý | Cách viết nhanh | Khi nào dùng / Lưu ý quan trọng |
|---|---|---|
| **1. `JOIN FETCH` (JPQL)** | `@Query("SELECT DISTINCT o FROM Order o JOIN FETCH o.items")` | Dùng tốt khi lấy toàn bộ không phân trang. **Bẫy lớn:** Kết hợp `JOIN FETCH` trên `@OneToMany` với `Pageable` khiến Hibernate **tải toàn bộ bảng lên RAM rồi mới phân trang** (`HHH90003004: firstResult/maxResults specified with collection fetch`) -> dễ OOM! |
| **2. `@EntityGraph`** | `@EntityGraph(attributePaths = {"items"}) List<Order> findAll();` | Khai báo gọn ngay trên method Spring Data JPA, tách biệt khỏi câu JPQL; bản chất SQL vẫn là `LEFT OUTER JOIN` (cũng gặp lưu ý tương tự khi phân trang collection). |
| **3. `@BatchSize` / `default_batch_fetch_size`** | `@BatchSize(size = 50)` trên collection hoặc `spring.jpa.properties.hibernate.default_batch_fetch_size=50` | Rất hợp khi **có phân trang (`Pageable`)**! Giảm từ $1 + N$ xuống $1 + \lceil N / \text{batchSize} \rceil$ bằng mệnh đề `WHERE order_id IN (?, ?, ...)`. |
| **4. DTO Projection / Native Query** | `SELECT new com.app.OrderSummaryDto(o.id, COUNT(i.id)) ...` hoặc Interface Projection | **Hiệu năng cao nhất cho màn hình danh sách/báo cáo** (chỉ lấy đúng cột cần hiển thị, không tốn bộ nhớ quản lý Entity Persistence Context). |

*Cách phát hiện sớm:* Bật `spring.jpa.show-sql=true` (hoặc `datasource-proxy` / Hibernate Statistics trong test) để đếm số lượng SQL sinh ra cho 1 API.

---

## 4. Kafka cơ bản (Bổ trợ cho hệ thống Microservices / Event-driven)

Nếu CV hoặc dự án có dùng Kafka (như topic thông báo/sự kiện), Junior cần nắm chắc 4 khái niệm:
- **Topic & Partition:** Topic là kênh phân loại sự kiện; Partition là đơn vị chia nhỏ để song song hóa và đảm bảo **thứ tự tin nhắn trong cùng 1 Partition** (cùng `key` -> vào cùng partition).
- **Consumer Group:** Nhiều consumer trong cùng 1 group sẽ **chia nhau đọc các partition** (1 partition tại 1 thời điểm chỉ được đọc bởi tối đa 1 consumer trong cùng group -> tăng throughput). Khác group thì cùng nhận bản sao tin nhắn (Pub/Sub).
- **Offset & At-least-once:** Consumer commit offset sau khi xử lý. Nếu xử lý xong nhưng crash trước khi commit offset -> tin nhắn sẽ được đọc lại -> **Consumer cần thiết kế Idempotent** (xử lý trùng không gây sai dữ liệu).
- **Lỗi xử lý (Retry / DLQ):** Không để 1 tin nhắn lỗi chặn kẹt cả partition vô hạn -> cấu hình retry có giới hạn + đẩy sang **Dead Letter Topic (DLT/DLQ)** để điều tra.
