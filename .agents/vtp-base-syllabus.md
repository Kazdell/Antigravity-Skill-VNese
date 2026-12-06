# VTP Java Backend Interview Base Syllabus (Scope Lock)

> **Nguồn gốc:** Google Sheet *BỘ CÂU HỎI PHỎNG VẤN VTP* (tổng hợp đầy đủ 2 tab: `Câu hỏi chung` — 28 câu & `Câu hỏi Dev BE` — 49 câu; đã loại trừ tab Tester và BA).
> **Mục đích:** Làm **bộ base khóa phạm vi (Scope Lock)** cho cả `java-backend-tutor` và `java-interview-drill`.

## Quy Tắc Khóa Phạm Vi (Scope Guardrails)
1. **Chỉ dạy, ôn và hỏi xoáy trong 9 vùng kiến thức bên dưới** và các khái niệm nền trực tiếp phục vụ chúng (VD: `equals/hashCode` để hiểu `HashMap/HashSet`, `volatile` để hiểu DCL Singleton).
2. **Không lan man** sang chủ đề ngoài phạm vi (VD: không tự ý mở rộng sang Kubernetes sâu, WebFlux/Reactive, GraphQL, Spring Security OAuth2 phức tạp, JVM GC Tuning nâng cao hay các Design Pattern ngoài Singleton/Adapter/Strategy) trừ khi người học chủ động yêu cầu.
3. Khi chạy `java-interview-drill`, ưu tiên bốc câu hỏi trực tiếp từ danh sách này (có biến tấu tình huống & hỏi xoáy thực tế).

---

## Vùng 1: Java Core, Collections & Memory (17 câu)
- **Java Collection — List:**
  1. `ArrayList` vs `LinkedList` khác nhau thế nào?
  2. Khi nào nên dùng `ArrayList`?
  3. `CopyOnWriteArrayList` dùng khi nào?
- **Java Collection — Set:**
  4. `HashSet` hoạt động thế nào? *(gắn `equals()` & `hashCode()`)*
  5. `HashSet`, `LinkedHashSet` và `TreeSet` khác nhau?
- **Java Collection — Map & Performance:**
  6. `HashMap` hoạt động thế nào? *(bucket, collision, Java 8 treeify)*
  7. `HashMap` và `ConcurrentHashMap` khác nhau?
  8. Khi nào dùng `TreeMap`? *(sort theo key, `firstKey`/`lastKey`/`ceilingKey`/`floorKey`, $O(\log n)$)*
  9. Tốc độ đọc/ghi tương đối của các Collection?
- **Java Core — String & Connection Pool:**
  10. `String` khác `StringBuilder` / `StringBuffer` thế nào?
  11. Tại sao `String` immutable?
  12. `String Pool` là gì?
  13. `StringBuilder` có ưu điểm gì?
  14. `Connection Pool` hoạt động thế nào và cần lưu ý gì?
- **Java Memory & GC:**
  15. `Stack` và `Heap` khác nhau thế nào?
  16. Memory leak trong Java có thể xảy ra không? *(ví dụ cụ thể: static collection, cache không giới hạn, listener, `ThreadLocal`)*
  17. Xử lý trường hợp **Out Of Memory (OOM)** khi phải xử lý **1 triệu bản ghi từ DB**?

## Vùng 2: Multithreading, Concurrency & Java 21+ (8 câu)
18. Khi nào nên sử dụng đa luồng?
19. Khi xử lý đa luồng cần lưu ý những vấn đề gì?
20. **Virtual Thread (Java 21+)** là gì? Điểm mạnh và nên sử dụng khi nào?
21. Cơ chế hoạt động của **Thread Pool** là gì?
22. **Thread Pool** khác gì so với tự tạo `new Thread()`?
23. **Deadlock** là gì và làm thế nào để hạn chế/tránh deadlock?
24. Các cơ chế **Lock** phổ biến khi xử lý đồng thời?
25. **Data Consistency:** Làm thế nào tránh việc nhiều luồng cùng cập nhật gây ghi sai/lệch dữ liệu?

## Vùng 3: Design Patterns Thực Chiến (4 câu)
26. Triển khai **Singleton** thread-safe thế nào? *(Enum, Holder, DCL + `volatile`)*
27. **Adapter Pattern** là gì, khi nào dùng và ví dụ thực tế?
28. **Strategy Pattern** là gì và ví dụ thực tế?
29. Ví dụ **Strategy Pattern** trong Spring Boot? *(inject `List`/`Map` các bean theo interface)*

