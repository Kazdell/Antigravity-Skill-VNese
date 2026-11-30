---
name: handover
description: >-
  Đóng gói trạng thái phiên làm việc hiện tại (Git status đa repo, các module đã
  sửa/kiểm chứng, quyết định kiến trúc hoặc sổ cái Offset/Evidence RE) thành tài
  liệu bàn giao chuẩn kèm prompt khởi tạo phiên chat mới sạch ngữ cảnh.
---

# /handover — Universal Session Handover & Clean-Context Continuity

Đóng gói toàn bộ tiến độ khi phiên hội thoại đã dài (thay vì `/compact` nhiều lần làm loãng chi tiết) để chuyển sang cửa sổ chat mới với ngữ cảnh tinh gọn 100%.

---

## 1. Quy Trình Thực Hiện (3 Bước)

1. **Thu Thập Trạng Thái Thực Tế (Batch 1 Lượt)**:
   - Kiểm tra `git status --short` và nhánh hiện tại của repo (hoặc từng sub-repo đã chạm vào nếu là workspace đa repo như `D:\QLKHDT`).
   - Nếu đang ở phiên Dịch ngược / Modding: đóng sạch các kết nối phân tích đang mở và đối chiếu `OFFSETS_DICTIONARY.md` / `evidence_id` đã xác minh.
2. **Ghi Tài Liệu `handover-YYYY-MM-DD.md`**:
   - Ghi vào thư mục Artifact của phiên hiện tại (hoặc `docs/handover/handover-YYYY-MM-DD.md` nếu dự án có sẵn quy ước lưu nội bộ).
3. **Xuất Prompt Khởi Tạo Phiên Mới**:
   - In đoạn prompt ngắn gọn ở cuối phản hồi kèm đường dẫn tuyệt đối tới file `handover-YYYY-MM-DD.md` để User copy sang cuộc trò chuyện mới.

---

## 2. Khung Nội Dung Chuẩn (`handover-YYYY-MM-DD.md`)

```markdown
# Handover YYYY-MM-DD — [Tên Dự Án / Tính Năng]

## 1. Bối Cảnh & Trạng Thái Môi Trường
- **Workspace / Sub-repos tác động**: `[đường dẫn + tên nhánh Git]`
- **Trạng thái Build / Test gần nhất**: `[PASS / Đang dở tại ...]`

## 2. Hạng Mục Đã Hoàn Thành & Quyết Định Kiến Trúc
- `[File / API / Module]`: Tóm tắt thay đổi chính & hợp đồng dữ liệu đã chốt.
- *(Nếu là RE / Modding)* **Verified Evidence / Offsets**: `Track`, `VA/RVA`, `AOB Signature`, phân loại `Observed` vs `Inferred`.

## 3. Việc Đang Dở & Hàng Đợi Tiếp Theo (Next Steps Queue)
1. **[ƯU TIÊN 1]** [Bước cụ thể cần làm ngay khi mở phiên mới + file:line]
2. **[ƯU TIÊN 2]** [Bước kế tiếp]
3. **[LƯU Ý / RỦI RO]** [Điểm nghẽn hoặc ràng buộc không được vi phạm]
```

---

## 3. Mẫu Prompt Copy Sang Chat Mới

```markdown
> Tiếp tục công việc dự án **[Tên Dự Án]**. Hãy dùng `read_file` đọc tài liệu bàn giao tại `[Đường dẫn tuyệt đối tới handover-YYYY-MM-DD.md]` và thực hiện ngay hạng mục **[ƯU TIÊN 1]** trong phần Next Steps Queue.
```
