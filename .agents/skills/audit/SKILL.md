---
name: audit
description: >-
  Cổng thẩm định hợp nhất toàn diện: Review Git diff/MR (Lite & Deep 24 quy tắc,
  git blame, merge-commit conflict loss), quét bảo mật OWASP Top 10:2025 + CWE,
  kiểm tra vùng đóng băng, Evidence Provenance (cho RE), và dọn dẹp/refactor Clean
  Code (Deep Modules, Ponytail Ladder, Comment Hygiene) với cơ chế Mode Lock nghiêm ngặt.
---

# /audit — Unified Code Review, MR Gate, Security & Refactor

Cổng kiểm định hợp nhất 4 chế độ với **Mode Lock** bắt buộc: chỉ duy nhất `/audit fix` (hoặc `/audit clean`) được sửa mã nguồn; 3 chế độ còn lại **100% Read-Only**.

---

## 1. Mode Lock — Chọn Đúng Chế Độ Trước Khi Hành Động

| Lệnh gọi | Quyền sửa file | Phạm vi & Tài liệu nạp theo nhu cầu (`references/`) |
| --- | --- | --- |
| **`/audit`** *(Mặc định)* | **READ-ONLY** | Quét `git diff` hiện tại + Frozen Design System Gate + Clean Code checklist + chạy **1 lệnh compile/lint** cuối. |
| **`/audit mr [lite\|deep]`** | **100% READ-ONLY GIT** | Review MR/PR hoặc khoảng commit (`<base>..<head>`). **CẤM** `git checkout`/`switch`/`stash` hay sửa file. Chế độ `deep` nạp [references/mr-checklist-deep.md](./references/mr-checklist-deep.md) và xuất đúng khuôn [references/mr-report-format.md](./references/mr-report-format.md). |
| **`/audit security`** | **READ-ONLY** | Quét lỗ hổng ứng dụng & API: nạp [references/owasp-2025-cwe-checklist.md](./references/owasp-2025-cwe-checklist.md) (OWASP Top 10:2025 + API Top 10 + CWE đa ngôn ngữ). Với ứng dụng AI/RAG/MCP, nạp thêm [../llm-security-auditor/SKILL.md](../llm-security-auditor/SKILL.md); khi kiểm duyệt skill/plugin ngoài, dùng [../skill-supply-chain-scanner/SKILL.md](../skill-supply-chain-scanner/SKILL.md). |
| **`/audit fix`** hoặc **`/audit clean`** | **ĐƯỢC PHÉP `edit_file`** | Chế độ **duy nhất** được sửa mã nguồn. Nạp [references/clean-code-standards.md](./references/clean-code-standards.md), sửa phẫu thuật đúng vùng mục tiêu rồi chạy **1 lệnh compile/lint** xác minh ở cuối. |

> **Kỷ luật xác minh**: Không tuyên bố `PASS` / `Done` nếu chưa trực tiếp đọc code/diff bằng `read_file` và chạy lệnh kiểm chứng (khi chế độ yêu cầu) ngay trong lượt hiện tại.

---

## 2. Chế Độ Mặc Định (`/audit` — Quality Gate 4 Bước)

1. **Khoanh vùng & Frozen Zone Gate**:
   - Chạy `git status --short` và `git diff --stat` tại đúng sub-repo mục tiêu; đọc trực tiếp các file thay đổi bằng `read_file`.
   - Xác minh diff **không chạm trái phép** vùng đóng băng (`shared/ui/`, `shared/utils/`, `core/`, `src/scss/` gốc) và **không sửa** file migration/changelog DB đã chạy.
   - *(Nếu là tác vụ RE/Runtime)*: Đảm bảo mọi phiên phân tích nhị phân/runtime tạm thời (Frida/GDB/Browser/AgentEnv) đã được đóng sạch.
   - Với thay đổi lớn (`> 5` files nhiều mảng), chỉ thị gọi `swarm` tool (theo [../orchestrate/SKILL.md](../orchestrate/SKILL.md)) gồm 2–3 `verifier` chuyên trách (Security, Logic/Contract, Clean Code) trên `workspace: "inherit"`.
