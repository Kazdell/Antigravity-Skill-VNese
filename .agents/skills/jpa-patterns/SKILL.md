---
name: jpa-patterns
description: "Pattern JPA/Hibernate 7 trên MariaDB: BaseEntity UUID, soft-delete deleted=0, tránh N+1, transaction & PagedData."
---

# JPA Patterns (MariaDB + Hibernate 7)

## Khóa chính & soft delete (từ core BaseEntity)
- `BaseEntity.id` là **UUID** (UUID v7, sinh ở `@PrePersist`), cột `VARCHAR(36)`. Repository PHẢI là `JpaRepository<Entity, UUID>`.
- Soft delete dùng trường **`deleted`** (Boolean). Entity gắn:
  ```java
  @SQLRestriction("deleted = 0")
  @SQLDelete(sql = "UPDATE <table> SET deleted = 1 WHERE id = ? AND deleted = 0")
  ```
  KHÔNG dùng `is_delete` (kiểu Oracle cũ). Trên MariaDB cột `deleted` map `TINYINT/BIT`, điều kiện `deleted = 0`.
- KHÔNG đặt `columnDefinition = "VARCHAR2(...)"` (Oracle-only) — dùng `length = N` để portable.

## Tránh N+1
- Quan hệ mặc định `LAZY`. Khi cần nạp kèm: `@EntityGraph(attributePaths = {...})` hoặc `JOIN FETCH`.
- KHÔNG query trong vòng `for`. Dùng `findAllById(ids)` / `IN (:ids)` / JOIN.
- Query chỉ select cột cần dùng (projection) cho danh sách lớn.

```java
@Query("SELECT s FROM SampleEntity s WHERE " +
       "(:name IS NULL OR LOWER(s.name) LIKE LOWER(CONCAT('%', :name, '%'))) AND " +
       "(:status IS NULL OR s.status = :status)")
Page<SampleEntity> searchSamples(@Param("name") String name, @Param("status") String status, Pageable pageable);
```

## Transaction
- `@Transactional` ở tầng service impl. Đọc thuần: `@Transactional(readOnly = true)`.
- Sort theo **tên field thật** của entity (`createdAt`, `updatedAt`), KHÔNG `createdDate`/`updatedDate` (sai → `UnknownPathException`).

## Phân trang (1-based API → PagedData)
```java
Pageable p = PageRequest.of(page - 1, pageSize, Sort.by(Sort.Direction.DESC, "createdAt"));
return PagedData.<SampleDTO>builder()
        .elementList(pg.getContent().stream().map(mapper::toDTO).toList())
        .totalElements(pg.getTotalElements()).totalPages(pg.getTotalPages())
        .pageNo(page).elementPerPage(pageSize).build();
```

## DDL cho demo
- Dev/demo: `spring.jpa.hibernate.ddl-auto=update` để Hibernate tự tạo bảng trên MariaDB.
- Prod: dùng migration (Liquibase) — KHÔNG `ddl-auto=update`.

## Chuẩn Liquibase SQL Changelog (Tương thích kép MariaDB & H2 Test)
- **Preconditions**: Luôn dùng `SCHEMA()` thay vì `DATABASE()` trong `-- precondition-sql-check expectedResult:0` (ví dụ: `WHERE TABLE_SCHEMA = SCHEMA()`) để chạy đúng trên cả MariaDB và H2 in-memory.
- **ALTER TABLE đơn mệnh đề**: Không gộp nhiều `ADD COLUMN ... COMMENT ...` trong một lệnh `ALTER TABLE` duy nhất vì H2 `MODE=MySQL` sẽ báo lỗi cú pháp (`[42000-240]`). Bắt buộc tách thành từng câu lệnh `ALTER TABLE <table> ADD COLUMN ...;` riêng biệt kèm precondition kiểm tra cột.
- **Đồng bộ độ dài cột Snapshot & Ràng buộc toàn vẹn**:
  - Các cột snapshot trên bảng con phải khớp chính xác độ dài với cột tương ứng trên bảng gốc.
  - Đầy đủ ràng buộc `CHECK` (`ck_*` cho enum/status/số tiền $\ge 0$/khoảng ngày), `FOREIGN KEY` (`fk_*` từ bảng con về bảng cha), `UNIQUE (parent_id, sequence_no)` và các composite index phục vụ tra cứu/xóa mềm.

## Checklist review JPA
- [ ] Repository khóa `UUID`, service `UUID.fromString(id)` cho id từ path
- [ ] Soft delete bằng `deleted` + `@SQLRestriction`/`@SQLDelete`
- [ ] Không `columnDefinition` Oracle (`VARCHAR2`, `NUMBER`)
- [ ] Không N+1 (no query-in-loop, dùng JOIN/EntityGraph)
- [ ] Sort/filter theo field thật của entity
- [ ] `@Transactional(readOnly=true)` cho read; ghi có `@Transactional`
