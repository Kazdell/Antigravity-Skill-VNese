---
name: status
description: "Kiểm tra nhanh toàn cảnh workspace: nhánh Git, diff chưa commit, Swarm/Background Tasks & bước tiếp."
---

# /status — Workspace, Swarm & Session Status

Tổng hợp nhanh trạng thái dự án và các tác vụ đang chạy trong phiên làm việc.

## Quy Trình Kiểm Tra Nhanh

1. **Trạng Thái Mã Nguồn (Git)**:
   - Chạy `git status --short` và `git log -n 3 --oneline` (nếu đang mở Git repo).
2. **Trạng Thái Phiên & Đội Hình (Nếu Có)**:
   - Kiểm tra các background tasks (`manage_task{Action: "list"}`), hoặc trạng thái Swarm (`swarm{action: "status"}`) **chỉ khi** phiên hiện tại đang có `/swarm` hoạt động.
   - Đọc tài liệu `handover-*.md` hoặc `implementation_plan.md` gần nhất nếu có.
3. **Báo Cáo 3 Ý Ngắn Gọn**:
   - **Hiện trạng nhánh & file đang sửa dở**.
   - **Trạng thái các tác vụ nền / Swarm / phiên phân tích**.
   - **Bước ưu tiên tiếp theo (Next Step)**.
