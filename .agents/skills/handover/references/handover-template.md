# Handover Template (`handover-YYYY-MM-DD.md`)

```markdown
# Handover YYYY-MM-DD — [Project / Task]

## 1. Environment & Git
- **Repo / Branch**: `[path + branch]`
- **Last Verify**: `[PASS / Blocked at ...]`

## 2. Completed & Decisions
- `[File / Module]`: summary & locked contract.
- **Frozen / Constraints**: [respected bounds]

## 3. Next Steps Queue
1. **[P1]** [Action + `file:line`]
2. **[P2]** [Next step]
3. **[RISK]** [Open debt / constraint]
```

Next-chat starter prompt:
> Tiếp tục dự án **[Project]**. Đọc `[absolute path to handover-YYYY-MM-DD.md]` bằng `read_file` và thực hiện mục **[P1]** trong Next Steps Queue.
