---
name: qa-live-testing
description: >-
  Quy trình kiểm thử QA/UAT thực chiến gồm 2 chế độ: Playwright CLI Route Sweep
  chạy song song ưu tiên cho quét lỗi diện rộng (> 3 màn hình / regression) và
  Hybrid Swarm + Browser Subagents cho UAT nghiệp vụ tương tác sâu, kèm Circuit
  Breaker 502, phân loại 4 nhãn ([FE]/[BE]/[Data DB]/[OOS]) và Single-Writer.
---

# /qa-live-testing — Playwright CLI Sweep & Live QA/UAT SOP

Quy trình kiểm thử giao diện & mạng trên môi trường local/DEV/Staging, **ưu tiên Playwright CLI Sweep (Tầng 1) trước khi mở `browser` subagent** cho các tác vụ quét route và kiểm chứng hồi quy mã nguồn.

---

## 0. Chọn Chế Độ & Thứ Tự Ưu Tiên (Playwright-First Gate)

| Chế độ | Khi nào dùng | Công cụ chính |
|---|---|---|
| **`sweep` *(Ưu tiên Tầng 1)*** | Quét lỗi hàng loạt (`>= 3` routes), kiểm tra trang trắng, `pageerror`, `console.error`, API `>= 400`, hoặc xác minh lại sau khi fix code trên app web local/DEV. | **Global Playwright CLI** (`--workers=4..6`, `.tmp-audit/*.cts` + `NODE_PATH`) — **CẤM** dùng `browser` subagent đi mở từng màn hình. |
| **`uat` *(Tầng 2 — Theo yêu cầu)*** | Kiểm thử luồng nghiệp vụ tương tác phức tạp theo Spec/SRS, submit form nhiều bước, soi bố cục pixel hoặc thao tác web ngoài (Google Workspace/Jira). | `browser` subagent (`Model: "flash"`) + Hybrid Swarm đọc `obs_*.md` (chỉ kiểm tra điểm hẹp sau khi `sweep` sạch). |

---

## 1. Chế Độ `sweep` — Playwright CLI Route Sweep (5 Bước Chuẩn Hóa)

Nạp mẫu chuẩn tại [references/playwright-sweep-template.md](./references/playwright-sweep-template.md) khi tạo file chạy:

1. **Quét Router & Cô lập hạ tầng (`.tmp-audit/`):**
   - Đọc cấu hình router / pages để lập danh sách route tĩnh + route động (route động **bắt buộc** lấy ID thật từ API list/fixture, cấm bịa ID gây `404` giả). Xác định cổng dev server đang chạy (hoặc `baseURL`) từ config dự án.
   - **Zero Repo Pollution:** Cấm chạy `npm i -D @playwright/test` làm bẩn `package.json`/lockfile. Ưu tiên `./node_modules/.bin/playwright.cmd` nếu dự án đã cài sẵn; nếu chưa, dùng **Global Playwright** với `$env:NODE_PATH = (npm root -g)` và tệp đuôi **`.cts`** (tránh lỗi ESM trên repo `"type": "module"`). Ghi `.tmp-audit/` vào `.git/info/exclude` (không sửa `.gitignore`).
2. **Thiết lập Auth 1 Lần & Bộ Lọc Chống Báo Giả:**
   - Nếu app yêu cầu đăng nhập, tách `auth.setup.cts` chạy **1 lần** tạo `.tmp-audit/storageState.json` (dùng biến môi trường tài khoản test, cấm hardcode password) trước khi chạy `--workers=6`.
   - Tắt `video` và `trace`; chỉ bật `screenshot: 'only-on-failure'` vào `.tmp-audit/screenshots/`. Đợi SPA ổn định (`networkidle` + check `#root`/`app-root` không rỗng + `CRASH_TEXT_RE`) và loại nhiễu ngoài scope (`favicon.ico`, 3P analytics, các `401/403` chủ đích).
3. **Circuit Breaker & Chạy Quét Song Song:**
   - Luôn probe 1 route gốc trước khi bung 6 worker: nếu trả `502`/`503`/CORS preflight vỡ diện rộng $\rightarrow$ **DỪNG ngay** (`CIRCUIT_BREAKER_OPEN`).
   - Chạy qua `run_command` với output gọn (`Select-Object -Last 35`), chỉ đọc `.tmp-audit/error-report.md` (chỉ đọc tối đa `1–2` ảnh khi lỗi thuộc về bố cục UI và ngữ cảnh `< 150k` tokens).
4. **Phân Loại `[FE]/[BE]/[Data DB]` Trước Khi Sửa:**
   - Không sửa mù hàng loạt khi chưa phân loại nguyên nhân gốc trong `error-report.md` và **tuyệt đối không chạm vùng đóng băng** (`shared/ui/`, `core/`, `src/scss/`).
   - Nếu chỉ sửa `<= 5` files trong 1 phân hệ → sửa trực tiếp bằng `edit_file`; nếu lỗi trải rộng `> 5` files đa phân hệ BE+FE → giao qua `/orchestrate` (Native Swarm).
5. **Re-Verify 100% PASS & Dọn Dẹp:**
   - Chạy lại sweep sau khi sửa để xác nhận **0 `pageerror` / 0 `console.error` / 0 HTTP `>= 400`** trên toàn bộ route; xóa `.tmp-audit/` nếu người dùng không yêu cầu giữ lại báo cáo.

---

## 2. Chế Độ `uat` — Live QA/UAT 6 Bước (Hybrid Swarm + Browser Subagents)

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

## 3. Mô Hình Điều Phối Hybrid Swarm + Browser Subagents (Cho Chế Độ `uat`)

Khi phạm vi QA lớn (nhiều phân hệ / hàng chục usecase cần kiểm thử và phân tích song song):
- Do worker trong Native Swarm **không gọi trực tiếp `invoke_subagent`** để mở trình duyệt, áp dụng mô hình **Hybrid**:
  1. **Coordinator (Agent chính)**: Trực tiếp điều phối `2–3` **`browser` subagents (`Model: "flash"`)** thao tác UI/Network trên môi trường DEV và lưu quan sát thô vào `<artifact_dir>/scratch/obs_<nhóm>.md`.
  2. **Swarm Workers (`workspace: "inherit"`, Read-Only)**: Đọc song song các file `obs_<nhóm>.md` + tài liệu Spec + mã nguồn cục bộ để thẩm định từng case, phân loại `[FE]`/`[BE]`/`[Data DB]`/`[OOS/Spec]` và lập bảng `Pass`/`Fail` chi tiết.
  3. **Single-Writer Gate**: Coordinator (hoặc 1 `bug-verifier` duy nhất) gom kết quả đã lọc trùng từ Swarm, thực hiện 1 lượt ghi batch sạch sẽ và xác minh read-back.
