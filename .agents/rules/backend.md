---
trigger: glob
glob: "**/*.{java,kt,groovy}"
---

# BACKEND RULES — Java 21 / Spring Boot 4 / Core

> **Ưu tiên `*.ts`**: Code Angular/Frontend ưu tiên `frontend.md`; Java/Spring áp dụng file này.

1. **Clean Code & Control Flow**:
   - Cấm inline FQCN (`java.util.UUID`, `java.time.*`, package nội bộ) trong code/test — `import` ở đầu file.
   - Làm phẳng control flow: dùng `Stream.of(...).filter(Objects::nonNull).collect(...)` / `.findFirst()` / `Optional`; tránh nested ternary (`S3358`); dùng `safeGet(...)` + `Strings.CI.equals(...)`.
   - Bất biến (`Set.copyOf`/`List.copyOf`); trả `List.of()`/`listOrEmpty(...)` thay `null` (`S1168`); **CẤM xóa** `default` / `case null, default` trong `switch`.
2. **Core Shared Utilities (DRY) & Data Discipline**:
   - **Commons Lang3 & Helpers**: `StringUtils` (`trimToNull`, `isNotBlank`), `Strings.CI.*`/`CS.*` (tránh method `@Deprecated`), `ObjectUtils`, `BaseEnum.fromId(values(), id)`, `resolveTotalCost(...)`, `applyIfPresent(...)` / `applyTrimmedIfPresent(...)`, `listOrEmpty(...)`.
   - **JPA & Liquibase**: Entity kế thừa `BaseEntity` (`UUID id`, `@SQLRestriction("deleted = 0")`, `@SQLDelete`); migration mới tạo ở `db/changelog/` (cấm sửa migration đã chạy). Đặt `CriteriaBuilder` là `cb`; dùng `SpecificationPredicateUtils` (`addSingleOrListFilter`, `addInIfPresent`, `addEqualIfPresent`, `addDateRangeIfPresent`), `escapeLike` (`LIKE_ESCAPE_CHARACTER = '\\'`), `draftVisibilityPredicate(...)`.
   - **Controller, Export, Constants & Timezone**: Controller trả DTO hoặc `PagedData<T>` (Core tự bọc `BaseResponse<T>`), dùng `ResponseEntity<ByteArrayResource>` cho tải/export file; tái sử dụng helper download/ZIP/format dùng chung; gom chuỗi lặp (`S1192`) vào `MessageKeys.*`; `.now(AppConstant.ZONE_VN)` (`S8688`); cấm tạo `DecimalFormat`/`SimpleDateFormat` trong vòng lặp; tiền tệ dùng `BigDecimal` (cấm `float`/`double`).
3. **DI, Sibling Alignment & SonarQube Fixes**:
   - Chỉ dùng `@RequiredArgsConstructor` (xóa overload constructor thừa, sửa thẳng caller/test); gom logic lặp vào `*Helper`; giữ đồng nhất filter/paging/status giữa module anh em.
   - Sửa Sonar bằng `edit_file` (`CRLF` safe): `S2259` (xóa check `null` thừa khi Service đã đảm bảo non-null); `S6809` (tách `private do*(...)` tránh `this.` gọi `@Transactional`); `S107` (bỏ tham số suy diễn được -> dọn `S1172` rồi mới gom `record`); `S5778` (tách setup ra biến trước `assertThrows`/`assertThatThrownBy`).
4. **Compile (Lead/`verifier` 1x cuối)**: `./gradlew compileJava` hoặc `.\mvnw.cmd test "-Dtest=..."` tại service root.
