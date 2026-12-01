# OWASP Top 10:2025, API Top 10 & Multi-Language CWE Checklist

Tài liệu tham chiếu on-demand cho `/audit security` (100% phòng thủ — Read-Only Audit).

---

## 1. Bảng Đối Chiếu OWASP Top 10:2025 + API Top 10 & CWE

| OWASP 2025 / API | CWE Trọng Tâm | Dấu Hiệu Vi Phạm Cần Quét | Khắc Phục Chuẩn Đa Ngôn Ngữ |
| --- | --- | --- | --- |
| **A01 Broken Access Control** & **API1 BOLA / API5 BFLA** | `CWE-639` (IDOR), `CWE-285`, `CWE-862`, `CWE-942` (CORS) | Truy vấn theo `id` không lọc `userId`/`tenantId`/`orgUnitId`; endpoint admin thiếu guard/role check; `CORS origin: '*'` đi kèm `credentials: true`; chỉ dựa vào UUID để giấu tài nguyên mà không kiểm tra quyền. | Luôn gắn scope quyền dữ liệu vào truy vấn DB hoặc `@PreAuthorize`/policy guard; whitelist CORS domain rõ ràng; trả `403`/`404` nhất quán khi truy cập ngoài phạm vi. |
| **A02 Security Misconfiguration** | `CWE-209` (Error Leak), `CWE-16`, `CWE-352` (CSRF), `CWE-614` | Trả `error.stack`, tên bảng/SQL query về client; tắt CSRF bừa bãi (`@csrf_exempt`); cookie thiếu `HttpOnly`/`Secure`/`SameSite`; thiếu security headers (CSP, HSTS, `X-Content-Type-Options: nosniff`). | Log chi tiết nội bộ kèm `correlationId`, chỉ trả thông báo lỗi tổng quát ra ngoài; bật CSRF + `SameSite=Strict/Lax` cho session cookie; cấu hình security headers mặc định. |
| **A03 Software Supply Chain** & **A06 Vulnerable Components** | `CWE-1104`, `CWE-829`, `CWE-494` | Không commit lockfile; cài gói nguồn không tin cậy hoặc CVE Critical/High chưa vá; tải script/binary ngoài không kiểm tra hash/integrity. | Chạy audit dependency theo stack (mục 3 bên dưới); khóa phiên bản qua lockfile; với skill/plugin AI ngoài, chạy `skill-supply-chain-scanner`. |
| **A04 Cryptographic Failures** | `CWE-328` (Weak Hash), `CWE-338` (Weak PRNG), `CWE-347` (JWT), `CWE-798` (Hardcoded Secret) | Dùng MD5/SHA1 cho mật khẩu; `Math.random()` / `random.random()` sinh token/OTP; `jwt.decode()` không `verify()` chữ ký, không ghim `algorithms`/`iss`/`aud`; hardcode API key/password trong code hoặc YAML. | Dùng `Argon2id`/`bcrypt`; CSPRNG (`crypto.randomBytes`, `secrets`, `SecureRandom`, `OsRng`); luôn `verify` JWT kèm danh sách thuật toán cho phép (chặn `alg=none`); nạp secret từ env/vault. |
| **A05 Injection** | `CWE-89` (SQLi), `CWE-79` (XSS), `CWE-78` (OS Command), `CWE-22` (Path Traversal) | Ghép chuỗi vào SQL/JPQL; đưa input thô vào `innerHTML` / `dangerouslySetInnerHTML` / `v-html` / `bypassSecurityTrust*`; gọi `subprocess(..., shell=True)`, `child_process.exec(...)`, `Runtime.exec("sh -c ...")`; ghép tên file từ user vào đường dẫn không chuẩn hóa. | Parameterized query / ORM bind param; tận dụng auto-escape của framework + DOMPurify nếu bắt buộc render HTML; dùng `execFile`/mảng tham số (`ProcessBuilder`, `subprocess.run([...], shell=False)`); chuẩn hóa đường dẫn (`realpath`) và kiểm tra nằm trong thư mục gốc cho phép. |
| **A07 Authentication Failures** & **API2 Broken Auth** | `CWE-287`, `CWE-307` (Brute Force), `CWE-384` | Thiếu lockout / rate limit cho login, OTP, reset password; token không có `exp` ngắn hoặc không thu hồi khi logout/đổi mật khẩu. | Áp rate-limit theo IP + tài khoản; mật khẩu băm mạnh; access token TTL ngắn + refresh token rotation. |
| **A08 Integrity Failures** & **API3 Mass Assignment** | `CWE-502` (Deserialization), `CWE-915` (Mass Assignment) | Bind trực tiếp request body vào Entity/Model chứa trường nhạy cảm (`role`, `isAdmin`, `balance`); deserialize dữ liệu không tin cậy (`pickle.loads`, `ObjectInputStream`, `yaml.load` không safe). | Dùng Request DTO tường minh (whitelist field được phép sửa); chỉ dùng JSON hoặc safe parser (`yaml.safe_load`). |
| **A09 Logging & Alerting Failures** | `CWE-532` (Secret in Log), `CWE-117` (Log Injection) | Ghi mật khẩu, JWT, PII, số thẻ vào log; thiếu log cho sự kiện bảo mật (đăng nhập lỗi, đổi quyền); ghi nguyên chuỗi có `\r\n` vào log dạng text. | Dùng structured JSON logging; mask/redact trường nhạy cảm; ghi nhận audit event cho thao tác đặc quyền. |
| **A10 SSRF** & **API4 Unrestricted Resource Consumption** | `CWE-918` (SSRF), `CWE-770` (No Rate/Size Limit) | Fetch URL người dùng truyền mà không kiểm tra scheme/host/IP sau DNS resolve (dễ chạm `127.0.0.1`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.169.254`); API list không chặn `maxPageSize`, upload không chặn dung lượng, public endpoint không có rate limit. | Whitelist domain + chặn dải IP nội bộ/link-local + chỉ cho `https`; ép giới hạn `limit`/`pageSize`, kích thước payload, timeout và rate-limit. |

---

## 2. Điểm Mù Thường Gặp Theo Ngôn Ngữ

- **TypeScript / Node.js**: `jwt.decode` thay vì `jwt.verify`; `exec()` thay vì `execFile()`; `dangerouslySetInnerHTML` / `bypassSecurityTrust*`; prototype pollution (`Object.assign`/deep merge khóa `__proto__`).
- **Python**: `subprocess.run(..., shell=True)`; `yaml.load()` thiếu `SafeLoader`; `pickle.loads()` từ nguồn ngoài; `mark_safe` / f-string SQL; `requests.get(user_url)` thiếu timeout & SSRF check.
- **Java / Spring**: `Runtime.exec(string)` thay vì `ProcessBuilder`; thiếu `@PreAuthorize`/ownership filter; `ObjectInputStream` trên input ngoài; nối chuỗi trong `createNativeQuery` / `Sort` không whitelist.
- **Go / Rust / C#**: `exec.Command("sh", "-c", ...)` (Go); `unsafe` không có `SAFETY:` invariant (Rust); `FromSqlRaw` ghép chuỗi hoặc thiếu `[ValidateAntiForgeryToken]` / binding model trực tiếp (C#).

---

## 3. Lệnh Quét Dependency & Secrets Cục Bộ (Chỉ Chạy Khi Được Yêu Cầu Hoặc Trong `/audit security`)

```bash
# Node.js / TypeScript          | Python
pnpm audit --prod               # pip-audit (hoặc uv run pip-audit)
# Rust                          | .NET / C#
cargo audit                     # dotnet list package --vulnerable
# Java (Maven)                  | Secret Scan (nếu máy có cài)
# ./mvnw dependency-check:check # sonar analyze secrets <files> / gitleaks detect --no-git
```

---

## 4. Khuôn Báo Cáo `/audit security`

```markdown
## Báo Cáo Security Audit — <Phạm vi / Sub-repo>

| # | OWASP 2025 / API | CWE | Mức độ | Vị trí (`file:dòng`) | Mô tả & Cách khắc phục |
| ---: | --- | --- | --- | --- | --- |
| 1 | A01 / API1 | CWE-639 | Critical | `order.service.ts:42` | Truy vấn thiếu `userId` -> lọc theo ngữ cảnh người dùng hiện tại. |

- **Phân loại mức độ**: `Critical` (chặn merge ngay) · `High` (chặn merge trước release) · `Medium` (sửa trong sprint) · `Low` (cải thiện chiều sâu phòng thủ).
- **Liên kết mở rộng**: Nếu hệ thống có LLM/RAG/MCP -> chạy thêm `/llm-security-auditor`; nếu cài skill/MCP bên thứ 3 -> chạy `/skill-supply-chain-scanner`.
```
