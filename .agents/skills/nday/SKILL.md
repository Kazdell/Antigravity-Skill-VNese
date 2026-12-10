---
name: nday
description: "N-day / patch-diff: diff pre vs post-patch (Git hoặc Zword MCP/BinDiff) tìm root cause, tạo PoC & săn biến thể."
---

# /nday — Patch Diffing & Variant Analysis (Authorized RE / Security)

Biến bản vá bảo mật thành phân tích nguyên nhân gốc (root cause), tái lập PoC trên phiên bản chưa vá (trong môi trường lab/RoE) và săn biến thể cùng mẫu lỗi.

## Quy Trình 5 Bước
1. **Acquire Versions**: Thu thập cả 2 bản **chưa vá (vulnerable)** và **đã vá (fixed)** từ git tags, release assets, hoặc binary vendor.
2. **Diff**:
   - **Source**: `git log <fixtag>~5..<fixtag>` -> `git diff <vulntag> <fixtag> -- <path>` đọc hàm thay đổi.
   - **Binary**: **Zword MCP/CLI** (`discover_tools {"query":"diff"}` + `decompile` kèm `compact_evidence: true` trên bản pre/post-patch, hoặc BinDiff / Diaphora / Ghidra GUI khi cần visual graph), lọc các hàm đổi logic thực sự (bỏ qua hàm chỉ recompile/dịch địa chỉ).
3. **Root-Cause từ Patch**: Phần code mà patch **thêm mới** (bounds check, authz check, sanitizer, path canonicalization) chính là thứ bản cũ thiếu — truy ngược biến được kiểm tra ngược về attacker-controlled input (`Observed` vs `Inferred`).
4. **PoC & Reachability**: Dựng input tối thiểu chạm đúng nhánh chưa check trên bản vulnerable (môi trường lab/RoE) và xác nhận điều kiện cấu hình thực tế có reachable không.
5. **Variant Analysis**: Grep / Semgrep / CodeQL tìm khắp repo/binary xem còn chỗ nào dùng cùng pattern lỗi mà bản vá chưa chạm tới.

## Báo Cáo
- Ghi rõ version bị ảnh hưởng/đã vá, commit/hash patch, root cause (`Observed`), trạng thái PoC và các biến thể phát hiện (`../bb-report-writer/SKILL.md`).
