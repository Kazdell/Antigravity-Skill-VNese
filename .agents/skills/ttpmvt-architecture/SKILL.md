---
name: ttpmvt-architecture
description: "Kiến trúc Spring Boot 4 + Java 21/Core: Controller -> Service -> MapStruct -> JPA Repo, BaseEntity & PagedData."
---

# Subsystem Architecture (Spring Boot 4 + Core)

Phân hệ kế thừa thư viện Core chung. **Luôn tái sử dụng core, không viết lại** (entity cơ sở, exception, response, phân trang, user context, cache, kafka, excel, security).

## Luồng chuẩn (theo đúng class mẫu `Sample*`)

### 1. Entity — kế thừa core `BaseEntity` (id UUID, audit, `deleted`)

Import `BaseEntity` từ package core của dự án:
```java
@Getter @Setter @Entity @AllArgsConstructor @NoArgsConstructor
@Table(name = "sample_table")
@SQLRestriction("deleted = 0")
@SQLDelete(sql = "UPDATE sample_table SET deleted = 1 WHERE id = ? AND deleted = 0")
public class SampleEntity extends BaseEntity {     // id(UUID), createdBy/updatedBy(UserAuditor), createdAt/updatedAt, deleted
    @Column(nullable = false, length = 255) private String name;
    @Column(length = 50, unique = true)     private String code;
    @Column(length = 50)                    private String status;
}
```

### 2. Repository — khóa là `UUID`

```java
public interface SampleRepository extends JpaRepository<SampleEntity, UUID> {  // <-- UUID, KHÔNG String
    Optional<SampleEntity> findByCode(String code);
    boolean existsByCode(String code);
}
```

### 3. Mapper — MapStruct, bỏ field audit khi toEntity

```java
@Mapper(componentModel = "spring", nullValuePropertyMappingStrategy = NullValuePropertyMappingStrategy.IGNORE)
public interface SampleMapper {
    @Mapping(target = "createdBy", ignore = true) @Mapping(target = "updatedBy", ignore = true)
    @Mapping(target = "createdAt", ignore = true) @Mapping(target = "updatedAt", ignore = true)
    @Mapping(target = "deleted",   ignore = true)
    SampleEntity toEntity(SampleRequest req);

    @Mapping(source = "createdBy.name", target = "createdBy")
    SampleDTO toDTO(SampleEntity e);

    void updateEntity(SampleRequest req, @MappingTarget SampleEntity e);
}
```

### 4. Service — exception của core, convert String id → UUID

Import các class exception (`DuplicateException`, `NotFoundException`, `BadRequestException`, `ForbiddenException`) và `PagedData` từ package core của dự án:
```java
@Slf4j @Service @RequiredArgsConstructor
public class SampleServiceImpl implements SampleService {
    private final SampleRepository repo;
    private final SampleMapper mapper;

    @Override @Transactional
    public SampleDTO create(SampleRequest req) {
        if (repo.existsByCode(req.getCode())) throw new DuplicateException("ERR_DUPLICATE", "Code đã tồn tại");
        return mapper.toDTO(repo.save(mapper.toEntity(req)));
    }

    @Override @Transactional(readOnly = true)
    public SampleDTO getById(String id) {
        SampleEntity e = repo.findById(UUID.fromString(id))   // <-- BaseEntity.id là UUID
                .orElseThrow(() -> new NotFoundException("Không tìm thấy sample"));
        return mapper.toDTO(e);
    }

    @Override @Transactional(readOnly = true)
    public PagedData<SampleDTO> search(SampleRequest req, Integer page, Integer pageSize) {
        Pageable p = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.DESC, "createdAt")); // 1-based → 0-based
        Page<SampleEntity> pg = repo.searchSamples(req.getName(), req.getStatus(), p);
        return PagedData.<SampleDTO>builder()
                .elementList(pg.getContent().stream().map(mapper::toDTO).toList())
                .totalElements(pg.getTotalElements()).totalPages(pg.getTotalPages())
                .pageNo(page).elementPerPage(pageSize).build();
    }
}
```

### 5. Controller — trả DTO trực tiếp, KHÔNG tự bọc ResponseEntity

Import `AppConstant` và `PagedData` từ package core của dự án:
```java
@RestController @RequiredArgsConstructor @RequestMapping("/api/v1/samples")
public class SampleController {
    private final SampleService service;

    @PostMapping @ResponseStatus(HttpStatus.CREATED)
    public SampleDTO create(@Valid @RequestBody SampleRequest req) { return service.create(req); }

    @GetMapping("/{id}")
    public SampleDTO getById(@PathVariable String id) { return service.getById(id); }

    @PostMapping("/search")
    public PagedData<SampleDTO> search(@Valid @RequestBody SampleRequest req,
            @RequestParam(defaultValue = AppConstant.PAGE_DEFAULT) Integer page,
            @RequestParam(defaultValue = AppConstant.PAGE_SIZE_DEFAULT) Integer pageSize) {
        return service.search(req, page, pageSize);
    }
}
```

## Quản lý vòng đời cờ nghiệp vụ (operation_status)
- Khi một quy trình nghiệp vụ biến động bắt đầu: gắn cờ `operation_status = WAITING_*` để khóa bản ghi không cho tham gia các nghiệp vụ trùng lặp.
- Khi quy trình hoàn tất thành công (hoặc bị hủy bỏ): **BẮT BUỘC** gọi `setOperationStatus(null)` để giải phóng đối tượng về trạng thái sẵn sàng cho các nghiệp vụ tiếp theo.
- Unit Test cho các luồng nghiệp vụ bắt buộc kiểm tra assertion cả trạng thái trước và sau của `operationStatus`.

## Bảo toàn định danh người dùng trong Audit Trail
- Trích xuất thông tin người dùng từ `UserContextUtils.getCurrentUserId()`: giữ nguyên định dạng chuỗi `String` gốc cho các trường audit `VARCHAR` (ví dụ `completed_by`), KHÔNG ép kiểu sang UUID để tránh mất mã định danh từ IAM Keycloak (username/staff code).
- Chỉ ép kiểu sang `UUID` khi lưu vào các trường Foreign Key trong CSDL có kiểu dữ liệu là UUID.

## Checklist khi thêm một resource mới
- [ ] Entity kế thừa `BaseEntity`, `@SQLRestriction("deleted = 0")` + `@SQLDelete(... deleted = 1 ...)`
- [ ] Repository `JpaRepository<Entity, UUID>`
- [ ] Mapper MapStruct ignore field audit hoặc dùng Hybrid BeanUtils ánh xạ trường lệch
- [ ] Service ném exception của core; `UUID.fromString` cho id từ path; `@Transactional(readOnly)` cho đọc
- [ ] Quản lý cờ `operation_status`: khóa khi chờ xử lý, giải phóng về `null` khi hoàn tất
- [ ] Audit trail giữ nguyên String ID từ `UserContextUtils.getCurrentUserId()`
- [ ] Controller trả DTO/`PagedData`, `@Valid`, Swagger annotation, KHÔNG bọc `ResponseEntity` (trừ tải file)
- [ ] Search 1-based → PagedData; sort theo field thật (`createdAt`, không `createdDate`)
- [ ] Build + boot + smoke-test qua HTTP (create→get→search→duplicate=409→notfound=404)