## Vùng 4: Database, SQL Optimization, Index & Partition (12 câu)
30. Các phương pháp thường dùng để tối ưu SQL?
31. Khi nào cần tối ưu lại cấu trúc bảng?
32. **Index** là gì? Khi nào nên / không nên sử dụng?
33. Các loại Index và trường hợp sử dụng?
34. Index lưu trữ thế nào? *(B-Tree / B+Tree, Hash, Full-text)*
35. Chiến lược đánh Index? *(WHERE, JOIN, ORDER BY/GROUP BY, selectivity/cardinality, composite index)*
36. Khi nào Index **không được sử dụng hiệu quả**? *(hàm trên cột, `LIKE '%abc'`, selectivity thấp, implicit conversion)*
37. **EXPLAIN** / `EXPLAIN ANALYZE` dùng để tối ưu SQL như thế nào?
38. Thực chiến: Làm sao để tối ưu 1 query từ **10s xuống ms**?
39. **Partition** là gì? Khi nào nên sử dụng?
40. **Local index** và **Global index** là gì? *(trong partitioned table)*
41. Có thể kết hợp **Index và Partition** như thế nào?

## Vùng 5: JPA / Hibernate (3 câu)
42. JPA/Hibernate có các **level cache** nào? *(L1 Persistence Context, L2 SessionFactory, Query Cache)*
43. **N+1 query** là gì?
44. Cách xử lý **N+1**? *(`JOIN FETCH`, `EntityGraph`, `@BatchSize`, DTO Projection; tránh Cartesian product)*

## Vùng 6: Kafka (11 câu)
45. `Topic`, `Partition`, `Producer`, `Consumer`, `Consumer Group` liên hệ thế nào?
46. `groupId` có ý nghĩa gì?
47. **Partition Assignor** là gì? So sánh ưu/nhược điểm các loại (`Range`, `RoundRobin`, `Sticky`, `CooperativeSticky`).
48. Nếu có **10 partition và 3 consumer** cùng group thì phân phối thế nào?
49. Kafka **consumer bị lag** là gì?
50. Nguyên nhân consumer bị lag?
51. Cách xử lý consumer lag?
52. Nếu consumer xử lý xong nhưng chết trước khi commit thì sao? *(at-least-once)*
53. Xử lý **retry Kafka** như thế nào để hạn chế mất dữ liệu?
54. Làm thế nào để tránh một message bị **xử lý trùng** nhiều lần? *(idempotency / deduplication)*
55. Làm thế nào đảm bảo **thứ tự xử lý message `1 -> 2 -> 3`** ở Consumer?

## Vùng 7: Redis / Cache (3 câu)
56. Điểm mạnh và điểm yếu của Redis là gì?
57. Khi sử dụng Redis cần lưu ý những vấn đề gì?
58. Redis có thể sử dụng cho các trường hợp nào?

## Vùng 8: Microservices, Architecture, DDD & Integration (11 câu)
59. Các service trong kiến trúc **Microservices** giao tiếp với nhau như thế nào?
60. **Outbox Pattern** là gì?
61. Outbox có giải quyết được **duplicate event** không?
62. **DDD — Bounded Context** là gì?
63. **DDD — Aggregate** và **Aggregate Root** là gì?
64. **DDD — Entity, Value Object, Domain Service** khác nhau thế nào?
65. DDD hỗ trợ thiết kế Microservices thế nào?
66. **gRPC** khác **REST API** thế nào?
67. Khi nào nên dùng **gRPC**?
68. Có thể dùng **gRPC và REST** cùng lúc không?
69. **Scenario / System Design:** Thiết kế API có **10 triệu request/ngày** cần chú ý gì?

## Vùng 9: Kinh Nghiệm Dự Án & Tình Huống Làm Việc (8 câu)
- **Kinh nghiệm dự án:**
  70. Giới thiệu các dự án đã tham gia.
  71. Dự án tâm đắc nhất là dự án nào? Bạn đã làm gì trong dự án?
  72. Dự án gần nhất bạn tham gia là gì?
- **Xử lý Bug & Behavioral:**
  73. Khi nhận được yêu cầu fix bug, quy trình xử lý của bạn như thế nào?
  74. Nếu **bug trên Production** cần xử lý gấp thì bạn xử lý như thế nào?
  75. Khi gặp vấn đề kỹ thuật chưa biết cách giải quyết, bạn xử lý như thế nào?
  76. Khi có bất đồng về phương án kỹ thuật với thành viên khác thì xử lý thế nào?
  77. Mục tiêu nghề nghiệp trong 1–3 năm tới là gì?
