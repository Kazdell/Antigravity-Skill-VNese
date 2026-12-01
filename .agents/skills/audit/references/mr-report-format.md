# Khuôn Báo Cáo `/audit mr deep`

Trả thẳng báo cáo markdown bằng tiếng Việt trong hội thoại (hoặc lưu vào Artifact nếu nhiều MR).

## Khuôn Chuẩn

```markdown
## Review Sâu — <Tên MR / Khoảng Commit>

- **Repo**: `<tên sub-repo>` · **Phạm vi**: `<N> files tại <head-sha>` · **Commit**: `<first-sha>..<last-sha>` · **Tác giả**: `<username>`

### 1. General
| STT | Quy tắc | Kết quả |
| --- | --- | --- |
| G1 | Coding convention & kiến trúc tầng | Passed / Failed / N/A |
| G2 | Không hardcode secret, token, URL nội bộ | Passed / Failed / N/A |
| G3 | Không hardcode màu / magic values | Passed / Failed / N/A |
| G4 | Lint & format sạch, không bẩn diff nền | Passed / Failed / N/A |
| G5 | Auth/Guard & lazy-load cho route/endpoint mới | Passed / Failed / N/A |
| G6 | Đánh giá ảnh hưởng file dùng chung | Passed / Failed / N/A |
| G7 | Conventional Commits & MR nguyên tử | Passed / Failed / N/A |
| G8 | Merge-commit không mất code conflict | Passed / Failed / N/A |

### 2. Commenting & Hygiene
| STT | Quy tắc | Kết quả |
| --- | --- | --- |
| C1 | Không code commented-out; comment khớp logic | Passed / Failed / N/A |
| C2 | Comment giải thích WHY, không rác narrator/banner | Passed / Failed / N/A |
| C3 | Giải thích workaround; TODO có owner/ticket | Passed / Failed / N/A |

### 3. Source Code, State & Security
| STT | Quy tắc | Kết quả |
| --- | --- | --- |
| S1 | Naming convention rõ nghĩa | Passed / Failed / N/A |
| S2 | Hàm/component gọn; không logic nặng/Over-Broad Reads | Passed / Failed / N/A |
| S3 | Track/key UI; tránh N+1, fetch-join paging & async waterfall | Passed / Failed / N/A |
| S4 | Cleanup subscription/resource; cache có TTL/max-size | Passed / Failed / N/A |
| S5 | Không còn log/debugger tạm | Passed / Failed / N/A |
| S6 | Không dead code / import thừa | Passed / Failed / N/A |
| S7 | Type safety chặt, không `any` bừa bãi | Passed / Failed / N/A |
| S8 | Không phá ranh giới tầng & vùng đóng băng | Passed / Failed / N/A |
| S9 | Loading/error/transaction đúng; không double-toast, TOCTOU, No-Op | Passed / Failed / N/A |
| S10 | Chống SQLi/XSS/SSRF/IDOR; BigDecimal, Clock, soft-delete | Passed / Failed / N/A |
| S11 | Đồng bộ i18n & hợp đồng API/ErrorCode | Passed / Failed / N/A |

### 4. Dependencies
| STT | Quy tắc | Kết quả |
| --- | --- | --- |
| D1 | Thư viện mới có lý do & chấp thuận | Passed / Failed / N/A |
| D2 | Import tree-shakeable, không cảnh báo lạ | Passed / Failed / N/A |

**Tổng:** Passed `<p>` · Failed `<f>` · N/A `<n>` *(kiểm chứng: `p + f + n = 24`)*

### Danh Sách Quy Tắc Failed
| STT | Vị trí (`file:dòng`) | Commit | Tác giả | Nguyên nhân & Việc cần sửa |
| --- | --- | --- | --- | --- |
*(Bỏ mục này nếu `Failed = 0`)*

### Giả Định & Phần Chưa Kiểm
- [Liệt kê quy tắc không thể kiểm trực tiếp từ repo hoặc lệnh chưa chạy được và lý do]

### KẾT LUẬN
**PASSED — Đạt chuẩn (`Failed = 0`)** / **CHƯA ĐẠT — Cần khắc phục `<f>` mục Failed trước khi merge**
```

## Quy Ước Chấm Điểm

- Mọi quy tắc bắt buộc có kết quả `Passed`, `Failed` hoặc `N/A`; tổng `p + f + n` phải khớp chính xác `24`.
- Chỉ ghi giải thích chi tiết cho các mục `Failed`; không kéo dài dòng cho `Passed`/`N/A`.
- Nếu review nhiều MR cùng lúc: lặp khuôn cho từng MR rồi thêm 1 bảng tổng hợp cuối cùng.
