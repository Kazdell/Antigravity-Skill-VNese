---
name: bb-chain-builder
description: >-
  Kỹ thuật phân tích mở rộng và ghép chuỗi lỗ hổng A -> B -> C (Cluster Hunting)
  nhằm đánh giá đầy đủ tác động thực tế từ một tín hiệu nhỏ, với giới hạn thời gian
  20 phút và tối đa 3 giả thuyết liên kết.
---

# /bb-chain-builder — A -> B -> C Impact Chaining & Cluster Hunting

Chuyển đổi một phát hiện mức thấp/đơn lẻ (Signal A) thành đánh giá tác động toàn diện bằng cách kiểm tra có hệ thống các endpoint lân cận và mắt xích liên kết (B, C) đã được xác minh thực tế.

## 1. Quy trình Cluster Hunting 6 bước

1. **Xác nhận A**: Bảo đảm Signal A tái hiện được bằng HTTP request/response cụ thể và nằm trong phạm vi `RoE.md`.
2. **Lập bản đồ Siblings**: Liệt kê toàn bộ endpoint thuộc cùng controller, module, phiên bản API (`v1`/`v2`) hoặc luồng nghiệp vụ với A.
3. **Kiểm tra ngang (Sibling Testing)**: Kiểm tra cùng mẫu thiếu sót kiểm soát của A trên các phương thức khác (`PUT`, `PATCH`, `DELETE`, batch endpoint) và các sibling tương ứng.
4. **Tìm mắt xích kết nối (Chain B -> C)**: Chọn tối đa **3 ứng viên B** khả thi nhất từ bảng chuỗi bên dưới; mỗi ứng viên giới hạn **tối đa 20 phút** kiểm chứng.
5. **Định lượng tác động**: Xác định chính xác vai trò yêu cầu, số bước tương tác người dùng và phạm vi dữ liệu bị ảnh hưởng.
6. **Gộp báo cáo theo chuỗi**: Chỉ lập báo cáo khi **toàn bộ chuỗi A → B (→ C)** đã được chứng minh chạy thông suốt. Không bao giờ báo cáo *"A có thể ghép với B nếu B tồn tại"*.

## 2. Ma trận chuỗi tác động phổ biến (A -> B -> C)

| Tín hiệu ban đầu (A) | Hướng kiểm tra mắt xích kế tiếp (B) | Tác động hợp nhất cần chứng minh (C) |
| :--- | :--- | :--- |
| Lỗi đọc đối tượng chéo (IDOR Read) | Kiểm tra thao tác ghi/xóa (`PUT`/`PATCH`/`DELETE`) hoặc endpoint quản trị lân cận | Thay đổi dữ liệu hoặc leo thang đặc quyền trên tài khoản kiểm thử B |
| Chuyển hướng mở (Open Redirect) | Kiểm tra ràng buộc `redirect_uri` trong luồng OAuth/OIDC | Lộ mã ủy quyền (`code`/token) dẫn tới chiếm phiên tài khoản kiểm thử |
| SSRF chỉ phản hồi DNS/OOB | Kiểm tra khả năng đọc phản hồi dịch vụ nội bộ hoặc metadata đám mây | Đọc dữ liệu nhạy cảm từ dịch vụ nội bộ trong ranh giới kiểm chứng tối thiểu |
| Phản xạ/Stored XSS trên trang phụ | Kiểm tra thuộc tính cookie phiên (`HttpOnly`) và khả năng gọi API nhạy cảm cùng origin | Thực thi hành động thay đổi thông tin tài khoản kiểm thử |
| Cấu hình CORS phản xạ origin | Kiểm tra `Access-Control-Allow-Credentials: true` trên endpoint trả dữ liệu riêng tư | Đọc dữ liệu phiên từ origin khác |
| Lộ danh sách bucket / tệp tĩnh | Rà soát tệp cấu hình/JS công khai tìm bí mật API hoặc luồng OAuth thiếu PKCE | Xác minh quyền truy cập thực tế của thông tin lộ ra |
| GraphQL Introspection bật | Kiểm tra phân quyền cấp trường (`node()`, mutation nhạy cảm) và batching | Truy cập dữ liệu ngoài quyền hoặc vượt giới hạn tần suất xác thực |
| Bỏ qua giới hạn tần suất (Rate Limit) | Kiểm tra trên luồng xác thực OTP/mã khôi phục mật khẩu | Chứng minh không có khóa tài khoản/backoff sau ngưỡng thử nghiệm an toàn |
| Tiêm lệnh prompt vào trợ lý AI | Kiểm tra quyền gọi công cụ (tool call) hoặc truy vấn ngữ cảnh đa người dùng | Trợ lý AI truy xuất dữ liệu ngoài phạm vi người dùng hiện tại |

## 3. Quy tắc dừng nhanh (Stop Conditions)

- Sau khi thử **3 ứng viên B** (mỗi ứng viên tối đa 20 phút) mà không có mắt xích nào xác nhận được → kết luận cụm đã cạn, dừng mở rộng.
- Nếu mắt xích A nằm trong danh sách `Never-Submit` và không ghép được thành chuỗi hoàn chỉnh → **Hủy bỏ (KILL)** phát hiện, chuyển sang mục tiêu tiếp theo.
- Mỗi mắt xích trong chuỗi phải đạt **Gate 0** (có bằng chứng HTTP độc lập, không suy đoán).
