---
trigger: model_decision
description: "Write git commit messages, MR/PR titles/descriptions, or squash messages."
---

# COMMIT & MR/PR CONVENTION

- **Format**: `<type>(<scope>): <subject>` + blank line + `<body>` (nếu cần giải thích WHY, wrap 100 chars) + `<footer>` (`Refs: ...` / `Closes: ...` / `BREAKING CHANGE: ...`).
- **Types**: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `style`.
- **Quy tắc**: Tiếng Anh (trừ khi repo quy định khác); subject `<= 72` chars, lowercase, imperative mood, không dấu chấm cuối; bỏ `(<scope>)` nếu toàn repo; atomic (1 việc / 1 commit, không trộn refactor vào `fix`/`feat`).
- **Ví dụ chuẩn**: `feat(orders): add order cancellation endpoint` (tránh `update code`, `fix bug`, `WIP`).
