---
name: agent-rule-auditor
description: >-
  Kiểm toán kiến trúc thông tin cho hệ thống rule và skill của AI Agent
  (AGENTS.md, CLAUDE.md, .cursorrules, .agents/rules/*.md, SKILL.md): phát hiện
  chỉ thị mơ hồ, mâu thuẫn chéo, suy giảm chú ý (Position Decay), quá tải mật độ,
  trùng glob/scope và lỗi trigger; xuất CONFIG_AUDIT.md kèm thang điểm A–F.
---

# /agent-rule-auditor — Kiểm Toán Tuân Thủ Rule & Kiến Trúc Hướng Dẫn AI

Agent không "cố tình" phớt lờ rule — chúng bỏ qua chỉ thị vì **mơ hồ, mâu thuẫn chéo giữa các file, bị chôn sâu trong vùng suy giảm chú ý, quá tải mật độ, hoặc thiếu điểm củng cố**. Skill này chẩn đoán nguyên nhân gốc ở tầng cấu hình và đề xuất bản tái cấu trúc tối ưu (Read-Only cho tới khi người dùng duyệt áp dụng).

---

## 1. Quy Trình Kiểm Toán 7 Điểm (7-Point Static Compliance Audit)

Thu thập toàn bộ file hướng dẫn đang hiệu lực (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.agents/rules/*.md`, `.agents/skills/*/SKILL.md`, `SKILL_INDEX.md`) bằng `read_file` rồi chấm lần lượt 7 trục:

| # | Trục kiểm toán | Dấu hiệu lỗi cần bắt | Cách khắc phục chuẩn |
| ---: | --- | --- | --- |
| 1 | **Ambiguity Check** *(Độ mơ hồ)* | Cụm từ cảm tính không đo được: *"be careful"*, *"cẩn thận"*, *"try to"*, *"when appropriate"*, *"tối ưu hợp lý"* (thêm `MUST` trước câu mơ hồ vẫn là mơ hồ). | Chuyển sang ngôn ngữ chỉ thị RFC-2119 (`BẮT BUỘC` / `CẤM` / `NÊN`) kèm **điều kiện kích hoạt cụ thể + hành động + bước xác minh**. |
| 2 | **Cross-File Contradiction** *(Mâu thuẫn chéo)* | Chỉ thị ở 2 file đá nhau (VD: `security.md` đòi check `null` mọi nơi vs `agents.md` cấm check thừa sau Boundary Validation). | Đặt cả 2 trích dẫn cạnh nhau, giữ **Single Source of Truth** và sửa file còn lại theo thứ tự ưu tiên rõ ràng. |
| 3 | **Position Decay** *(Suy giảm chú ý)* | Rule Tier 1 bị chôn dưới dòng 200 (~40% tuân thủ) hoặc dưới dòng 400 (~15% tuân thủ). | Tái bố cục theo nguyên tắc **Đầu 10% (Tier 1 / Hành động ngay) $\rightarrow$ Giữa 80% (Chi tiết/Tham khảo) $\rightarrow$ Cuối 10% (Checklist / Bảng phản biện viện cớ)**. |
| 4 | **Density & Bloat** *(Quá tải mật độ)* | Mật độ `> 8` chỉ thị / 100 dòng; file `always_on` quá dài hoặc bất kỳ file rule nào (`AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md`) vượt ngưỡng cứng **`24,000 bytes` (`24 KB`)** khiến Antigravity âm thầm cắt đuôi; `SKILL.md` vượt 200 dòng chưa tách `references/`; hoặc thư mục `sub-skills/` xé vụn hàng chục file 5–15 dòng. | Cắt lặp giữa các file rule (chỉ tham chiếu 1 dòng), tách file rule vượt `24 KB`, tách tài liệu dài sang `references/` nạp on-demand, gộp các mảnh siêu nhỏ. |
| 5 | **Reinforcement Gap** *(Thiếu củng cố)* | Rule Tier 1 chỉ viết 1 lần ở giữa file, không có hook, checklist cuối phiên hay skill nhắc lại. | Neo rule Tier 1 vào đầu file + Checklist tự kiểm ở cuối hoặc hook xác minh tự động. |
| 6 | **Scope & Glob Overlap** *(Chồng lấn phạm vi)* | 2 rule file trùng `glob` (VD: `backend.md` và `frontend.md` cùng khớp `**/*.ts`) hoặc 2 skill trùng mô tả mà không khai báo **precedence** (ưu tiên). | Thu hẹp `glob` hoặc khai báo rõ quy tắc ưu tiên; gộp skill trùng lặp theo nguyên tắc Zero-Waste. |
| 7 | **Kill-Switch Absence** *(Thiếu van thoát)* | Lệnh cấm tuyệt đối không nêu điều kiện ngoại lệ hay cơ chế phê duyệt tường minh (hoặc nêu yêu cầu bất khả thi như "3 bước xác nhận bằng văn bản"). | Ghi rõ điều kiện ngoại lệ khả thi (VD: *"chỉ thực thi khi người dùng xác nhận tường minh"*). |

---

## 2. Phân Tầng Ưu Tiên 3 Cấp & Kiểm Tra Trigger

1. **Tháp ưu tiên 3 tầng (3-Tier Priority Hierarchy)**:
   - **Tier 1 — Critical (tối đa 5–8 rules, mục tiêu 100% tuân thủ)**: Bảo mật, mất dữ liệu, vùng đóng băng, kỷ luật làm hỏng build/repo. Bắt buộc đặt ở **đầu file (dòng 1–50)**.
   - **Tier 2 — Important (8–15 rules, mục tiêu $\ge 80\%$)**: Chuẩn kiến trúc, chất lượng code, workflow chính.
   - **Tier 3 — Nice-to-Have (tùy chọn)**: Sở thích trình bày, format chi tiết (ưu tiên đẩy về linter thay vì nhồi vào prompt).
2. **Trigger & Description Audit**:
   - Mọi `SKILL.md` phải có YAML frontmatter hợp lệ (`name` kebab-case, `description` mở đầu bằng động từ hành động + nêu rõ **làm gì** và **khi nào dùng**).
   - *(Tùy chọn)* Khi có lịch sử phiên làm việc cục bộ (`transcript.jsonl`), đối chiếu xem skill nào đã cài nhưng không bao giờ được kích hoạt (*dead skill*) để sửa lại `description`/từ khóa định tuyến, đồng thời kiểm tra số lần tràn `output.txt` và tỷ lệ rớt Prompt Cache (`> 60s` gap hoặc nạp ảnh ở `>= 150k` token).

---

## 3. Bảng Phản Biện Viện Cớ & Tự Kiểm Nội Tuyến (Dành Cho Rule/Skill Trọng Yếu)

Khi thiết kế hoặc nâng cấp rule/workflow có nguy cơ bị Agent tự ý đi đường tắt, neo hai cơ chế sau vào **10% cuối file** (vùng chú ý cao):

### A. Bảng Phản Biện Viện Cớ (Excuse Rebuttal)
| Lý do AI thường tự viện cớ | Phản biện bắt buộc |
| --- | --- |
| *"Bước này đơn giản, bỏ qua cho nhanh"* | **CẤM bỏ bước.** Chỉ được tối ưu tốc độ bằng cách chạy song song các bước độc lập, không được cắt bước bắt buộc. |
| *"Tôi đã biết sẵn cấu trúc, không cần đọc file tham chiếu"* | **Đọc trước khi làm.** File tham chiếu có thể chứa ràng buộc đặc thù của repo; đọc 1 lượt tốn vài giây, đoán sai tốn nhiều lượt sửa. |
| *"Sửa ké chỗ lân cận cho đẹp luôn"* | **CẤM sửa ngoài phạm vi.** Chỉ chạm đúng dòng phục vụ yêu cầu; mọi cải tiến ngoài lề chỉ ghi chú đề xuất. |
| *"Cơ bản xong rồi, không cần chạy lệnh kiểm chứng"* | **Chưa kiểm chứng = chưa xong.** Không được tuyên bố hoàn tất khi chưa chạy lệnh kiểm chứng hoặc tự kiểm checklist. |

### B. Tự Kiểm Nội Tuyến (In-Band Self-Check trước khi kết luận)
```markdown
Trước khi tuyên bố hoàn thành, kiểm tra đủ 4 mục:
- [ ] Có bỏ qua bước bắt buộc nào trong quy trình không?
- [ ] Mọi đường dẫn, ký hiệu và phát hiện đều đã đọc trực tiếp (không suy đoán)?
- [ ] Không sửa nhầm file ngoài phạm vi hoặc vùng đóng băng?
- [ ] Đã chạy kiểm chứng (hoặc ghi rõ phần chưa kiểm được và lý do)?
```

---

## 4. Khuôn Xuất Báo Cáo (`CONFIG_AUDIT.md`) & Smoke Test

Chỉ xuất báo cáo phân tích (không tự sửa cấu hình cho tới khi người dùng đồng ý):

```markdown
# CONFIG_AUDIT.md — Báo Cáo Kiểm Toán Rule & Skill

## 1. Tóm Tắt Điều Hành
- **Compliance Health Score**: `<A|B|C|D|F> (<điểm>/100)`
- **Top 3 Vấn Đề Nghiêm Trọng**:
  1. [Ví dụ: Mâu thuẫn trực tiếp giữa `rules/A.md:L12` và `rules/B.md:L45`]
  2. [...]
  3. [...]

## 2. Xử Lý Mâu Thuẫn Chéo (Contradictions)
| Quy tắc A (`file:dòng`) | Quy tắc B (`file:dòng`) | Hướng phân giải (Single Source of Truth) |
| --- | --- | --- |

## 3. Sửa Chỉ Thị Mơ Hồ (Before -> After)
- **`file:dòng` (Before)**: "..."
- **Chẩn đoán**: Ambiguity / Position Decay / Missing Verification
- **After**: "..."

## 4. Bản Đồ Mật Độ, Bloat & Trigger
- Liệt kê file vượt ngưỡng (`> 24,000 bytes` đối với file rule, `> 200` dòng đối với `SKILL.md`, trùng `glob`, lặp rule nhiều nơi, skill thiếu trigger rõ).

## 5. Đề Xuất Bản Vá (Proposed Diff) & Smoke Test
- Đính kèm diff tinh gọn đề xuất cho từng file.
```

**Smoke Test sau khi người dùng duyệt áp dụng**: Mở phiên mới và yêu cầu Agent *"Liệt kê nguyên văn Top 5 quy tắc quan trọng nhất (Tier 1) của dự án này"* — Agent phải trích lại đúng các rule Tier 1 đặt ở đầu file cấu hình.
