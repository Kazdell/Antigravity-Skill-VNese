---
name: plan
description: >-
  Thiết kế kiến trúc, đánh giá phạm vi ảnh hưởng (Blast Radius) và phân rã công
  việc thành các bước nguyên tử (< 50 dòng code/bước) trước khi thực thi.
---

# /plan — Architecture Design & Atomic Implementation Plan

Lập kế hoạch kỹ thuật rõ ràng trước khi sửa code lớn, refactor đa phân hệ hoặc dịch ngược.

## Nguyên Tắc Cốt Lõi
1. **No Code Mutation During Planning**: Chỉ đọc khảo sát mã nguồn (`read_file`, grep), tuyệt đối chưa sửa file dự án cho đến khi User duyệt kế hoạch.
2. **Socratic Gate**: Nếu yêu cầu còn điểm mơ hồ về kiến trúc hoặc ràng buộc, hỏi tối đa 2–3 câu ngắn gọn trước khi chốt.
3. **3-Tier Teamwork Allocation**: Xác định rõ kế hoạch sẽ chạy ở Tầng 0 (Direct), Tầng 1 (Scouts), hay Tầng 2 (Native Swarm với danh sách workers dự kiến).

## Cấu Trúc Kế Hoạch Chuẩn (Ghi Vào Artifact `implementation_plan.md`)

```markdown
# Implementation Plan: [Tên Tính Năng / Mục Tiêu]

## 1. Phạm Vi Ảnh Hưởng & Kiến Trúc (Blast Radius)
- **Phân hệ & Files bị tác động**: [Danh sách kèm link file]
- **Schema / API / Boundary Contract**: [Các thay đổi giao diện giao tiếp]
- **Phương án Điều phối**: [Direct / Scouts / Native Swarm]

## 2. Phân Rã Các Bước Nguyên Tử (Atomic Tasks)
- [ ] **Bước 1**: [Data / Struct / Config] (< 50 dòng)
- [ ] **Bước 2**: [Core Logic / Service]
- [ ] **Bước 3**: [API / UI Integration]

## 3. Kế Hoạch Kiểm Chứng (Verification Plan)
- Lệnh kiểm tra biên dịch / scoped test cụ thể sau khi hoàn tất.
```
