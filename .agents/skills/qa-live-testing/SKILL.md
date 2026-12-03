---
name: qa-live-testing
description: >-
  Quy trình kiểm thử QA/UAT thực chiến 6 bước trên môi trường DEV/Staging kết hợp
  Hybrid Swarm + Browser Subagents: Circuit Breaker 502, cô lập dữ liệu test,
  phân loại nguyên nhân 4 nhãn ([FE]/[BE]/[Data DB]/[OOS]) và Single-Writer lên Bug Tracker.
---

# /qa-live-testing — Live Environment QA/UAT & Hybrid Swarm Testing SOP

Quy trình kiểm thử chức năng thực tế (UI + Network + Console) trên môi trường DEV/Staging, đối chiếu Spec/SRS + mã nguồn cục bộ và ghi nhận kết quả an toàn lên Bug Tracker / Google Sheets.

---

## 1. SOP Kiểm Thử Chuẩn (6 Bước)

### Bước 1 — Chốt Phạm Vi & Ngắt Mạch Sức Khỏe (Circuit Breaker)
1. Xác nhận rõ với người dùng: danh sách màn hình/quy trình cần test, ma trận vai trò/tài khoản, môi trường mục tiêu, và đích xuất kết quả (bảng duyệt nháp hay ghi trực tiếp lên Google Sheets / Jira).
2. **Circuit Breaker (Bắt buộc trước khi chạy hàng loạt)**: Kiểm tra endpoint sức khỏe hoặc mở màn hình danh sách đầu tiên trên trình duyệt. Nếu API trả **HTTP 502/503 diện rộng** hoặc lỗi CORS hệ thống (`PreflightMissingAllowOriginHeader`), **DỪNG test ngay lập tức** và báo người dùng khởi động lại môi trường — tuyệt đối không cố chạy tiếp hoặc log bug giả.

### Bước 2 — Đồng Bộ Spec/SRS & Kéo Snapshot Tracker Live
1. Xác nhận dùng đúng phiên bản Spec/SRS dành cho kiểm thử (không nhầm bản nháp cũ).
2. Trước khi bắt đầu test, kéo **snapshot live** của Bug Tracker / Google Sheets (danh sách bug hiện có + bảng testcase) để nắm bối cảnh và chống báo trùng.

### Bước 3 — Kiểm Thử Thực Tế (UI + Network + Console) & Cô Lập Dữ Liệu
1. Dùng `browser` subagent (`Model: "flash"`, tối đa **2–3 trình duyệt song song**) thao tác luồng người dùng thực tế, chuyển đổi đúng ma trận vai trò/quyền, ghi nhận đầy đủ: hành vi UI, toast/thông báo, HTTP status/payload lỗi, console error.
2. **Vệ sinh ảnh & Prompt Cache (`> 150k` Image Hygiene)**: Giữ ảnh chụp màn hình bên trong `browser` subagent và chỉ xuất quan sát dạng **text** ra `scratch/obs_<nhóm>.md`. Phiên chính (nhất là khi đã `>= 150k` token) và Swarm workers **không nạp hàng loạt ảnh `.png`/`.jpg`/`.webp`** để tránh vỡ KV-cache và tăng TTFT `3–7×`; chỉ đọc trực tiếp `1–2` ảnh khi `< 150k` token nếu thật sự cần đối chiếu pixel.
3. **Cô lập dữ liệu test (Data Isolation)**:
   - Đặt tiền tố rõ ràng cho mọi bản ghi tạo ra (VD: `[TEST-QA-<tên-luồng>]`).
   - Khi chạy nhiều luồng song song, tách riêng kỳ/danh mục/nhóm đối tượng để không giẫm chân nhau.
   - **Dọn sạch 100% dữ liệu nháp test** sau khi kiểm thử xong; tuyệt đối không sửa/xóa dữ liệu thật hoặc dữ liệu mẫu của người khác.

### Bước 4 — Đối Chiếu Spec & Mã Nguồn: Phân Loại Nguyên Nhân 4 Nhãn
Đối chiếu quan sát thực tế với tài liệu Spec (`BR-*`, `MSG-*`, danh sách `OOS`) và tra nhanh mã nguồn cục bộ (có thể dùng `code-index` / `mem0-brain`) để gán đúng 1 trong 4 nhãn:

