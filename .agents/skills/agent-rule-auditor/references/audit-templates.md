# Bảng Phản Biện, Self-Check & Khuôn `CONFIG_AUDIT.md`

## A. Bảng Phản Biện Viện Cớ (Đặt ở 10% cuối file rule/skill trọng yếu)
| Lý do AI thường tự viện cớ | Phản biện bắt buộc |
| --- | --- |
| *"Bước này đơn giản, bỏ qua cho nhanh"* | **CẤM bỏ bước.** Chỉ song song hóa bước độc lập, không cắt bước bắt buộc. |
| *"Biết sẵn cấu trúc, không cần đọc file tham chiếu"* | **Đọc trước khi làm.** File tham chiếu chứa ràng buộc đặc thù; đoán sai tốn gấp nhiều lần lượt sửa. |
| *"Sửa ké chỗ lân cận cho đẹp luôn"* | **CẤM sửa ngoài phạm vi.** Cải tiến ngoài lề chỉ ghi chú đề xuất. |
| *"Cơ bản xong rồi, khỏi chạy lệnh kiểm chứng"* | **Chưa kiểm chứng = chưa xong.** Bắt buộc chạy lệnh kiểm chứng hoặc tự kiểm checklist. |

## B. Tự Kiểm Nội Tuyến (In-Band Self-Check)
```markdown
Trước khi tuyên bố hoàn thành, kiểm tra đủ 4 mục:
- [ ] Có bỏ qua bước bắt buộc nào trong quy trình không?
- [ ] Mọi đường dẫn, ký hiệu và phát hiện đều đã đọc trực tiếp (không suy đoán)?
- [ ] Không sửa nhầm file ngoài phạm vi hoặc vùng đóng băng?
- [ ] Đã chạy kiểm chứng (hoặc ghi rõ phần chưa kiểm được và lý do)?
```

## C. Khuôn `CONFIG_AUDIT.md`
```markdown
# CONFIG_AUDIT.md — Báo Cáo Kiểm Toán Rule & Skill
- **Compliance Health Score**: `<A|B|C|D|F> (<điểm>/100)`
- **Top 3 Vấn Đề Nghiêm Trọng**: 1) ... 2) ... 3) ...

## Mâu Thuẫn Chéo
| Quy tắc A (`file:dòng`) | Quy tắc B (`file:dòng`) | Single Source of Truth |
| --- | --- | --- |

## Chỉ Thị Mơ Hồ (Before -> After)
- `file:dòng` | Chẩn đoán: Ambiguity / Position Decay / Missing Verification | Before / After

## Bản Đồ Mật Độ, Bloat & Trigger
- Files > `24,000 bytes`, `SKILL.md` > 200L, trùng `glob`, lặp rule, thiếu trigger.

## Đề Xuất Bản Vá (Proposed Diff) & Smoke Test
```
