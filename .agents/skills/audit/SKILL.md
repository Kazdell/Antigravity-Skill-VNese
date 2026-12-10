---
name: audit
description: "[mr|security|goldfish|fix|clean] Goldfish-default diff/MR, OWASP & Clean Code. T: review PR, audit, goldfish."
---

# /audit — Code Review, MR Gate, Security & Clean Code

> **Mode Lock & Goldfish-By-Default**: Duy nhất `/audit fix` | `/audit clean` được phép sửa code; các chế độ còn lại **100% Read-Only**. **MẶC ĐỊNH mọi lệnh `/audit` chạy qua Goldfish Fresh-Eyes Isolation** (spawn worker `Native Swarm` mới, **CẤM `fork`**, `Hydrogen Low/Medium`, zero lịch sử chat Author — xem §5). Chỉ bỏ qua Goldfish khi User ghi rõ `--direct`/`--no-goldfish` HOẶC diff nhỏ `<= 20` dòng typo/config. Không báo `PASS`/`Done` nếu chưa `read_file` và chạy lệnh verify trong lượt hiện tại. Muốn kiểm tra toàn diện (Shrink + Audit + SonarQube) -> dùng `/quality-gate`.

## 1. Bảng Chế Độ & References
| Lệnh | Quyền sửa | Cơ chế mặc định & Tham chiếu nạp on-demand |
|---|---|---|
| `/audit` *(mặc định)* | Read-Only | **Goldfish Swarm mặc định**: `git diff` + Frozen Gate + Clean Code + 1 lệnh compile/lint cuối. |
| `/audit mr [lite\|deep]` | Read-Only Git | **Goldfish Swarm mặc định**; `deep`: nạp [references/mr-checklist-deep.md](./references/mr-checklist-deep.md) + [references/mr-report-format.md](./references/mr-report-format.md). |
| `/audit security` | Read-Only | **Goldfish Swarm mặc định** + [references/owasp-2025-cwe-checklist.md](./references/owasp-2025-cwe-checklist.md); AI/MCP: `../llm-security-auditor/SKILL.md`; skill ngoài: `../skill-supply-chain-scanner/SKILL.md`. |
| `/audit goldfish` | Read-Only Swarm | Alias tường minh của giao thức Goldfish (§5) cho code/plan/spec. Design doc lớn 5 pha -> `/egm-review`. |
| `/audit fix` \| `/audit clean` | `edit_file` | Thu kết quả Goldfish trước -> sửa theo [references/clean-code-standards.md](./references/clean-code-standards.md) + 1x compile/lint (+ tái kiểm Goldfish nếu `> 5` files). |

## 2. `/audit` Mặc Định (4 Bước — Goldfish-First)
1. **Khoanh vùng**: `git status --short` & `git diff --stat` tại sub-repo -> kiểm tra không chạm `shared/ui/`, `shared/utils/`, `core/`, `src/scss/` hay migration đã chạy.
2. **Thẩm định Goldfish (Mặc định theo §5)**: Spawn fresh non-forked `swarm` workers (`goldfish-comprehension` Low + `goldfish-critic` Medium; chỉ bỏ qua nếu `--direct` hoặc diff `<= 20L` typo/config) soi Zero Defensive Redundancy, AppSec (no secrets, parameterized SQL, anti-XSS, `BigDecimal`/`Decimal`), Architecture (`MockApi`/`HttpApi`, anti double-toast, i18n) và đối chiếu code thật.
3. **Verify 1x cuối**: 1 lệnh tại service root (`cargo check`, `dotnet build --no-restore`, `.\mvnw.cmd test "-Dtest=..."`, `pnpm lint`, `go vet ./...`) -> `0 errors`.
4. **Báo cáo**: Bảng `Reviewer Status (completed | not run)` + `[Blocker]` $\rightarrow$ `[Major/Warning]` $\rightarrow$ `[Nit/Suggestion]` kèm `file:dòng`.

