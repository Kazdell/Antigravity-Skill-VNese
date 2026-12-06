---
name: code-quality
description: "Review & dọn Clean Code Java (DRY/KISS/YAGNI, Zero Defensive Redundancy, SonarQube & chuẩn Core) trước merge."
---

# /code-quality — Clean Code & Refactoring Standard

Quy trình rà soát và làm sạch code (Clean Code): **(1) Đọc file bằng `read_file` ➔ (2) Đối chiếu bộ quy tắc Clean Code & Anti-Patterns ➔ (3) Sửa trực tiếp bằng `edit_file` ➔ (4) Xác minh biên dịch `compileJava` một lần ở cuối**.

## 1. Bộ Quy tắc Clean Code & Tái sử dụng
- **DRY & Reuse**:
  - Tái sử dụng triệt để thư viện Core và các utility nội bộ của dự án:
    - `SpecificationPredicateUtils` (`addSingleOrListFilter`, `addInIfPresent`, `addEqualIfPresent`, `addDateRangeIfPresent`) + `RequestUtils.escapeLike` cho `*Specification`.
    - `RequestUtils` (`listOrEmpty`, `applyIfPresent`, `applyTrimmedIfPresent`, `resolveTotalCost`).
    - Các utility định dạng báo cáo, đóng gói ZIP (`safeGet`, `buildExportZipResponse`), `DynamicExportUtils`, `MessageKeys`, hằng số múi giờ `AppConstant.ZONE_VN`.
  - Đóng gói logic tra cứu/validate lặp lại trên nhiều Action thành `*Helper` dùng chung.
  - Không khởi tạo lặp lại các đối tượng nặng (`DecimalFormat`, `SimpleDateFormat`) bên trong vòng lặp.
- **KISS & Functional Style**:
  - Ưu tiên `stream().findFirst().orElseThrow(() -> new NotFoundException(...))` thay vì tìm kiếm thủ công rồi `if (x == null) throw ...`.
  - Dùng `Stream.of(...).filter(Objects::nonNull).collect(...)` để gom tập ID và `Stream.of(...).filter(Objects::nonNull).findFirst()` để làm phẳng chuỗi `if-else` fallback.
  - Bảo toàn tính bất biến (`List.copyOf(...)`) cho các danh sách trích xuất từ Request.
- **Tách Top-Level Class khi cần**:
  - Không nhồi nhét quá nhiều static inner DTO/Result class lớn trong cùng 1 file; tách thành class độc lập đúng package.

## 2. 5 Anti-Patterns Cấm Tuyệt Đối (Zero Defensive Redundancy)
1. **CẤM Inline FQCN**: Không viết `java.util.UUID`, `java.time.OffsetDateTime`... trong thân hàm hoặc test; phải `import` ở đầu file.
2. **CẤM null-check / ternary trên dữ liệu đã qua `@Valid`**: Khi Request DTO đã có `@NotNull`, `@NotEmpty`, `@Size(min=1)`, cấm viết `req.getX() != null ? req.getX().size() : 0` trong Controller/Action.
3. **CẤM null-check trên `@PathVariable UUID`**: Không viết `if (id == null) throw new BadRequestException(...)`.
4. **CẤM Double Query / Double Validation**: Không query kiểm tra trước ở Action những gì Domain Service bên dưới đã lock và validate.
5. **CẤM bẻ cong Production Code vì Unit Test lỗi thời**: Nếu test cũ truyền `null` vào `@PathVariable` hoặc mock sai thiết kế, phải sửa/xóa testcase đó.

## 3. Các Quy tắc SonarQube Cần Lưu Ý
- **S8688**: Luôn truyền hằng số múi giờ chuẩn của hệ thống (như `AppConstant.ZONE_VN`) vào `OffsetDateTime.now(...)`, `LocalDate.now(...)`, `Year.now(...)`.
- **S5852**: Dùng possessive quantifier (ví dụ `"/++$"`) cho regex cắt ký tự lặp cuối chuỗi để tránh ReDoS backtracking.
- **S6809**: Không gọi method `@Transactional` nội bộ qua `this.` trong cùng class; tách phần thực thi chung ra helper `private do*(...)` và để các hàm `@Transactional` cùng gọi `do*(...)`.
- **S3776**: Giảm Cognitive Complexity bằng `SpecificationPredicateUtils` (trong `*Specification`), `RequestUtils.applyIfPresent` / `applyTrimmedIfPresent` (trong hàm update), hoặc tách helper method theo từng bước nghiệp vụ.
- **S107 & S1172**: Khi hàm vượt quá 7 tham số (`S107`), kiểm tra và loại bỏ tham số thừa có thể suy ra từ tham số khác trước (đồng thời dọn luôn tham số thừa `S1172` ở các hàm gọi liên đới); nếu vẫn >7 tham số mới gom nhóm các trường cùng ngữ cảnh vào `record` hoặc map sẵn list con ở caller.
- **S5778**: Trong Unit Test (`assertThrows`, `assertThatThrownBy`), tách toàn bộ lời gọi tạo dữ liệu/getter (`UUID.randomUUID()`, `req.getId()`, `List.of(...)`, `.toList()`) ra biến cục bộ phía trước để trong lambda chỉ còn duy nhất 1 lời gọi hàm đang được test.
- **S6213**: Không đặt tên biến hoặc hàm trùng restricted identifier của Java hiện đại (`record`, `var`, `yield`, `permits`, `sealed`).
- **S3358 / S7158 / S6885**: Tách ternary lồng nhau thành helper method hoặc `if` tường minh (`S3358`); dùng `sb.isEmpty()` thay cho `sb.length() == 0` (`S7158`); dùng `Math.clamp(val, min, max)` thay cho `Math.min`/`Math.max` lồng nhau (`S6885`).
- **S6829**: Đảm bảo `@RequiredArgsConstructor` hoặc `@Autowired` rõ ràng khi class có nhiều constructor.
