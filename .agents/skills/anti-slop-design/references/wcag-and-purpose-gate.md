# Purpose-Gate & Bảng Tham Chiếu WCAG 2.x

## Purpose-Gate (Chỉ dùng khi ghi rõ mục đích trong 1 dòng; lý do "cho đẹp" -> bỏ)
- **Glassmorphism & Glow**: Tối đa 1–2 phần tử trọng tâm/trang; cấm phủ đồng loạt navbar, card, modal, button.
- **Shadow & Border Radius**: Shadow chỉ phân tầng độ cao có chủ đích; giữ hệ bán kính nhất quán, cấm bo `9999px` cho mọi khối.
- **Bố cục & Nhịp điệu**: Không rập khuôn `Hero + 3 thẻ + 3 bước tròn + 3 cột giá + Footer 4 cột`; số cột khớp nội dung thật.
- **Màu & Font**: 2–3 màu cốt lõi + 1 màu nhấn duy nhất; tránh mặc định `Inter` / `Space Grotesk` / `JetBrains Mono` không lý do; dark mode chỉ mặc định khi đúng đặc thù hoặc có toggle light/dark trọn vẹn.

## Bảng Chuẩn WCAG 2.x (Nguồn kiểm chứng cho `--selftest`)
| Pairing (text on background) | Ratio | Normal text (4.5) | Large text (3.0) |
|------------------------------|-------|-------------------|------------------|
| Black on white | 21.00 | Pass | Pass |
| White on black | 21.00 | Pass | Pass |
| White on #333333 | 12.63 | Pass | Pass |
| White on #666666 | 5.74 | Pass | Pass |
| #777777 on white | 4.48 | Fail | Pass |
| #777777 on #070707 | 4.50 | Fail | Pass |
| White on #888888 | 3.54 | Fail | Pass |
| White on #999999 | 2.85 | Fail | Fail |
| #555555 on black | 2.82 | Fail | Fail |
