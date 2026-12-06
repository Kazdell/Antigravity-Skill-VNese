---
name: spring-boot-patterns
description: "Chuẩn Spring Boot 4/Core: constructor DI (@RequiredArgsConstructor), exception/response/Vault & Gradle composite."
---

# Spring Boot Patterns (Spring Boot 4 + Core)

## Dependency injection
- Inject qua **constructor** với `@RequiredArgsConstructor` (Lombok) + field `private final`. KHÔNG `@Autowired` field.
- `@Slf4j` cho logger. Dùng Lombok thoải mái (`@Getter/@Setter/@Builder/@Data` cho DTO/entity).

## Build (Gradle composite)
- Khai báo dependency tới module Core chung (qua composite build trong `settings.gradle`) — core khai `api` nên kéo theo phần lớn starter.
- Spring Boot 4 đổi tên starter: `web→webmvc`, `aop→aspectj`, `oauth2-resource-server→security-oauth2-resource-server`.
- Phải import lại Spring Cloud BOM (`spring-cloud-dependencies:2025.1.0`) vì BOM của core không lan sang consumer.
- Loại `resilience4j-spring-boot3` (chỉ giữ bản boot4) và exclude autoconfig circuit-breaker của Spring Cloud nếu không dùng — tránh xung đột bean.

## Security (kế thừa core)
```java
@Configuration @EnableWebSecurity
public class AppSecurityFilterChain extends CoreSecurityConfiguration {
    public AppSecurityFilterChain(UserInfoFilter userInfoFilter) { super(userInfoFilter); }

    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
        applyCoreFilters(http);                 // csrf off + UserInfoFilter (+ status/blacklist nếu có bean)
        http.authorizeHttpRequests(a -> a.requestMatchers("/actuator/**","/v3/api-docs/**","/swagger-ui/**").permitAll()
                                          .anyRequest().authenticated());
        return http.build();
    }
}
```
- Dev: có thể bật `MockUserInfoFilter` (`mock.user.enabled=true`) để chạy không cần JWT thật.
- Lấy user: `UserContextUtils.getCurrentUser()/getCurrentUserId()` (KHÔNG có `getUserId()` trên BaseUserDetail — id qua UserContextUtils).

## Secret qua Vault (không hardcode)
- `spring-cloud-starter-vault-config` + `spring.config.import: vault://secret/<service-name>`.
- Đưa `spring.datasource.password`, API key... vào Vault; `application.yml` không chứa plaintext.
- `spring.cloud.vault.fail-fast: true` để fail sớm nếu Vault không sẵn sàng.

## Boot sạch (tắt thứ cần hạ tầng ngoài cho demo)
- `redis.enabled` (core dùng Redisson — bật khi có Redis), `vauthz.enabled=false`, `minio.enabled=false`, `rsa.security.enabled=false`, `spring.liquibase.enabled=false`, `spring.kafka.listener.auto-startup=false`.

## Guard Clause Pattern (Fail-Fast Architecture)
- Bắt buộc kiểm tra điều kiện biên, dữ liệu rỗng, quyền truy cập và trạng thái hợp lệ ngay tại các dòng đầu của method (`if (invalid) throw/return;`).
- Tuyệt đối không lồng ghép `if-else` đa tầng (Pyramid of Doom). Luồng xử lý chính (Happy Path) phải được viết phẳng.
- Tách bạch 2 pha rõ ràng: Pha 1 kiểm tra và ném lỗi sớm (Guard Clauses) -> Pha 2 tập trung biến đổi dữ liệu nghiệp vụ.

## Hybrid BeanUtils & Xử lý trường lệch (Mismatched Properties)
- Dùng `BeanUtils.copyProperties(source, target, ignoreProperties)` để sao chép nhanh 80-90% các trường đồng nhất cùng tên cùng kiểu.
- Khai báo `ignoreProperties` cho các trường cấm ghi đè: `id`, `createdAt`, `updatedAt`, `deleted`, `items`.
- **BẮT BUỘC** ánh xạ đè thủ công các trường lệch kiểu ngay sau lệnh copy:
  - `UUID <-> String`: dùng `Objects.toString(...)` hoặc `RequestUtils.parseUuid(...)`.
  - `Integer <-> Enum`: dùng `Enum.fromId(...)` hoặc `enum.getId()`.
  - Các trường enriched (Staff code, họ tên cán bộ, danh mục tra cứu).

## API Refactoring & Backward Compatibility (Bảo toàn tương thích ngược)
- Khi chuẩn hóa URI hoặc sửa lỗi chính tả trên Controller đã release, **BẮT BUỘC** dùng mảng aliases trên mapping annotation:
  `@PutMapping({ "/{id}/confirm", "/{id}/apporve", "/{id}/approve" })`
- Luôn giữ endpoint cũ song song với endpoint mới và viết Unit Test cho mọi alias để tránh phá vỡ giao diện Frontend.

## Optimistic Locking trên dữ liệu kế thừa (Legacy Null-Safe)
- Khi kiểm tra phiên bản `version` trên entity, luôn dùng `ObjectUtils.defaultIfNull(entity.getVersion(), 0)` để xử lý an toàn cho các bản ghi cũ mang giá trị `null`.
- Tăng version an toàn: `entity.setVersion((entity.getVersion() == null ? 0 : entity.getVersion()) + 1);`

## Checklist
- [ ] DI bằng constructor + `@RequiredArgsConstructor`, field `final`
- [ ] Guard clauses kiểm tra preconditions ở đầu method (không lồng if-else)
- [ ] Dùng Hybrid BeanUtils cho DTO/Entity kèm ánh xạ thủ công các trường lệch
- [ ] Sửa URI controller phải giữ alias tương thích ngược FE cũ
- [ ] Optimistic lock dùng `defaultIfNull` phòng thủ dữ liệu cũ có `version == null`
- [ ] Exception/response/phân trang dùng của thư viện Core
- [ ] Security kế thừa `CoreSecurityConfiguration`, gọi `applyCoreFilters`
- [ ] Secret qua Vault, không plaintext trong cấu hình YAML/env
- [ ] build.gradle: BOM Spring Cloud + loại resilience4j-spring-boot3
