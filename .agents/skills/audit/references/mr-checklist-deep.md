# Checklist Deep — Bộ Quy Tắc & Cách Kiểm Chứng (24 Quy Tắc Chuẩn)

Nguồn chuẩn cho `/audit mr deep`. Kết quả mỗi quy tắc thuộc 1 trong 3 giá trị: `Passed` / `Failed` / `N/A`.
Một MR chỉ đạt **PASSED** khi `Failed = 0` và `Passed + N/A = 24`.

---

## 1. General (8 Quy Tắc)

| STT | Quy tắc | Cách kiểm chứng |
| ---: | --- | --- |
| G1 | Tuân thủ Coding Convention & kiến trúc tầng của dự án (file naming, layering, module visibility) | Đọc `.agents/rules/{backend,frontend}.md` và quy ước repo; kiểm tra tên file, access modifier, ranh giới tầng trên các file trong MR. |
| G2 | Không hardcode secret, token, password, IP hoặc URL nội bộ | Grep `https?://`, `\b\d{1,3}(\.\d{1,3}){3}\b`, chuỗi `apiKey`/`secret`/`password`/`token` trong phạm vi MR; URL phải đọc từ env/config. |
| G3 | Không hardcode giá trị thiết kế cấm (màu hex/rgb trực tiếp ngoài design token, magic string/number lặp lại) | Grep `#[0-9a-fA-F]{3,8}\b`, `rgba?\(`, chuỗi trạng thái lặp lại trong file UI/logic mới. |
| G4 | Lint & Format sạch lỗi, không làm bẩn diff thư mục nền | Kiểm tra cấu hình linter/formatter của dự án; xác nhận diff không chứa thay đổi format hàng loạt ngoài phạm vi MR. |
| G5 | Route/Endpoint mới có đầy đủ Authentication, Authorization / Guard và lazy-load (nếu FE) | Kiểm tra khai báo route/controller mới: đã gắn guard/permission/access key và phân trang/lazy-load chuẩn chưa. Không thêm route/endpoint $\rightarrow$ `N/A`. |
| G6 | Thay đổi file cấu hình / hằng số / file điểm nóng dùng chung đã đánh giá phạm vi ảnh hưởng | Nếu MR sửa `*.routes.*`, `api.providers.*`, `env*`, `core/`, `shared/`, `db-changelog-master`, `messages_*`: grep nơi tham chiếu toàn repo và đánh giá impact. Không sửa $\rightarrow$ `N/A`. |
| G7 | Commit message tuân Conventional Commits và MR tập trung một mục tiêu | Chạy `git log <base>..<head> --oneline`: kiểm tra tiền tố `feat\|fix\|refactor\|docs\|test\|chore\|perf\|style` và tính nguyên tử của MR. |
| G8 | Merge-commit (nếu có) không làm rơi mất thay đổi của một phía trên file xử lý conflict | Chạy `git diff-tree --cc --name-only -r <M>`, đối chiếu `git show <P1>:<file>` vs `<P2>:<file>` cho từng file conflict. Không có merge-commit $\rightarrow$ `N/A`. |

---

## 2. Commenting & Hygiene (3 Quy Tắc)

| STT | Quy tắc | Cách kiểm chứng |
| ---: | --- | --- |
| C1 | Không còn code bị comment-out; comment hiện hữu khớp logic mới | Grep dòng comment chứa mã lệnh (`const\|let\|if\|return\|this\.`); rà comment cạnh vùng code vừa sửa. |
| C2 | Comment giải thích **WHY** (lý do/edge case), không lặp lại **WHAT** hay rác kiểu banner/narrator | Đọc comment trong phần thêm mới của MR; loại bỏ comment kể lể từng dòng hoặc banner `// === SECTION ===`. |
| C3 | Logic phức tạp / workaround có giải thích; mọi `TODO`/`FIXME` kèm người/ticket (`TODO(owner): ... — TICKET`) | Grep `TODO\|FIXME\|HACK\|WORKAROUND` trong phạm vi MR. |

---

## 3. Source Code, State & Security (11 Quy Tắc)

