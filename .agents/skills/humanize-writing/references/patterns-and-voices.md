# Voice Profiles & Danh Mục Dấu Hiệu AI (Humanize Reference)

## 5 Giọng Văn (Ưu tiên khớp mẫu văn của chính người dùng nếu có)
| Voice | Đặc điểm | Phù hợp cho |
|---|---|---|
| `technical` *(mặc định dev)* | Chính xác, câu gọn, ưu tiên số liệu hơn tính từ | README, API docs, ADR, release notes |
| `professional` | Rõ ràng, điềm tĩnh, hạn chế khoa trương | Báo cáo, email công việc, proposal |
| `blunt` | Câu ngắn nhất có thể, chủ động, bỏ rào đón | PR review, trao đổi nội bộ, ghi chú sự cố |
| `casual` | Tự nhiên, gần gũi, nhịp câu linh hoạt | Blog cá nhân, chia sẻ cộng đồng |
| `warm` | Nhấn vào người đọc, đoạn ngắn, đồng cảm | Hướng dẫn onboarding, docs người dùng cuối |

## Danh Mục 20 Dấu Hiệu AI
- **Nhóm A (Dàn cảnh — gặp 1 lần là xử lý)**:
  1. Đối lập sân khấu *"Không chỉ X, mà còn Y"* / *"It's not just X, it's Y"* / đuôi phủ định cụt (*"không cần đoán mò"*) -> nói thẳng vế khẳng định có thông tin thật.
  2. Câu chốt 1 dòng kịch tính / mảnh câu đứt đoạn (*"Đó mới là chiến thắng thật sự."*, *"Read that again."*, *"Không mẫu sẵn. Không thỏa hiệp."*) -> cắt hoặc gộp thành câu đầy đủ.
  3. Châm ngôn giả sâu sắc (*"X là ngôn ngữ của Y"*, *"Cốt lõi của vấn đề là..."*) -> thay bằng mệnh đề cụ thể, kiểm chứng được.
  4. Chạy đà sân khấu (*"Hãy cùng khám phá..."*, *"Let's dive in"*, *"Here's the thing"*) -> cắt sạch, bắt đầu thẳng bằng chủ thể.
  5. Tự dựng hình nộm phản bác (*"Nhiều người nghĩ X, thực tế Y"*) -> bỏ vế tự vệ, nêu thẳng lập luận hoặc dẫn nguồn thật.
- **Nhóm B (Nhịp điệu & Dấu câu)**:
  6. Bộ 3 ép buộc (*"nhanh chóng, an toàn và hiệu quả"*) -> dùng đúng số ý thật (2 hoặc 4 đều ổn).
  7. Lạm dụng `—` / `–` / ` -- ` -> thay bằng phẩy, chấm, hai chấm, ngoặc đơn.
  8. Rào đón chồng chất (*"có thể phần nào góp phần..."*) hoặc câu dài đều tăm tắp 18–24 từ -> giữ tối đa 1 từ mức độ thật, đa dạng nhịp câu.
  9. Bị động giấu chủ thể / vật vô tri làm hành động người -> gọi đúng chủ thể.
- **Nhóm C (Thổi phồng & Mượn uy tín)**:
  10. Từ sáo AI (*delve, tapestry, testament, multifaceted, pivotal, crucial, robust, seamless, leverage, foster, landscape, showcase*; *"đánh dấu bước ngoặt"*, *"kỷ nguyên mới"*) -> dùng từ chỉ đúng tác dụng.
  11. Tránh động từ *"là / có"* (*serves as, boasts, features*; *"đóng vai trò là"*, *"sở hữu khả năng"*) -> viết thẳng *"là"*, *"có"*.
  12. Viện dẫn mơ hồ / cụm `-ing` gắn đuôi (*"Các chuyên gia nhận định..."*, *"..., highlighting..."*) -> nêu nguồn cụ thể hoặc cắt.
  13. Đổi từ đồng nghĩa gượng ép -> lặp lại nhất quán 1 tên gọi rõ nhất.
- **Nhóm D (Định dạng)**:
  14. In đậm vô tội vạ & list nhãn đậm `- **Nhãn:** mô tả` -> gộp thành văn xuôi khi ý có quan hệ nhân quả; chỉ list cho bước/thông số/bảng.
  15. Emoji đầu mọi tiêu đề (`🚀`, `💡`), Title Case trong list, câu đầu lặp lại tiêu đề -> sentence case, bỏ emoji.
- **Nhóm E (Rò rỉ Chatbot & Forensic)**:
  16. Dư âm hội thoại / mốc kiến thức (*"Câu hỏi rất hay!"*, *"Hy vọng điều này hữu ích!"*, *"Tính đến thời điểm cập nhật gần nhất..."*) -> xóa sạch.
  17. Mã trích dẫn rò rỉ (`citeturn0search0`, `contentReference[...]`, `[cite: 1]`, `[span_1](start_span)`) & `utm_source=chatgpt.com/openai/copilot.com` -> xóa sạch.
  18. Diff-Anchored Writing (*"Hàm này vừa được thêm để thay cách cũ..."*) trong docs hiện hành -> mô tả hành vi hiện tại.
  19. Unicode tàng hình (`U+200B`, `U+200D`, `U+00AD`) -> chuẩn hóa văn bản thuần.
- **Nhóm F (Bối cảnh PR/Email)**:
  20. Tóm tắt lại điều người đọc đã biết -> đưa quyết định/câu trả lời lên dòng đầu tiên.

## Bảng Lọc AI-Tells Tiếng Việt
| Mẫu câu sáo | Hướng viết lại |
|---|---|
| *"Trong bối cảnh kỷ nguyên số..."* / *"Trong thế giới phát triển nhanh..."* | Xóa hẳn, bắt đầu từ chủ đề thật |
| *"Không chỉ X, mà còn Y"* (lặp >1 lần) | Nêu thẳng cả 2 ý bằng câu đơn |
| *"Đóng vai trò then chốt / vô cùng quan trọng"* | Chỉ rõ hệ quả cụ thể nếu thiếu nó |
| *"Tối ưu hóa toàn diện / nâng tầm trải nghiệm"* | Nêu con số/hành động cụ thể (*giảm 2 bước*) |
| *"Mở ra chương mới / bước ngoặt cách mạng"* | Nêu mốc thay đổi thật hoặc bỏ |
| *"Qua đó góp phần nâng cao / khẳng định cam kết..."* | Kết câu ngay tại sự kiện chính |
| *"Tóm lại / Nhìn chung, giải pháp mang lại..."* | Cắt đoạn tóm tắt thừa, kết bằng sự thật cuối |
| *"Hãy cùng khám phá / Dưới đây là tổng quan..."* | Xóa câu dẫn, đi thẳng vào nội dung |
| *"Sở hữu khả năng / Mang đến sự..."* | Dùng *"có"*, *"giúp"*, *"hỗ trợ"* |
