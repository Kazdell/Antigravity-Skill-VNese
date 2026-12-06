---
trigger: model_decision
description: "Design architecture, plan projects, write specs/docs, or design APIs/schemas."
---

# PLANNING & ARCHITECTURE

1. **Simplicity-First (Karpathy)**: Nêu rõ giả định & tradeoffs; ưu tiên cấu trúc sẵn có thay vì thêm bảng/tầng mới. Cấm tạo trait/interface/abstraction cho 1 triển khai duy nhất hoặc cấu hình dự phòng chưa yêu cầu. Chỉ ghi ADR ngắn khi có đánh đổi thực sự (perf/security/data integrity).
2. **Atomic WBS & Contract-First**: Thống nhất DTO/Struct/DB Schema/API Contract trước khi code. Chia thành bước `< 50` dòng theo format `[Hành động File/Tầng] -> [Tiêu chí kiểm chứng]`.
3. **Ma trận xung đột Spec ↔ Prototype** (khi có cả hai):
   - Bố cục, vị trí/loại component, lưới, nhãn $\rightarrow$ theo **Prototype bản chốt**.
   - Dữ liệu, validation, quyền, thông báo, luồng nghiệp vụ $\rightarrow$ theo **SRS/Spec**.
   - Cách hiện thực, component gốc & token $\rightarrow$ theo **Design System & quy ước repo**.
   - Mọi xung đột giữa Spec, Prototype và code hiện tại phải liệt kê trong mục **Xung đột đầu vào** trước khi code.
4. **Contention, OOS & Read-Proof**: Liệt kê bảng file dùng chung dễ đụng (`*.routes.*`, `api.providers.*`, menu/access, migration master, i18n), mục **Out-of-Scope (OOS)**, và tuyệt đối không đánh dấu "đã đọc" với tài liệu chưa đọc hết (ghi `"chưa đọc"`).
