---
name: document
description: >-
  Viết và đồng bộ tài liệu kỹ thuật khớp 100% mã nguồn thực tế: Doc comments
  (Rustdoc/XML Docs/JSDoc/Docstrings), OpenAPI/Swagger annotations và tài liệu
  kiến trúc Markdown.
---

# /document — Technical Documentation & API Specification

Đồng bộ hóa tài liệu hàm, đặc tả API và sơ đồ kiến trúc dựa trên mã nguồn thực tế.

## Quy Tắc Thực Hiện

1. **Đọc Code Thật Trước Khi Viết (`read_file`)**:
   - Đảm bảo tên bảng, trường DTO, kiểu trả về và mã lỗi HTTP khớp tuyệt đối với code hiện hành (không suy diễn).
2. **Doc Comments Trên Mã Nguồn**:
   - Bổ sung docstrings ngắn gọn, súc tích (`///`, `/** ... */`, `"""..."""`) cho public API và hàm nghiệp vụ phức tạp; **giữ nguyên** các comment hợp lệ sẵn có.
3. **Đặc Tả API (OpenAPI / Schema)**:
   - Cập nhật annotation chuẩn của dự án (`#[utoipa::path]`, `@Operation`, `[ProducesResponseType]`, FastAPI schema).
4. **Tài Liệu Kiến Trúc**:
   - Trình bày bằng Markdown gọn sạch kèm sơ đồ Mermaid hợp lệ khi mô tả luồng dữ liệu.
