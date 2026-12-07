---
name: create
description: "Xây dựng tính năng mới/tái tạo module phân tầng sạch (Data -> Repo -> DTO -> Service -> Handler/UI) kèm verify biên dịch."
---

# /create — Clean-Room Feature & Module Implementation

Hướng dẫn xây dựng tính năng mới theo chuẩn tối giản (YAGNI / Karpathy Protocol) từ kế hoạch đã duyệt.

## Luồng Thực Thi 5 Bước

1. **Data Model / Schema / Protocol Struct**:
   - Khai báo model dữ liệu, migration CSDL (nếu đã được User duyệt) hoặc cấu trúc gói tin gọn gàng, đúng kiểu dữ liệu.
2. **Repository / Data Access / Parser Layer**:
   - Viết tầng truy vấn tối ưu (tránh N+1 query) hoặc bộ giải mã dữ liệu an toàn biên bộ nhớ.
3. **DTO & Boundary Validation**:
   - Tách DTO giao tiếp khỏi model nội bộ; validate dữ liệu **1 lần duy nhất tại biên API/Input**.
4. **Domain Service / Core Logic**:
   - Hiện thực hóa nghiệp vụ bằng code chuẩn mực (idiomatic) của ngôn ngữ đích. Tái sử dụng tiện ích sẵn có trong codebase thay vì viết trùng lặp.
   - **Tối ưu dựa trên Profile (`>= 2%` Hotspot) & Tách Pure Core**: Không tối ưu sớm hoặc port sang native/Rust khi chưa profile trên workload thật; bỏ qua điểm nóng `< 2%` tổng thời gian chạy, và tách logic tính toán thuần (*pure functions*, không I/O/global state) ra module riêng để dễ kiểm chứng Golden I/O hoặc tối ưu độc lập.
5. **Controller / Handler / UI Integration & Compile Check**:
   - Nối vào route/UI của dự án.
   - Nếu sửa `> 5` files đa phân hệ (BE + FE), phối hợp qua `/orchestrate` bằng `swarm` (`workspace: "share"`, pin `Gemini 4 Hydrogen (Medium)` cho authors/verifier; cấm `invoke_subagent`/`run_workflow`).
   - Chạy **1 lệnh kiểm tra biên dịch nhanh ở cuối** tại phân hệ vừa sửa để đảm bảo `0 errors`.
