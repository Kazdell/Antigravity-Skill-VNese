---
trigger: model_decision
description: "Write git commit messages, MR/PR titles/descriptions, or squash messages."
---

# COMMIT & MR/PR CONVENTION

- **Format**: `<type>(<scope>): <subject>` + optional blank line + `<body>` (WHY, wrap 100c) + `<footer>` (`Refs:`/`Closes:`/`BREAKING CHANGE:`).
- **Types**: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`, `perf`, `style`.
- **Rules**: English (unless repo specifies otherwise); subject `<= 72` chars, lowercase, imperative, no trailing period; omit `(<scope>)` if repo-wide; atomic (1 purpose/commit). Ex: `feat(orders): add order cancellation endpoint`.