| STT | Quy tắc | Cách kiểm chứng |
| ---: | --- | --- |
| S1 | Đặt tên rõ nghĩa & nhất quán (boolean `is/has/can/should*`, hàm động từ + danh từ, constant `UPPER_SNAKE_CASE`) | Đọc ký hiệu mới thêm; đối chiếu quy ước ngôn ngữ. |
| S2 | Hàm/Component nhỏ gọn, trách nhiệm đơn; không logic nặng trong template/vòng lặp nóng; không Over-Broad Reads | Kiểm tra kích thước hàm/file, độ phức tạp rẽ nhánh, cấp phát nặng trong loop, hoặc đọc trọn file/bảng vào RAM chỉ để lọc một phần nhỏ. |
| S3 | Vòng lặp UI có `track`/`key` ổn định; truy vấn DB không N+1, không `fetch join` khi paging; không Sequential Async Waterfall | Kiểm tra `@for`/`.map()` ở FE, query trong vòng lặp ở BE, và chuỗi `await` tuần tự cho tác vụ độc lập thay vì `Promise.all`/`gather`/`join!`. |
| S4 | Mọi tài nguyên / subscription / stream được giải phóng an toàn; không nested subscribe; cache in-memory có giới hạn (TTL/max-size) | Kiểm tra cleanup (`takeUntilDestroyed`/`DestroyRef`/AbortController/`try-with-resources`/`defer`/`using`) và các map/dict toàn cục tích lũy không giới hạn; dùng `git blame` loại code cũ. |
| S5 | Không còn `console.log`, `debugger`, câu lệnh in debug tạm thời | Grep `console\.log\|debugger\|System\.out\.print\|println!` trong phần thêm mới. |
| S6 | Không để sót dead code, import thừa, biến/hàm không dùng | Kiểm tra qua compiler/linter (`--noUnusedLocals`, unused imports) trên các file phạm vi MR. |
| S7 | Type safety chặt chẽ: không dùng `any` (FE/TS) hoặc raw type/unchecked cast không lý do (BE) | Grep `: any`, `as any`, `<any>`, raw collections; kiểm tra null-safety tại biên (`?.`, `??`, `Optional`). |
| S8 | Không phá ranh giới tầng dữ liệu & không chạm vùng Design System đóng băng | FE: Component không gọi thẳng `HttpClient`/API, không import `mock/` ngoài provider; không tự sửa `shared/ui`/`core`/`scss` đóng băng. BE: không sửa migration cũ, không tạo FK xuyên module. |
| S9 | Bất đồng bộ / ghi dữ liệu xử lý loading, lỗi, transaction đúng; không double-toast, không TOCTOU & không No-Op Updates | Kiểm tra `catchError` (tắt global toast nếu tự toast), transaction read-only vs write, tránh `if exists -> mutate` (TOCTOU) và tránh polling/loop ghi lại state/DB khi giá trị không đổi. |
| S10 | An toàn đầu vào & toàn vẹn dữ liệu: chống SQLi/XSS/SSRF/IDOR, tiền tệ dùng `BigDecimal`/`Decimal`, thời gian dùng `Clock`/UTC, xóa mềm lọc `deleted = false` | Grep chuỗi SQL ghép thô, `innerHTML`/`bypassSecurityTrust`, `float`/`double` cho tiền, `now()` không rõ timezone/clock, URL chưa validate host, truy vấn thiếu kiểm tra ownership. |
| S11 | Đa ngôn ngữ (i18n) & Hợp đồng API nhất quán (đủ key dịch các ngôn ngữ, DTO/ErrorCode/Swagger đồng bộ) | Kiểm tra key validation/error/enum trên toàn bộ file ngôn ngữ và chữ ký Request/Response/ErrorCode. Không áp dụng $\rightarrow$ `N/A`. |

---

## 4. Dependencies (2 Quy Tắc)

| STT | Quy tắc | Cách kiểm chứng |
| ---: | --- | --- |
| D1 | Nếu MR thêm thư viện/dependency mới: đã có lý do rõ ràng và chấp thuận của Tech Lead/PM | Kiểm tra diff trên `package.json`, lockfile, `pom.xml`, `build.gradle`, `Cargo.toml`, `*.csproj`. Không thêm thư viện $\rightarrow$ `N/A`. |
| D2 | Nếu thêm thư viện mới: import tree-shakeable, không cảnh báo build/security bất thường | Kiểm tra cách import và cảnh báo build/bundle size. Không thêm thư viện $\rightarrow$ `N/A`. |
