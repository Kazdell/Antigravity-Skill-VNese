# Chặng 1: Java Core, OOP, Singleton & SOLID

Tài liệu tra cứu nhanh cho chế độ `concept` và `code-lab`. Chỉ lấy đúng mục đang dạy.

---

## 1. So sánh `equals()` với `==` (và hợp đồng `hashCode()`)

### Bản chất
- **`==`**:
  - Với kiểu nguyên thủy (`int`, `long`, `boolean`...): so sánh **giá trị**.
  - Với kiểu tham chiếu (Object): so sánh **địa chỉ ô nhớ (reference)** — hai biến có trỏ tới cùng một object trên Heap hay không.
- **`equals()`**:
  - Phương thức của `java.lang.Object`. Mặc định trong `Object`, `equals()` cũng chỉ gọi `this == obj`.
  - Các lớp như `String`, `Integer`, `LocalDate`, `record` đã **override `equals()`** để so sánh **nội dung logic**.

### 3 Điểm bẫy kinh điển
1. **String Pool:**
   ```java
   String a = "java";
   String b = "java";
   String c = new String("java");
   // a == b -> true (cùng trỏ 1 literal trong String Pool)
   // a == c -> false (c tạo object mới trên Heap)
   // a.equals(c) -> true
   ```
2. **Integer Cache (`-128` đến `127`):**
   ```java
   Integer x = 127, y = 127; // x == y -> true (lấy từ IntegerCache)
   Integer m = 128, n = 128; // m == n -> false (tạo 2 object khác nhau)
   ```
3. **Hợp đồng `equals()` – `hashCode()`:**
   - Nếu `a.equals(b) == true` thì **bắt buộc** `a.hashCode() == b.hashCode()`.
   - Chiều ngược lại **không bắt buộc** (`hashCode` bằng nhau có thể do hash collision).
   - **Hậu quả nếu chỉ override `equals()` mà quên `hashCode()`:** Đưa object làm key vào `HashMap`/`HashSet`, sau đó tìm lại bằng object mới có cùng nội dung sẽ trả về `null` vì rơi vào khác bucket.
   - **Null-safe:** Dùng `Objects.equals(a, b)` hoặc `"CONSTANT".equals(str)` để tránh `NullPointerException`.

---

## 2. Singleton Pattern

### Bản chất
Đảm bảo một class chỉ có **duy nhất một instance** trong JVM (hoặc ClassLoader) và cung cấp điểm truy cập toàn cục.

### 3 thành phần tối thiểu
1. `private` constructor (ngăn bên ngoài gọi `new`).
2. Biến `private static` giữ instance duy nhất.
3. Phương thức `public static getInstance()` trả về instance đó.

### 5 biến thể cần phân biệt (Junior nổi bật sẽ biết từ biến thể 3 trở lên)

| Biến thể | Cơ chế | Ưu / Nhược điểm |
|---|---|---|
| **1. Eager Initialization** | Khởi tạo ngay khi nạp class (`private static final Singleton INSTANCE = new Singleton();`). | Thread-safe tự nhiên, đơn giản; nhưng tạo sớm dù chưa dùng. |
| **2. Lazy (không sync)** | Chỉ `new` khi `instance == null`. | **Sai trong môi trường đa luồng** (2 thread cùng vào `if` tạo ra 2 instance). |
| **3. Double-Checked Locking** | Kiểm tra `null` 2 lần, bọc `synchronized` ở lần 2 + bắt buộc khai báo **`volatile`**. | Lazy + hiệu năng tốt. **Bẫy:** Thiếu `volatile` có thể gặp *instruction reordering* (thread khác nhận object chưa khởi tạo xong). |
| **4. Bill Pugh (Static Inner Holder)** | Đặt `INSTANCE` trong `private static class Holder`. | **Rất khuyên dùng**: Lazy + Thread-safe nhờ cơ chế nạp class của JVM, không tốn chi phí khóa `synchronized`. |
| **5. Enum Singleton** | `public enum AppConfig { INSTANCE; }` | Ngắn gọn nhất, **chống phá Singleton qua Reflection và Serialization** (Joshua Bloch khuyên dùng trong *Effective Java*). |

