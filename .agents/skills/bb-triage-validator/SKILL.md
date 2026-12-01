---
name: bb-triage-validator
description: >-
  Cổng thẩm định phát hiện bảo mật trước khi viết báo cáo: 7-Question Gate, 4 Pre-Submission
  Gates, Pre-Severity Gate, 4 quy tắc chống False Positive, danh sách Never-Submit và quy trình
  Evidence Hygiene (che giấu PII, Cookie, JWT, làm sạch HAR).
---

# /bb-triage-validator — Finding Triage, Validation Gates & Evidence Hygiene

Thực hiện Pha 5 (Validate & Capture Hygiene): loại bỏ sớm các phát hiện chưa đủ bằng chứng, bảo vệ độ chính xác báo cáo và đảm bảo dữ liệu đính kèm không làm lộ thông tin nhạy cảm.

## 1. Kết quả phán quyết chuẩn (4 nhãn duy nhất)

Mọi phát hiện đi qua cổng thẩm định phải nhận đúng 1 trong 4 kết luận:
- **`PASS`**: Đạt đủ 7 câu hỏi và 4 cổng kiểm tra → chuyển sang `bb-report-writer`.
- **`KILL [Q#]`**: Không đạt ở câu hỏi số `#` → dừng phát hiện này, chuyển sang hạng mục kiểm thử tiếp theo.
- **`DOWNGRADE`**: Lỗi hợp lệ nhưng mức nghiêm trọng đang đánh giá cao hơn bằng chứng → hạ mức và bổ sung bằng chứng trước khi nộp.
- **`CHAIN REQUIRED`**: Nằm trong nhóm chỉ hợp lệ khi ghép chuỗi → chuyển sang `bb-chain-builder` chứng minh chuỗi hoàn chỉnh trước khi báo cáo.

## 2. The 7-Question Gate (Hỏi tuần tự — một câu NO là dừng)

1. **Q1 — Khả năng tái hiện thực tế**: Có thể mô tả chính xác các bước thiết lập, HTTP request/response thực tế và kết quả quan sát được hay không? (Chỉ đọc code mà chưa xác minh thực tế → `KILL Q1`).
2. **Q2 — Danh mục tác động được chấp nhận**: Loại tác động này có nằm trong danh sách chương trình chấp nhận và không thuộc mục loại trừ không?
3. **Q3 — Tài sản trong phạm vi (`RoE.md`)**: Nguồn gốc lỗ hổng có nằm trên tài sản thuộc sở hữu trong phạm vi (không phải dịch vụ bên thứ ba hoặc môi trường bị loại trừ) không?
4. **Q4 — Điều kiện đặc quyền thực tế**: Lỗi có xảy ra mà không đòi hỏi đặc quyền quản trị sẵn có hoặc điều kiện không thực tế (truy cập vật lý, quản trị viên tự hại mình) không?
5. **Q5 — Chưa phải hành vi đã biết / thiết kế chủ đích**: Đã đối chiếu báo cáo công khai, changelog, tài liệu API và issue để loại trừ trùng lặp hoặc hành vi dự kiến chưa?
6. **Q6 — Chứng minh vượt mức "khả thi về kỹ thuật"**: Đã chứng minh tác động cụ thể trên tài khoản kiểm thử (ví dụ dữ liệu tài khoản B thay vì chỉ mã HTTP `200`, dữ liệu thực thay vì chỉ ping DNS)? Nếu chưa → `DOWNGRADE`.
7. **Q7 — Ngoài danh sách Never-Submit**: Phát hiện có tránh các mục mặc định bị từ chối khi đứng đơn lẻ không?

## 3. 4 Pre-Submission Gates & Pre-Severity Gate

- **Gate 0 (Reality Check)**: Xác nhận bằng HTTP thật, đúng phạm vi, tái hiện từ phiên sạch, có bằng chứng rõ.
- **Gate 1 (Impact Validation)**: Trả lời rõ kẻ tấn công làm được gì mới, nạn nhân cụ thể là ai (tài khoản kiểm thử B), không phụ thuộc thao tác bất thường.
- **Gate 2 (Deduplication)**: Tìm kiếm báo cáo đã công bố của chương trình, changelog và tài liệu thiết kế.
- **Gate 3 (Report Readiness)**: Tiêu đề chuẩn công thức, bước tái hiện copy-paste được, CVSS 3.1 khớp tác động, có khuyến nghị khắc phục cụ thể, không có từ ngữ suy đoán.
- **Pre-Severity Gate (bắt buộc cho High/Critical)**:
  - Đã xác minh toàn bộ chuỗi đến tác động cuối hay mới chỉ ở bước trung gian?
  - Đã tái hiện đầu-cuối ít nhất 2 lần và qua ≥ 2 công cụ độc lập (`curl` + Python/proxy)?
  - Đã kiểm tra bẫy **Layer-Ordering Trap** (gửi body `{}` hợp lệ tối thiểu để tránh nhầm lỗi parser `400` thành thiếu xác thực)?

## 4. Danh sách Never-Submit (khi đứng đơn lẻ) & Conditionally Valid

- **Never-Submit đơn lẻ**: Thiếu security headers (CSP/HSTS/X-Frame-Options), thiếu SPF/DKIM/DMARC, lộ banner/phiên bản không kèm lỗi thực tế, GraphQL introspection đơn lẻ, Self-XSS, Open Redirect đơn lẻ, Logout CSRF, CORS wildcard không có credentialed data access, SSRF chỉ có DNS callback, Host header không có tác động thực tế, thiếu rate limit ở biểu mẫu không nhạy cảm, thiếu cờ cookie đơn lẻ, phiên không hủy khi đăng xuất.
- **Conditionally Valid (chỉ hợp lệ sau khi chứng minh chuỗi hoàn chỉnh)**:
  - Open Redirect + luồng OAuth → lộ mã ủy quyền.
  - CORS phản xạ origin + `Access-Control-Allow-Credentials: true` → đọc dữ liệu riêng tư.
  - SSRF OOB + đọc phản hồi dịch vụ nội bộ.
  - GraphQL Introspection + lỗ hổng phân quyền cấp trường/mutation.
  - Prompt Injection + truy cập dữ liệu trái phép hoặc gọi công cụ ngoài phạm vi.

## 5. Evidence Hygiene (Vệ sinh bằng chứng trước khi nộp)

1. **Redaction bắt buộc**: Che hoặc thay thế toàn bộ `Authorization`, `Cookie`, `Set-Cookie`, API key, mật khẩu kiểm thử, email thật, địa chỉ IP cá nhân và mọi thông tin định danh cá nhân (PII) trước khi xuất ảnh chụp hoặc đính kèm log.
2. **Làm sạch tệp HAR**: Loại bỏ header xác thực và cookie bằng bộ lọc tự động (`jq`) trước khi đính kèm; chỉ giữ đúng các request tối thiểu cần để tái hiện.
3. **Quy ước ảnh chụp & đặt tên**: Đặt tên theo mẫu `01_setup.png`, `02_request.png`, `03_impact.png`; chỉ chụp đúng khung cửa sổ liên quan, không để lộ bookmark/tab cá nhân.
4. **Dọn dẹp sau khi nộp**: Thu hồi token kiểm thử, xóa dữ liệu kiểm thử tạm trên tài khoản thử nghiệm và khôi phục trạng thái ban đầu.
