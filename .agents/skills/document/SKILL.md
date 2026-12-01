---
name: document
description: >-
  Viết và đồng bộ tài liệu kỹ thuật khớp 100% mã nguồn thực tế: Doc comments
  (Rustdoc/XML Docs/JSDoc/Docstrings), OpenAPI/Swagger annotations, tài liệu
  kiến trúc Markdown và Blueprint tự động sinh README.md chuẩn.
---

# /document — Technical Documentation, API Spec & README Blueprint

Đồng bộ hóa tài liệu hàm, đặc tả API, sơ đồ kiến trúc và `README.md` dựa hoàn toàn trên mã nguồn thực tế.

---

## 1. Quy Tắc Thực Hiện Cốt Lõi

1. **Đọc Code Thật Trước Khi Viết (`read_file`)**:
   - Đảm bảo tên bảng, trường DTO, kiểu trả về, mã lỗi HTTP, phiên bản thư viện và lệnh chạy khớp 100% với mã nguồn hiện hành (tuyệt đối không suy diễn).
2. **Doc Comments Trên Mã Nguồn**:
   - Bổ sung docstrings ngắn gọn, súc tích (`///`, `/** ... */`, `"""..."""`) cho public API và hàm nghiệp vụ phức tạp; **giữ nguyên** các comment hợp lệ sẵn có.
3. **Đặc Tả API (OpenAPI / Schema)**:
   - Cập nhật annotation chuẩn của dự án (`#[utoipa::path]`, `@Operation`, `[ProducesResponseType]`, FastAPI schema). Khi cần sinh hợp đồng REST mới, kiểm định spec drift / breaking changes hoặc parse toàn bộ routes/schemas thành tài liệu API Reference, dùng [../api-contract/SKILL.md](../api-contract/SKILL.md).
4. **Tài Liệu Kiến Trúc**:
   - Trình bày bằng Markdown gọn sạch kèm sơ đồ Mermaid hợp lệ khi mô tả luồng dữ liệu.
5. **Khử Văn Phong AI Cho Tài Liệu Hướng Người Dùng**:
   - Khi viết hoặc cập nhật `README.md`, release notes, hướng dẫn sử dụng hoặc tài liệu giới thiệu hướng người đọc, rà lại văn phong qua [../humanize-writing/SKILL.md](../humanize-writing/SKILL.md) (chế độ `embedded`, giữ nguyên code block, đường dẫn và số liệu thực tế).

---

## 2. Blueprint Sinh `README.md` Chuẩn (Auto-Discovery)

Khi được yêu cầu tạo mới hoặc làm mới `README.md` cho một repository, **tự động quét nguồn sự thật của dự án** trước khi viết:
- Manifest & dependencies: `package.json`, `pom.xml`, `build.gradle*`, `Cargo.toml`, `pyproject.toml`, `*.csproj`, `go.mod`.
- Tài liệu & quy ước sẵn có: `.agents/rules/`, `docs/`, `CONTRIBUTING.md`, `LICENSE`, file cấu hình CI (`.github/workflows/`, `.gitlab-ci.yml`), `Dockerfile`/`docker-compose.yml`.

Xây dựng `README.md` gọn rõ, tập trung vào điều lập trình viên mới cần biết, gồm **10 phần chuẩn** (bỏ qua mục nào không áp dụng thay vì bịa):

1. **Tên Dự Án, Mô Tả & Badges**: Mục tiêu cốt lõi trong 2–3 câu + badges thật (build/version/license nếu có).
2. **Công Nghệ Sử Dụng (Tech Stack)**: Ngôn ngữ, framework và phiên bản trích trực tiếp từ manifest.
3. **Kiến Trúc Tổng Quan**: Tóm tắt ranh giới tầng/module chính + sơ đồ Mermaid gọn (nếu đa thành phần).
4. **Yêu Cầu Hệ Thống & Bắt Đầu Nhanh (Getting Started)**: Prerequisites, cài đặt, biến môi trường (`.env.example`) và lệnh chạy local đã kiểm chứng.
5. **Cấu Trúc Thư Mục**: Cây thư mục 2 cấp nêu vai trò từng nhánh chính.
6. **Tính Năng Chính**: Liệt kê các khả năng thực sự có trong mã nguồn.
7. **Quy Trình Phát Triển & Quy Ước (Workflow & Standards)**: Nhánh Git, Conventional Commits, linter/formatter và quy chuẩn code chính.
8. **Kiểm Thử (Testing)**: Chiến lược test và lệnh chạy unit/integration/E2E thật.
9. **Đóng Góp (Contributing)**: Hướng dẫn mở PR/MR và liên kết tới tài liệu chi tiết trong `docs/`.
10. **Giấy Phép (License)**: Trích đúng giấy phép trong tệp `LICENSE`.
