---
name: plan
description: "Architecture plan, Blast Radius, Collision Filter & WBS (<50L). T: lập kế hoạch, plan."
---

# /plan — Architecture Design & Atomic Implementation Plan

Lập kế hoạch kỹ thuật rõ ràng trước khi sửa code lớn hoặc refactor đa phân hệ.

## Nguyên Tắc Cốt Lõi
1. **No Code Mutation During Planning**: Chỉ đọc khảo sát mã nguồn (`read_file`, grep), tuyệt đối chưa sửa file dự án cho đến khi User duyệt kế hoạch.
2. **Socratic Gate**: Nếu yêu cầu còn điểm mơ hồ về kiến trúc hoặc ràng buộc, hỏi tối đa 2–3 câu ngắn gọn trước khi chốt.
3. **3-Tier Teamwork Allocation**: Xác định rõ kế hoạch chạy ở Tầng 0 (Direct), Tầng 1 (Swarm Scouts `Hydrogen Low`) hay Tầng 2 (Native Swarm `Hydrogen Low/Medium` với danh sách workers dự kiến; cấm `invoke_subagent`/`run_workflow`).
4. **Read-Proof & Conflict Clarity**: Không ghi "đã đọc" với tài liệu chưa đọc hết; khi có cả Spec/SRS và Prototype UI, áp dụng ma trận ưu tiên (*Bố cục/kiểu thành phần* $\rightarrow$ Prototype chốt; *Dữ liệu/Validation/Quyền* $\rightarrow$ Spec; *Component/Token* $\rightarrow$ Design System repo).
5. **Goldfish Spec Gate (Chống Tự Khen — `> 5` files / Kiến Trúc Lớn)**: Trước khi chốt plan/spec lớn, chạy `/audit goldfish` qua Native Swarm không `fork` (hoặc `/egm-review` cho Design Doc chính thức) để kiểm tra Paraphrase-First & phơi bày giả định ẩn từ lịch sử chat.

## Cấu Trúc Kế Hoạch Chuẩn (Ghi Vào Artifact `implementation_plan.md`)

```markdown
# Implementation Plan: [Tên Tính Năng / Mục Tiêu]

## 1. Phạm Vi Ảnh Hưởng & Kiến Trúc (Blast Radius)
- **Phân hệ & Files bị tác động**: [Danh sách kèm link file]
- **Schema / API / Boundary Contract**: [Các thay đổi giao diện giao tiếp]
- **Phương án Điều phối**: [Direct / Swarm Scouts (Low) / Native Swarm (Low+Medium)]
- **Rào chắn Ngoài phạm vi (`Out-of-Scope / OOS`)**: [Những gì cố ý KHÔNG làm]

## 2. Phạm Vi File Dùng Chung (Shared-File Contention — nếu có)
| Repo | Đường dẫn đầy đủ | Thao tác (Additive / Modify) | Vị trí neo & Nội dung đổi | Task |
| --- | --- | --- | --- | --- |
*(Chỉ liệt kê file điểm nóng dễ conflict giữa các nhánh/worker song song: `*.routes.*`, `api.providers.*`, menu/access, migration master, `messages_*`)*

## 3. Xung Đột Đầu Vào (Spec ↔ Prototype — nếu có UI)
| Màn hình / Thành phần | Prototype chốt | Spec / SRS | Quyết định & Căn cứ |
| --- | --- | --- | --- |

## 4. Phân Rã Các Bước Nguyên Tử (Atomic Tasks)
- [ ] **Bước 1**: [Data / Schema / Config] (< 50 dòng)
- [ ] **Bước 2**: [Core Logic / Service]
- [ ] **Bước 3**: [API / UI Integration]

## 5. Kế Hoạch Kiểm Chứng (Verification Plan)
- Lệnh kiểm tra biên dịch / lint / scoped test cụ thể (1 lệnh duy nhất ở cuối).
```
