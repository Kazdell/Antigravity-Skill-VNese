---
name: design-patterns
description: >-
  Mẫu thiết kế thực dụng (Builder, Factory, Strategy, Template Method,
  Decorator/Middleware), ranh giới DDD (Bounded Context, Aggregate, Value Object,
  ACL) và cảnh báo chống Patternitis khi thiết kế hoặc refactor mã nguồn.
---

# /design-patterns — Pragmatic Design Patterns & DDD Guardrails

## 1. Bảng Chọn Pattern Thực Dụng

| Bài toán | Pattern | Cách áp dụng trong dự án |
| --- | --- | --- |
| Tạo đối tượng nhiều tham số / cấu hình phức tạp | **Builder / Functional Options** | Dùng Builder macro/generator hoặc Options struct cho DTO, `PagedData`, cấu hình xuất báo cáo. |
| Tạo response hoặc lỗi chuẩn | **Factory / Static Constructor** | Dùng hàm khởi tạo chuẩn của thư viện Core (`BaseResponse::ok(...)`, `IdResponse.of(...)`, `AppError::not_found(...)`), không tự tạo thủ công mỗi nơi một kiểu. |
| Khung xử lý cố định, bước con tùy biến | **Template Method / Trait Default** | Đặt luồng khung ở Base Service / Trait mặc định (như gửi sự kiện kèm prefix môi trường, xử lý retry), chỉ override phần đặc thù. |
| Hoán đổi thuật toán theo loại nghiệp vụ lúc chạy | **Strategy** | Định nghĩa interface/trait chung (ví dụ `ExportStrategy`, `PaymentProcessor`) và chọn theo điều kiện `supports(type)` để tuân thủ Open-Closed Principle (OCP). |
| Bổ sung hành vi cắt ngang (logging, lock, authz) | **Decorator / Middleware / Aspect** | Tách khỏi logic nghiệp vụ qua Middleware, Tower Layer, Action Filter hoặc AOP (`@DistributedLock`, `@PreAuthorize`). |

---

## 2. Ranh Giới DDD & Chống Patternitis (6 Quy Tắc Bảo Vệ)

Áp dụng khi dự án tổ chức theo miền nghiệp vụ (domain modules, aggregates, bounded contexts):

| Quy tắc | Dấu hiệu vi phạm | Hướng chuẩn hóa |
| --- | --- | --- |
| `ubiquitous-language` | Dùng tên chung chung (`data`, `item`, `manager`) dù miền nghiệp vụ đã có thuật ngữ rõ. | Đổi sang đúng tên miền nhất quán giữa code, DTO và tài liệu. |
| `bounded-context-violation` | Module A truy cập thẳng entity/bảng/internal của module B. | Giao tiếp qua Public API / Port interface / Domain Event; dùng **Anti-Corruption Layer (ACL)** khi chuyển đổi mô hình ngoài. |
| `aggregate-integrity-bypass` | Code bên ngoài sửa trực tiếp trạng thái con của Aggregate mà không đi qua Aggregate Root. | Đóng kín setter; mọi thay đổi trạng thái đi qua method có kiểm tra bất biến trên Root. |
| `value-object-mutability` | Value Object (`Money`, `DateRange`, `Email`) cho phép mutate hoặc so sánh theo tham chiếu. | Làm bất biến (`record`/`readonly`/struct) và so sánh theo giá trị. |
| `domain-logic-in-adapters` | Nhét quy tắc tính toán/nghiệp vụ vào Controller, HTTP handler hoặc Repository adapter. | Đưa luật nghiệp vụ về Domain Service/Entity; giữ adapter mỏng. |
| `patternitis-guard` | Dựng Strategy + Factory + Registry cho 1 nhánh `if`, hoặc tạo interface chỉ có duy nhất 1 implementation "phòng tương lai". | Xóa lớp trung gian thừa; viết hàm phẳng trực tiếp cho tới khi có $\ge 2$ nhánh mở rộng thực tế. |

---

## 3. Nguyên Tắc Cốt Lõi (Karpathy Simplicity First)

- **Không Over-Engineer**: Chỉ dùng pattern khi có nhu cầu mở rộng thực tế ($\ge 2$ nhánh triển khai hoặc tái sử dụng xuyên phân hệ). Nếu logic chỉ dùng 1 nơi, viết hàm phẳng trực tiếp.
- **Tận dụng Pattern Sẵn Có của Core**: Luôn ưu tiên sử dụng các lớp cơ sở, middleware và helper đã có trong thư viện Core của dự án trước khi tự viết mới.
