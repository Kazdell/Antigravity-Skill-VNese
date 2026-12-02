# Bản Đồ Học Tập Qua 6 Repo Mã Nguồn Mẫu

Thư mục gốc mặc định khi đã clone vào scratch của phiên học:
`C:\Users\ACER\.gemini\antigravity\brain\b38f8e9a-c467-4ebf-ae5f-489e2003a243\scratch\java-repos\`
*(Nếu dùng ở máy/phiên khác, có thể clone lại cùng cấu trúc tên thư mục bằng `git clone --depth 1` kèm `-c core.longpaths=true` trên Windows.)*

---

## Ánh Xạ Chủ Đề Phỏng Vấn -> File Thực Tế

| Chủ đề | Repo | Đường dẫn tương đối chính xác để mở `read_file` | Điểm cần soi khi học (`code-lab`) |
|---|---|---|---|
| **`equals()` vs `==` & `hashCode()`** | `JavaInterviewQuestionsAndAnswers` | `docs/object-methods.md`<br>`docs/string-and-string-buffer-builder.md`<br>`docs/wrapper-classes.md` | String Pool, Integer Cache, hợp đồng `equals`/`hashCode`. |
| **`equals()` / `hashCode()` Bug mẫu** | `baeldung-tutorials` | `core-java-modules/core-java-lang-oop-methods/src/main/java/com/baeldung/equalshashcode/Team.java`<br>`.../WrongTeam.java`<br>`.../Money.java`<br>`.../Voucher.java`<br>`.../WrongVoucher.java` | Đối chiếu `Team` vs `WrongTeam` và lỗi vi phạm tính đối xứng khi kế thừa ở `WrongVoucher`. |
| **Singleton (đủ 5 biến thể)** | `java-design-patterns` | `singleton/src/main/java/com/iluwatar/singleton/IvoryTower.java`<br>`.../ThreadSafeLazyLoadedIvoryTower.java`<br>`.../ThreadSafeDoubleCheckLocking.java`<br>`.../BillPughImplementation.java`<br>`.../EnumIvoryTower.java` | So sánh `volatile` trong Double-Checked Locking, static holder trong Bill Pugh, và Enum Singleton. |
| **SOLID (đủ 5 chữ S-O-L-I-D)** | `baeldung-tutorials` | `patterns-modules/solid/src/main/java/com/baeldung/d/Windows98Machine.java`<br>`.../d/Windows98MachineDI.java`<br>`.../i/BearCarer.java` vs `BearCleaner.java` | So sánh coupling cứng (`Windows98Machine`) vs Dependency Inversion (`Windows98MachineDI`). |
| **DB Index (B-Tree, Hash, GIN, BRIN)** | `high-performance-java-persistence` | `core/src/test/java/com/vladmihalcea/hpjp/hibernate/index/DefaultDatabaseIndexTest.java`<br>`.../index/postgres/PostgreSQLBalancedTreeIndexTest.java` | Cách tạo `@Index`, xem kế hoạch thực thi và lý do chọn B-Tree mặc định. |
| **Spring IoC, DI, Boot & REST** | `spring-interview-guide` | `readme.md`<br>`notes.md`<br>`2.spring-in-10-steps/`<br>`4.springboot-in-10-steps/` | Tiến hóa từ tight coupling -> IoC/DI -> Spring Boot Auto-configuration. |
| **Spring DI & `@Qualifier`** | `baeldung-tutorials` | `spring-di/src/main/java/com/baeldung/autowire/sample/FooService.java`<br>`.../AppConfig.java`<br>`.../Formatter.java` | Cách giải quyết xung đột khi có nhiều Bean cùng implement 1 interface (`FooFormatter` vs `BarFormatter`). |
| **Lỗi N+1 & 3 cách xử lý chuẩn** | `high-performance-java-persistence` | `core/src/test/java/com/vladmihalcea/hpjp/hibernate/fetching/NPlusOneLazyFetchingManyToOneFindEntityTest.java`<br>`.../NPlusOneEagerFetchingManyToOneFindEntityTest.java`<br>`.../EntityGraphTest.java`<br>`.../BatchSizeCollectionTest.java` | So sánh số lượng SQL sinh ra giữa LAZY/EAGER gây N+1 vs `@EntityGraph` vs `@BatchSize`. |
| **Kiến trúc Spring Boot chuẩn** | `spring-petclinic` | `src/main/java/org/springframework/samples/petclinic/owner/Owner.java`<br>`.../OwnerController.java`<br>`.../OwnerRepository.java`<br>`.../system/CacheConfiguration.java` | Cách tách Entity, Repository, Controller, Validation và Caching trong ứng dụng Spring chính chủ. |
| **Java Core mở rộng** | `JavaInterviewQuestionsAndAnswers` | `docs/collections.md`<br>`docs/exception-handling.md`<br>`docs/threads-and-synchronization.md` | Ôn sâu HashMap, Exception hierarchy, `synchronized`/`volatile`. |

---

## Lệnh Clone Nhanh (Nếu Cần Tái Tạo Trên Máy Mới)

```powershell
# Bật longpaths trên Windows trước khi clone repo Java có package sâu
git clone -c core.longpaths=true --depth 1 https://github.com/in28minutes/JavaInterviewQuestionsAndAnswers.git
git clone -c core.longpaths=true --depth 1 https://github.com/in28minutes/spring-interview-guide.git
git clone -c core.longpaths=true --depth 1 https://github.com/iluwatar/java-design-patterns.git
git clone -c core.longpaths=true --depth 1 https://github.com/spring-projects/spring-petclinic.git
git clone -c core.longpaths=true --depth 1 https://github.com/vladmihalcea/high-performance-java-persistence.git
```
