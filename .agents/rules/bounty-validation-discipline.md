---
trigger: model_decision
description: "When validating security findings, triaging leads, scoring severity, or writing bug bounty / security assessment reports"
---

# bounty-validation-discipline.md — Kỷ luật Xác minh & Chống False Positive

## 1. PART 0 — KHÓA CHẾ ĐỘ KIỂM THỬ (MODE CONFIRMATION)
- Luôn xác định rõ loại hình đánh giá ở dòng đầu ghi chú phiên:
  - **Bug Bounty (mặc định khi chưa rõ)**: Chỉ báo cáo lỗ hổng chứng minh được tác động thực tế; loại bỏ lỗi vệ sinh cấu hình đơn lẻ (missing headers, EoL, stack trace không có tác động).
  - **WAPT / Internal Audit**: Chấp nhận cả phát hiện cấu hình/tuân thủ theo đúng Scope of Work.
  - **Authorized External Assessment**: Ghi nhận thêm bề mặt tiếp xúc và trạng thái phòng thủ tích cực.

## 2. 4 QUY TẮC CHỐNG FALSE POSITIVE BẮT BUỘC
1. **Marker Discipline**: Chuỗi đánh dấu kiểm thử phản xạ/OOB phải là chuỗi ngẫu nhiên ≥ 8 ký tự không trùng từ tiếng Anh thông dụng; luôn kiểm tra phản hồi baseline trước khi kết luận phản xạ.
2. **Body-Diff Rule**: Tuyệt đối không kết luận vượt qua kiểm soát truy cập chỉ dựa vào mã trạng thái HTTP (`200` vs `403`). Bắt buộc so sánh nội dung phản hồi thực tế với baseline.
3. **Statistical-Sample Rule**: Mọi kết luận dựa trên chênh lệch thời gian phản hồi phải đo tối thiểu `n >= 10` mẫu xen kẽ ngẫu nhiên giữa nhóm đối chứng và nhóm thử nghiệm, với độ lệch trung bình `>= 2 sigma`.
4. **Shell-Loop Ban (> 5 lần lặp)**: Mọi chuỗi kiểm tra lặp trên 5 mục phải viết bằng Python có `try/except` và đếm số lượng phản hồi thực nhận, tránh lỗi nuốt biến của shell loop.

## 3. CÁC CỔNG CHẶN CHẤT LƯỢNG TRƯỚC KHI VIẾT BÁO CÁO
1. **Layer-Ordering Trap**: Không kết luận thiếu xác thực chỉ vì nhận lỗi `400 Validation Error` khi gửi body sai cú pháp. Luôn gửi lại một payload JSON tối thiểu hợp lệ (`{}`) để xác định tầng Auth chạy trước hay sau tầng Validate.
2. **7-Question Gate**: Chạy tuần tự 7 câu hỏi sàng lọc (tái hiện thực tế, thuộc danh mục chấp nhận, tài sản in-scope, không đòi đặc quyền bất khả thi, chưa phải hành vi dự kiến/đã biết, chứng minh được tác động thật, không thuộc danh sách Never-Submit). Một câu `NO` → dừng ngay phát hiện đó và chuyển sang hạng mục kế tiếp.
3. **Multi-Tool Reproduction Bar (Critical/High)**: Mọi phát hiện mức `High`/`Critical` phải được tái hiện nhất quán bằng ít nhất 2 công cụ độc lập (ví dụ `curl` + Python `requests` hoặc proxy repeater).
4. **Zero Theoretical Language**: Cấm dùng cụm từ suy đoán (*"could potentially"*, *"may allow"*, *"có thể về mặt lý thuyết"*) trong báo cáo. Chỉ báo cáo những gì đã chứng minh được trực tiếp.
