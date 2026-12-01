---
trigger: model_decision
description: "When writing git commit messages, Merge Request (MR) / Pull Request (PR) titles and descriptions, or squash commit messages."
---

# commit-convention.md — Commit Message & MR/PR Convention

Áp dụng cho mọi commit message, Merge Request / Pull Request title & description và squash commit message trong dự án.

## 1. Format Chuẩn (Conventional Commits)

```text
<type>(<scope>): <subject>

<body>

<footer>
```

## 2. Phân Loại `type`

| Type | Mục đích | Ví dụ |
| --- | --- | --- |
| `feat` | Thêm tính năng mới | `feat(orders): add CRUD API for order management` |
| `fix` | Sửa lỗi | `fix(auth): prevent NPE when user has no assigned role` |
| `refactor` | Tái cấu trúc code, không đổi behavior | `refactor(service): extract boundary validation helper` |
| `docs` | Chỉ thay đổi tài liệu | `docs(readme): update local environment setup guide` |
| `test` | Thêm hoặc sửa test | `test(orders): add scoped unit test for status transition` |
| `chore` | Build, CI, config, tooling, dependencies | `chore(ci): add lint and commitlint checks` |
| `perf` | Tối ưu hiệu năng | `perf(query): add partial index on active records` |
| `style` | Format code, không đổi logic | `style(fe): apply formatter to new feature module` |

## 3. Quy Tắc Bắt Buộc

- **Subject**: `<= 72` ký tự, viết thường, dạng mệnh lệnh (imperative mood), không kết thúc bằng dấu chấm.
- **Scope**: Tên phân hệ/module ngắn gọn (`auth`, `orders`, `ui`, `ci`, ...); bỏ qua `(<scope>)` nếu thay đổi toàn repo.
- **Body**: Giải thích **WHY** (lý do và quyết định thiết kế), không chỉ lặp lại **WHAT**; wrap ở `100` ký tự.
- **Footer**: Tham chiếu ticket/issue (`Refs: PROJ-123`, `Closes: PROJ-456`) hoặc ghi `BREAKING CHANGE: <mô tả>` khi đổi hợp đồng công khai.
- **Ngôn ngữ**: **Tiếng Anh** cho mọi commit message và MR/PR title/description (trừ khi dự án có quy ước khác).
- **Tính nguyên tử**: Mỗi commit/MR tập trung đúng một việc; không gộp refactor không liên quan vào commit `fix` hoặc `feat`.

## 4. Ví Dụ

```text
# ✅ Tốt
feat(orders): add order cancellation endpoint

- Add POST /api/v1/orders/{id}/cancel with status transition guard
- Return standard IdResponse after flushing entity update
- Add i18n error key and scoped unit test for invalid status

Refs: PROJ-123

# ❌ Tệ
update code
fix bug
WIP
```