## 3. `/audit mr [lite|deep]` (Read-Only Git)
- Cấm `git checkout`/`switch`/`stash`. Liệt kê commit & file đổi: `git log <base>..<head> --no-merges --format='%h %an <%ae> %ad %s' --date=short` và `git diff --name-only --diff-filter=ACMR <base>..<head>`.
- Diff `> 400` dòng: chạy `git diff <base>..<head> | python -B scripts/pr_analyzer.py --stats`. Check `git blame -L <s,e> -- <file>` tránh chấm oan lỗi cũ. Merge-commit (`>= 2` parents): `git diff-tree --cc --name-only -r <sha>` + so `<P1>` vs `<P2>` chống mất route/menu/provider/migration/i18n.
- **Lite (mặc định)**: Check (1) Kiến trúc & Vùng đóng băng, (2) Security & Boundary, (3) Async/Perf/Leaks (N+1, `fetch join` paging, **TOCTOU**, **No-Op updates**, **Over-Broad Reads**, **Sequential Async Waterfalls**/unbounded cache), (4) Clean Code & Type Safety. Nhãn: 🔴 `[blocking]`, 🟠 `[important]`, 🟢 `[good-practice]`, `[nit]`, `[suggestion]`, `[question]` kèm `file:dòng` + `❌ Current` / `✅ Fix`.
- **Deep**: Đọc 2 file `references/` ở bảng 1 và xuất đúng format; mục chưa kiểm được ghi vào *Giả định và phần chưa kiểm*.

## 4. `/audit security` & `/audit fix`
- **Security**: Nạp `owasp-2025-cwe-checklist.md` (OWASP Top 10:2025 + API Top 10); nếu chạm AI/MCP/CI-PR đối chiếu `llm-security-auditor` & `AISVS Appendix C` (`AC.4/AC.7/AC.8/AC.12/AC.13.3`); skill ngoài dùng `skill-supply-chain-scanner`. Xuất: `OWASP/AISVS ID | CWE | Severity | file:dòng | Khắc phục`.
- **Fix / Clean**: Nạp `clean-code-standards.md`. Dọn comment AI (giữ nguyên logic nếu chỉ yêu cầu dọn comment) hoặc làm phẳng Guard Clauses / Deep Modules / Ponytail 5-Step Ladder / bỏ 5 anti-patterns phòng thủ thừa. Phẫu thuật `edit_file` (không chạm vùng đóng băng), dọn import thừa, chạy 1 lệnh compile/lint cuối kèm exit code thật.

## 5. `/audit goldfish` (Fresh-Eyes Adversarial Review — Chống Tự Khen)
1. **Goldfish Isolation (Bắt buộc)**: Spawn 1–3 worker `swarm` mới (**CẤM truyền `fork`**, `workspace: "inherit"`, 100% Read-Only), chỉ đưa đường dẫn file đích / `git diff` + tiêu chuẩn kiểm tra — **không** truyền lịch sử tranh luận hay lời tự bào chữa của Author. Nếu không tạo được ngữ cảnh tách biệt -> **DỪNG review** (cấm giả vờ review trong cùng context).
2. **Pin Model Tiết Kiệm Quota (`Native Swarm`)**:
   - `goldfish-comprehension` (`Gemini 4 Hydrogen (Low)`): **Paraphrase-First Gate** — diễn giải lại mục tiêu & cơ chế hiện có trong 2–5 câu chỉ từ tài liệu/diff; đoạn nào không tự hiểu nổi = **`🔴 Blocker`**; soi khái niệm mơ hồ & giả định ẩn.
   - `goldfish-critic` (`Gemini 4 Hydrogen (Medium)`): **Hostile Design/Code Critic** — công kích edge cases, race/security/scale, YAGNI, và đối chiếu trực tiếp với code thật (mâu thuẫn code hiện tại = `🔴 Blocker`).
   - *(Tùy chọn cho plan/spec lớn)* `goldfish-readiness` (`Gemini 4 Hydrogen (Medium)`): kiểm tra từng bước có đủ cụ thể để code ngay mà không phải tự đoán thiết kế.
3. **Zero-Findings Guard & Output**: Worker nào timeout/lỗi/trả rỗng -> retry 1 lần, nếu vẫn lỗi ghi **`not run`** (CẤM tính là `0` lỗi). Tổng hợp bảng `Reviewer Status (completed | not run)` + danh sách gộp trùng xếp hạng `🔴 Blocker -> 🟡 Major -> 🟢 Nit` kèm `file:dòng`. Với Design Doc lớn cần đủ 5 pha chuẩn Google EGM -> gọi plugin `/egm-review`.