2. **Đối chiếu Chất lượng, Bảo mật & Kiến trúc**:
   - **Clean Code**: không check `null`/rỗng thừa sau ranh giới ngoài (chỉ validate ở boundary API/config/file/wire), không abstraction rườm rà khi bản đơn giản đạt cùng kết quả (*Anti-Elaboration*), không `catch` rỗng thiếu comment giải thích nuốt lỗi gì, không để sót `console.log`/dead code/import thừa.
   - **Security**: không secret/token/URL nội bộ cứng, SQL/JPQL tham số hóa, chống XSS, tiền tệ dùng `BigDecimal`/`Decimal`.
   - **Contract & Architecture**: đúng ranh giới tầng/module, không phá luồng `MockApi`/`HttpApi`, không double-toast, đủ key i18n.
   - **Evidence Provenance (tác vụ RE)**: phân tách rõ `Observed` vs `Inferred` vs `Unknown`, có trích dẫn tọa độ hàm/offset hoặc `evidence_id`, và không để sót biến rác giả mã (`v1`, `sub_...`).
3. **Kiểm chứng Biên dịch / Lint (1 Lần Cuối)**:
   - Tại thư mục gốc phân hệ vừa sửa, chạy **1 lệnh gộp duy nhất** (`cargo check`, `dotnet build --no-restore`, `.\mvnw.cmd test "-Dtest=..."`, `pnpm lint`, `go vet ./...`) — yêu cầu `0 errors`.
   - *(Tùy chọn)* Chạy secret scanner / static analyzer cục bộ (VD: SonarQube CLI) nếu dự án có cài; không commit token hay thư mục tạm.
4. **Báo cáo ngắn gọn**: Tổng hợp `PASS` / `FAIL` theo mức `[Blocker]` $\rightarrow$ `[Warning]` $\rightarrow$ `[Suggestion]` kèm `file:dòng` và cách sửa cụ thể.

---

## 3. Chế Độ MR / Commit Review (`/audit mr [lite|deep]`)

1. **Kỷ luật Read-Only Git (Bắt buộc)**:
   - `Set-Location` đúng sub-repo mục tiêu; **CHỈ dùng lệnh đọc**: `git log`, `git show`, `git diff`, `git blame`, `git diff-tree`, `git status`.
   - Liệt kê phạm vi công bằng:
     ```bash
     git log <base>..<head> --no-merges --format='%h %an <%ae> %ad %s' --date=short
     git diff --name-only --diff-filter=ACMR <base>..<head>
     ```
   - **PR Triage (khi diff > 400 dòng)**: chạy `git diff <base>..<head> | python scripts/pr_analyzer.py --stats` để đo kích thước (`XS..XL`), độ phức tạp, cờ `NO_TEST_CHANGES` và danh sách file cấu hình/bảo mật nhạy cảm trước khi đọc từng dòng.
   - **Fair Blame Attribution**: với quy tắc áp cho *code mới thêm*, chạy `git blame -L <start>,<end> -- <file>` để không chấm oan lỗi có từ trước MR.
   - **Merge-Commit Conflict Loss Check**: với merge-commit (`>= 2` parents: `git log -1 --format=%P <sha>`), chạy `git diff-tree --cc --name-only -r <merge-sha>` và đối chiếu `git show <P1>:<file>` vs `<P2>:<file>` để bảo đảm không rơi mất route, menu, provider, migration master hay i18n key.
2. **Chế độ Lite (Mặc định của `/audit mr`)**:
   - Kiểm tra 4 trục: **(1) Kiến trúc & Vùng đóng băng**, **(2) Bảo mật & Dữ liệu biên**, **(3) Bất đồng bộ, Hiệu năng & Rò rỉ tài nguyên** (gồm N+1, `fetch join` khi paging, và 4 anti-pattern phổ quát: **TOCTOU**, **No-Op State/DB Updates**, **Over-Broad Reads**, **Sequential Async Waterfalls** / Unbounded Cache), **(4) Clean Code, Type Safety & Dependencies**.
   - Phân mức nhận xét:
     - Chặn merge: **🔴 `[blocking]`** (Critical) $\rightarrow$ **🟠 `[important]`** (Should fix) $\rightarrow$ **🟢 `[good-practice]`**.
     - Nhãn giao tiếp phi-chặn: **`[nit]`** (nhỏ, tùy chọn), **`[suggestion]`** (phương án thay thế), **`[question]`** (đặt câu hỏi gợi mở thay vì ra lệnh).
   - Mọi mục Critical/Failed bắt buộc có: `file:dòng`, mã commit ngắn, tác giả, nguyên nhân gốc và cặp `❌ Current` / `✅ Fix`.
