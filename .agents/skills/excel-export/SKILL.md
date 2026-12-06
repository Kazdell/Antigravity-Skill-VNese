---
name: excel-export
description: "Xuất Excel (.xlsx) Java/Core: DynamicExportColumn + DynamicExportUtils (Carbone) & ExcelUtils (@ExcelColumn)."
---

# /excel-export — Excel & Dynamic Report Export

Hướng dẫn chuẩn cho 2 cơ chế xuất file Excel (`.xlsx`) trong các phân hệ.

## 1. Cơ chế Dynamic Export (`DynamicExportColumn<T>` + `DynamicExportUtils`) — *Ưu tiên cho Báo cáo Động*

1. **Định nghĩa Enum Cột (`implements DynamicExportColumn<T>`)**:
   - Khai báo `key`, `titleKey` (i18n message key), `width`, `align`, và `Extractor<T>` (lambda rút trích dữ liệu từ DTO/Record ngữ cảnh).
   - Tuyệt đối không hardcode chuỗi tiêu đề tiếng Việt trực tiếp nếu đã có i18n key.
2. **Xử lý Null-Safe & Format**:
   - Sử dụng `static import` hàm `safeGet` của utility định dạng báo cáo trong dự án (`safeGet(response, r -> r.getField())`) thay vì viết toán tử 3 ngôi `response != null ? response.getField() : null` lặp lại.
   - Đưa các chuỗi đơn vị tính, định dạng hoặc đường dẫn template vào class Constant dùng chung của phân hệ.
3. **Render Báo cáo**:
   - Sử dụng `DynamicExportUtils.buildPayload(...)` và `DynamicExportUtils.renderReport(...)` để kết xuất file báo cáo theo template.

---

## 2. Cơ chế Core `ExcelUtils` (`@ExcelColumn` + `SheetData`) — *Cho Danh sách Đơn giản*

1. **DTO Export**:
   ```java
   @Getter @Setter @Builder @AllArgsConstructor @NoArgsConstructor
   public class SampleExportDTO {
       @ExcelColumn(col = 0, type = ColCellType._INTEGER, title = "STT", width = 2000, style = "CENTER")
       private Long stt;
       @ExcelColumn(col = 1, type = ColCellType._STRING, title = "Mã", width = 4000)
       private String code;
   }
   ```
   *(Lưu ý: `ColCellType` hợp lệ gồm `_STRING`, `_DATE`, `_DOLLARS`, `_DOUBLE`, `_INTEGER`, `_FORMULA`).*
2. **Service & Controller**:
   - Service tạo `List<SheetData>` và gọi `ExcelUtils.exportLargeData(sheets, templatePath)`.
   - Controller trả `ResponseEntity<ByteArrayResource>` kèm header `HttpHeaders.CONTENT_DISPOSITION` (đây là trường hợp duy nhất Controller dùng `ResponseEntity`).
