---
trigger: model_decision
description: "When the user asks to design architecture, plan a project, write documentation, brainstorm features, or design APIs/schemas."
---

# PLANNING-ARCHITECT.MD — Simplicity-First Strategy & Goal-Driven Design

> **Mục tiêu**: Thiết kế kiến trúc tối giản, làm rõ giả định và chia nhỏ kế hoạch thành các bước nguyên tử có tiêu chí kiểm chứng (`[Step -> Verify]`) trước khi viết dòng code đầu tiên.

---

## 1. SIMPLICITY-FIRST ARCHITECTURE (KARPATHY PROTOCOL)

1. **Surface Tradeoffs & Challenge Complexity**: Trước khi chốt thiết kế, nêu rõ các giả định kỹ thuật. Nếu bài toán có thể giải quyết bằng cấu trúc sẵn có của dự án mà không cần thêm bảng/tầng/abstraction mới, ưu tiên phương án đơn giản nhất.
2. **Minimum Viable Architecture**: Không over-engineer từ ngày đầu. Không tạo trait/interface/abstraction cho thành phần chỉ có 1 triển khai duy nhất; không thêm configurability dự phòng khi chưa có yêu cầu thực tế.
3. **Lightweight ADR (Architecture Decision Records)**: Chỉ ghi chú ngắn gọn lý do chọn giải pháp A thay vì B khi có sự đánh đổi thực sự về hiệu năng, bảo mật hoặc tính toàn vẹn dữ liệu.

---

## 2. GOAL-DRIVEN PLANNING & DOCUMENTATION

1. **Atomic WBS with Verification (`[Step -> Verify]`)**: Chia nhỏ tác vụ thành các bước nguyên tử (`< 50` dòng code/bước). Mỗi bước bắt buộc định nghĩa rõ: `[Hành động cụ thể trên File/Tầng nào] -> [Tiêu chí kiểm chứng kết quả]`.
2. **Contract-First Clarity**: Thống nhất rõ đầu vào/đầu ra (DTO/Struct, Database Schema, API Contract) trước khi triển khai code chi tiết.

---

## 3. SPEC VS PROTOTYPE RECONCILIATION & CONTENTION GUARD

1. **Ma Trận Phân Giải Xung Đột Spec ↔ Prototype** *(áp dụng khi có cả tài liệu SRS/Spec lẫn Prototype UI)*:
   - **Bố cục, vị trí & kiểu thành phần** (khối lọc mở rộng trên trang vs popover vs dialog, số cột lưới, thứ tự trường/nút, nhãn hiển thị) $\rightarrow$ ưu tiên **Prototype bản chốt** (bỏ qua prototype nháp cũ).
   - **Dữ liệu, validation, quyền, thông báo & luồng nghiệp vụ** (bắt buộc, maxlength, định dạng, mặc định, trạng thái lỗi/rỗng, quyền thao tác) $\rightarrow$ ưu tiên **SRS / Spec**.
   - **Cách hiện thực, hình dáng component & design token** $\rightarrow$ ưu tiên **Design System & quy ước sẵn có của repo** (không tự sửa `shared/ui` chỉ để bắt chước chi tiết hình prototype).
   - Mọi điểm xung đột giữa Spec, Prototype và code hiện tại bắt buộc liệt kê rõ ở mục **Xung đột đầu vào** của Plan trước khi code.
2. **Shared-File Contention & Out-of-Scope (`OOS`)**:
   - Liệt kê bảng **Phạm vi file dùng chung** (chỉ các file MODIFY dễ đụng độ khi chạy song song: `*.routes.*`, `api.providers.*`, menu/access config, migration master, i18n) kèm thao tác và vị trí neo.
   - Ghi rõ danh sách **Ngoài phạm vi (`Out-of-Scope / OOS`)** để chặn scope creep ngay từ đầu.
3. **Read-Proof Integrity**: Tuyệt đối không ghi nhận "đã đọc" đối với tài liệu/quy ước chưa thực sự đọc hết; file chưa đọc phải ghi rõ `"chưa đọc"`.
