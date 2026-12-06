# Preset Java 21 / Spring Boot 3.x + Spring Modulith (`glob: "**/*.java"`)

- **Single Cold-JVM Verification (1 lệnh cuối)**:
  - Maven: `.\mvnw.cmd test "-Dtest=ModularityTest,*I18nKeysTest,<ScopedTest>"` (hoặc `.\mvnw.cmd test-compile` nếu chỉ check compile; cấm chạy tách `test-compile` rồi `test`).
  - Gradle: `.\gradlew.bat test --tests "*ModularityTest" --tests "*<ScopedTest>"`.
- **Modulith & Access Modifier**:
  - Package-by-feature (`<base>.<feature>`); tách `<feature>/<sub>/` 1 chiều (`root -> sub -> root.dto`) khi feature `> 25` files hoặc Service `> 300` dòng.
  - **`public` CHỈ gồm**: `<Feature>Api` (có Javadoc), `dto/` (`@NamedInterface("dto")`), Guard/SPI, Domain Event `record` (chỉ ID + giá trị).
  - **`package-private` cho phần còn lại**: Controller (method `public`), Service, Entity, Repository, Mapper, `<Feature>Error`, `*Cache`, `*KafkaListener`.
  - **Liên feature**: Tham chiếu bằng `UUID` (`VARCHAR(36)`, cấm `@ManyToOne`/FK xuyên feature); gọi qua `<Other>Api`, Guard hoặc Spring Event (cấm Kafka nội bộ cùng service).
- **Clean Code, REST, DB & i18n**:
  - Cấm `import .*` và Inline FQCN; dùng `@RequiredArgsConstructor` (cấm field `@Autowired`).
  - **Entity**: `@Getter @NoArgsConstructor(PROTECTED)` + `@FieldNameConstants` (cấm `@Setter`/`@Data`/`@EqualsAndHashCode`/`@ToString`); đổi trạng thái qua domain method; inject `Clock`; tiền tệ dùng `BigDecimal` (`NUMBER(19,2)`).
  - **DTO & Controller**: Request DTO `@Getter @Setter` + `@TrimAndValid` (`@Valid @Nested`); Response/Summary dùng `record`. Base `/api/v1/<kebab-plural>`, `/search` trước `/{id}`, đổi trạng thái `POST /{id}/<verb>`. Controller cấm trả `ResponseEntity`/`void` — thao tác ghi trả `IdResponse.of(repository.saveAndFlush(entity))`.
  - **Error, Swagger & i18n**: Enum `<Feature>Error implements ErrorCode`; Swagger `@Tag`, `@Operation`, `@ApiErrors` (cấm `@ApiResponse`); đồng bộ key trong `messages_vi.properties` (ASCII `\uXXXX`, nháy đơn `''`) và `messages_en.properties`.
  - **Query & Migration**: JPQL `@Query` + projection (cấm load entity rồi map, cấm `fetch join` collection khi paging), lọc `deleted = false`, `LIKE ... ESCAPE '\\'`, sort qua `SortWhitelist`. Liquibase đặt tên `UPPER_SNAKE`, có `preConditions` + `rollback`, conditional unique index cho `DELETED = 0`, cấm sửa `changeSet` đã chạy.