### Ví dụ chuẩn phỏng vấn (Double-Checked Locking vs Bill Pugh)
```java
public final class ConfigManager {
    private static volatile ConfigManager instance;
    private ConfigManager() {}

    public static ConfigManager getInstance() {
        if (instance == null) {
            synchronized (ConfigManager.class) {
                if (instance == null) {
                    instance = new ConfigManager();
                }
            }
        }
        return instance;
    }
}
```
### Ví dụ thực tế trong Java / Spring
- `Runtime.getRuntime()`, bộ quản lý cấu hình/Logger/Connection Pool.
- Trong **Spring Boot**: mặc định mọi Bean có scope `singleton` — **lưu ý khác biệt**: Spring Singleton là duy nhất *trong phạm vi 1 `ApplicationContext`*, không phải GoF Singleton trên toàn JVM (bạn vẫn có thể định nghĩa 2 bean khác tên của cùng 1 class).

---

## 3. Nguyên lý SOLID (Kèm ví dụ Spring Boot)

| Chữ | Tên & Định nghĩa 1 câu | Ví dụ vi phạm -> Cách sửa chuẩn |
|---|---|---|
| **S** | **Single Responsibility**: Một class chỉ nên có 1 lý do duy nhất để thay đổi. | *Sai:* `OrderService` vừa tính tiền, vừa lưu DB, vừa gửi email, vừa xuất PDF. *Đúng:* Tách `OrderService`, `OrderRepository`, `NotificationService`, `InvoiceExporter`. |
| **O** | **Open/Closed**: Mở để mở rộng, đóng với việc sửa đổi code đang chạy ổn. | *Sai:* `if (type == "VNPAY") ... else if (type == "MOMO") ...` mỗi lần thêm cổng thanh toán phải sửa hàm cũ. *Đúng:* Tạo interface `PaymentProcessor` + các `@Component` (`VnPayProcessor`, `MomoProcessor`) inject dưới dạng `List<PaymentProcessor>` hoặc `Map<String, PaymentProcessor>`. |
| **L** | **Liskov Substitution**: Lớp con phải thay thế được lớp cha mà không làm hỏng hành vi mong đợi. | *Sai:* `Bird` có `fly()`, `Penguin extends Bird` lại `throw UnsupportedOperationException()` trong `fly()`. *Đúng:* Tách interface `Flyable` chỉ implement ở loài bay được. |
| **I** | **Interface Segregation**: Không ép class implement những method nó không dùng; chia interface lớn thành nhiều interface nhỏ theo vai trò. | *Sai:* `Worker` có cả `work()` và `eat()`, ép `RobotWorker` implement `eat()`. *Đúng:* Tách `Workable` và `Eatable`. Trong Spring Data JPA: `CrudRepository`, `PagingAndSortingRepository` được tách lớp rõ ràng. |
| **D** | **Dependency Inversion**: Module cấp cao không phụ thuộc trực tiếp vào module cấp thấp; cả hai phụ thuộc vào abstraction (interface). | *Sai:* `OrderService` tự `new MySqlOrderRepository()`. *Đúng:* `OrderService` nhận `OrderRepository` (interface) qua constructor (DI). Đổi DB hay viết unit test mock cực dễ. |

---

## 4. Chủ đề mở rộng hay hỏi kèm ở vòng Java Core
- **HashMap hoạt động thế nào?** `hashCode()` -> tính bucket index -> duyệt LinkedList -> từ Java 8, khi 1 bucket có `>= 8` phần tử (và dung lượng bảng `>= 64`) sẽ chuyển sang **Red-Black Tree** để giảm tìm kiếm xấu nhất từ $O(n)$ về $O(\log n)$.
- **Checked vs Unchecked Exception:** Checked (`IOException`, `SQLException`) bắt buộc xử lý lúc compile; Unchecked (`RuntimeException`, `NullPointerException`, `IllegalArgumentException`) xảy ra lúc runtime. Lưu ý trong Spring: `@Transactional` mặc định **chỉ rollback với Unchecked Exception & Error**, không rollback với Checked Exception trừ khi khai báo `rollbackFor = Exception.class`.
- **`ArrayList` vs `LinkedList`:** `ArrayList` truy cập ngẫu nhiên $O(1)$ nhưng chèn/xóa giữa $O(n)$; `LinkedList` tốn bộ nhớ cho 2 con trỏ `prev/next` và kém cache-locality (thực tế hiếm khi nhanh hơn `ArrayList`).