3. **Chế độ Deep (`/audit mr deep`)**:
   - Đọc đầy đủ [references/mr-checklist-deep.md](./references/mr-checklist-deep.md) (24 quy tắc) và xuất đúng khuôn [references/mr-report-format.md](./references/mr-report-format.md); không trộn định dạng Lite với Deep. Ghi rõ các mục chưa kiểm chứng được vào phần **Giả định và phần chưa kiểm**.

---

## 4. Chế Độ Security (`/audit security`)

1. Nạp [references/owasp-2025-cwe-checklist.md](./references/owasp-2025-cwe-checklist.md) và rà soát toàn bộ vùng code/diff theo OWASP Top 10:2025 + API Top 10 (Auth/RBAC, IDOR/BOLA, Mass Assignment, SQLi/XSS/Command Injection/Path Traversal, SSRF, JWT/Crypto/Weak RNG, Misconfiguration/CORS/Error Leak, Dependency CVE).
2. Nếu phạm vi chạm tới **Prompt / RAG / Tool-calling / MCP server**, chuyển tiếp hoặc chạy kèm [../llm-security-auditor/SKILL.md](../llm-security-auditor/SKILL.md) (áp dụng **OWASP AISVS v1.01** `C02`, `C07–C10`).
3. Với **AI-Assisted Code / PR / CI Pipeline** (đối chiếu **AISVS Appendix C `AC.1–AC.14`**): kiểm tra tách biệt người/agent viết và người duyệt (`AC.4.1`, `AC.8.1` — agent không tự approve/merge), nâng mức review (2 người / security sign-off) khi AI sửa auth/crypto/IAM/CI workflow (`AC.4.4`, `AC.7.4`), cô lập fork PR `pull_request_target` + `persist-credentials: false` (`AC.12`), và bắt dependency hallucination/typosquatting từ LLM (`AC.13.3`).
4. Nếu phạm vi là **thẩm định skill, plugin hoặc cấu hình MCP từ bên thứ 3 trước khi cài**, dùng [../skill-supply-chain-scanner/SKILL.md](../skill-supply-chain-scanner/SKILL.md).
5. Xuất bảng phát hiện gồm: `OWASP / AISVS ID | CWE | Severity (Critical/High/Medium/Low) | file:dòng | Khắc phục cụ thể`.

---

## 5. Chế Độ Fix / Clean (`/audit fix` | `/audit clean`)

1. **Chế độ duy nhất được phép sửa file**: đọc tệp mục tiêu bằng `read_file` và nạp [references/clean-code-standards.md](./references/clean-code-standards.md).
2. Áp dụng chọn lọc theo yêu cầu:
   - Dọn rác comment AI (*Comment Hygiene*) mà **không thay đổi logic** nếu chỉ yêu cầu dọn comment.
   - Làm phẳng luồng điều khiển (Guard Clauses), tinh gọn module theo *Deep Modules* & *Ponytail 5-Step Ladder*, loại bỏ *Zero Defensive Redundancy* (5 anti-patterns cấm tuyệt đối) và sửa *Harness Testability Seams*.
3. Chỉ sửa phẫu thuật bằng `edit_file` trong phạm vi yêu cầu, tự dọn import/biến thừa do chính bản vá sinh ra; **không** chạm vùng đóng băng hay refactor ké code không liên quan.
4. Kết thúc bằng **1 lệnh compile/lint duy nhất** trên phân hệ vừa sửa và báo cáo kết quả kèm mã thoát thực tế (*Verification Iron Law*).