| Nhãn | Ý nghĩa | Hành động |
| --- | --- | --- |
| **`[FE]`** | Lỗi giao diện, validation client, mapping DTO/adapter, route/menu | Log Bug kèm màn hình, payload, file FE nghi vấn |
| **`[BE]`** | Lỗi API, business rule, HTTP status, phân quyền/phạm vi dữ liệu | Log Bug kèm endpoint, status, `curl` tái hiện, file BE nghi vấn |
| **`[Data DB]`** | Thiếu dữ liệu seed/danh mục/cấu hình trên môi trường test | Log Issue môi trường, không đổ lỗi nhầm cho code |
| **`[OOS/Spec]`** | Tính năng cố ý bỏ theo danh sách Out-of-Scope hoặc đúng thiết kế Spec | **Không log bug sai**; ghi chú rõ căn cứ Spec |

> **Kỷ luật Read-Only Codebase khi đang QA:** Trong phiên QA test, **KHÔNG** tự ý sửa mã nguồn dự án và **KHÔNG** tự chạy build/test/deploy; chỉ thu thập bằng chứng để bàn giao cho luồng Dev xử lý riêng.

### Bước 5 — Lọc Trùng Live & Ghi Kết Quả Theo Cơ Chế Single-Writer
1. **Refresh snapshot live ngay trước khi ghi**: Loại bỏ mọi bug trùng với tracker hiện có hoặc trùng chéo giữa các luồng test song song.
2. **Format mô tả Bug chuẩn**:
   - `Hiện trạng`: hành vi sai thực tế, toast, HTTP status, lỗi console.
   - `Mong muốn (Spec/BR/MSG)`: hành vi đúng theo đặc tả.
   - Kèm tài khoản test, bước tái hiện ngắn gọn, và lệnh `curl` (nếu là lỗi API).
3. **Quy tắc ghi an toàn (Single-Writer)**:
   - Chỉ **duy nhất 1 tác tử** (Coordinator hoặc 1 `bug-verifier`) được phép ghi vào Google Sheets / Bug Tracker — cấm nhiều worker ghi song song gây trùng dòng hoặc lệch hàng.
   - **Chỉ `append`** bug mới vào cuối danh sách; tuyệt đối không sửa/xóa dòng bug lịch sử, không ghi đè cột đề mục hoặc dòng tiêu đề nhóm trong bảng testcase.

### Bước 6 — Đọc Lại Xác Minh (Read-Back) & Báo Cáo
1. Đọc lại phần đuôi Bug Tracker và vùng dòng testcase vừa cập nhật để xác minh khớp 100% hàng/cột.
2. Trả báo cáo ngắn gọn cho người dùng: phạm vi đã test, tổng `Pass`/`Fail`, danh sách bug mới append kèm phân loại `[FE]`/`[BE]`/`[Data DB]`, và link trực tiếp tới tracker/báo cáo.

---

## 2. Mô Hình Điều Phối Hybrid Swarm + Browser Subagents

Khi phạm vi QA lớn (nhiều phân hệ / hàng chục usecase cần kiểm thử và phân tích song song):
- Do worker trong Native Swarm **không gọi trực tiếp `invoke_subagent`** để mở trình duyệt, áp dụng mô hình **Hybrid**:
  1. **Coordinator (Agent chính)**: Trực tiếp điều phối `2–3` **`browser` subagents (`Model: "flash"`)** thao tác UI/Network trên môi trường DEV và lưu quan sát thô vào `<artifact_dir>/scratch/obs_<nhóm>.md`.
  2. **Swarm Workers (`workspace: "inherit"`, Read-Only)**: Đọc song song các file `obs_<nhóm>.md` + tài liệu Spec + mã nguồn cục bộ để thẩm định từng case, phân loại `[FE]`/`[BE]`/`[Data DB]`/`[OOS/Spec]` và lập bảng `Pass`/`Fail` chi tiết.
  3. **Single-Writer Gate**: Coordinator (hoặc 1 `bug-verifier` duy nhất) gom kết quả đã lọc trùng từ Swarm, thực hiện 1 lượt ghi batch sạch sẽ và xác minh read-back.
