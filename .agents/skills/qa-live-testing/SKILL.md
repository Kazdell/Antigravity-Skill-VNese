---
name: qa-live-testing
description: "[sweep|uat] Live web QA (Playwright sweep & Swarm UAT). T: test web, quét màn hình."
---

# /qa-live-testing — Playwright CLI Sweep & Live QA/UAT

## 0. Chọn Chế Độ (Playwright-First Gate)
| Chế độ | Khi nào dùng | Công cụ chính |
|---|---|---|
| **`sweep` *(Ưu tiên Tầng 1)*** | Quét `>= 3` routes, trang trắng, `pageerror`, `console.error`, API `>= 400`, verify sau fix. | **Global Playwright CLI** (`--workers=4..6`, `.tmp-audit/*.cts` + `NODE_PATH`) — cấm dùng `browser` subagent quét từng route. |
| **`uat` *(Tầng 2)*** | Nghiệp vụ tương tác phức tạp theo Spec, soi pixel hẹp, web ngoài (Sheets/Jira). | `browser` subagent (`Model: "flash"`) + Hybrid Swarm đọc `obs_*.md` (sau khi `sweep` sạch). |

## 1. Chế Độ `sweep` (5 Bước — nạp mẫu [references/playwright-sweep-template.md](./references/playwright-sweep-template.md))
1. **Router & Cô lập `.tmp-audit/`**: Lấy route tĩnh + động (ID thật từ API/fixture, cấm bịa ID). Cấm `npm i -D @playwright/test`; dùng `./node_modules/.bin/playwright.cmd` hoặc Global Playwright (`$env:NODE_PATH = (npm root -g)`) + file `.cts`. Ghi `.tmp-audit/` vào `.git/info/exclude`.
2. **Auth 1x & Anti-False-Positive**: Tách `auth.setup.cts` lưu `.tmp-audit/storageState.json` (acc từ env var). Tắt `video`/`trace`, `screenshot: 'only-on-failure'`; chờ `networkidle` + root không rỗng + `CRASH_TEXT_RE`; lọc nhiễu `favicon.ico`, 3P, `401/403` chủ đích.
3. **Circuit Breaker & Chạy Song Song**: Probe 1 route gốc trước — nếu `502`/`503`/CORS vỡ diện rộng -> **DỪNG (`CIRCUIT_BREAKER_OPEN`)**. Chạy `--workers=4..6` (`Select-Object -Last 35`), chỉ đọc `.tmp-audit/error-report.md` (tối đa 1–2 ảnh khi `< 150k` tokens và lỗi layout).
4. **Phân loại `[FE]/[BE]/[Data DB]` trước khi sửa**: Cấm chạm vùng đóng băng (`shared/ui/`, `core/`, `src/scss/`). `<= 5` files 1 domain -> `edit_file` trực tiếp; `> 5` files đa phân hệ -> `/orchestrate` (Swarm).
5. **Re-Verify & Cleanup**: Chạy lại sweep xác nhận **0 `pageerror` / 0 `console.error` / 0 HTTP `>= 400`**, rồi xóa `.tmp-audit/` nếu không cần giữ báo cáo.

## 2. Chế Độ `uat` (6 Bước + Hybrid Browser & Swarm)
1. **Scope & Circuit Breaker**: Chốt màn hình, ma trận vai trò, môi trường, đích xuất. Mở endpoint/màn đầu tiên — nếu `502/503` hoặc CORS preflight vỡ -> **DỪNG ngay**, cấm log bug giả.
2. **Spec & Live Snapshot**: Đúng version Spec; kéo snapshot Bug Tracker / Google Sheets hiện có để chống báo trùng.
3. **Test Thực Tế & Cache Hygiene**: Tối đa `2–3` `browser` subagent (`Model: "flash"`, chỉ dùng khi cần webview UI mà Playwright CLI không thay thế được — cấm `invoke_subagent`/`run_workflow` cho code/research). Lưu ảnh trong subagent, chỉ xuất text ra `scratch/obs_<nhóm>.md` (**phiên chính `>= 150k` & Swarm workers cấm nạp ảnh**). Lưu ý Antigravity App: tải file sẽ dừng chờ user duyệt (`v2.31+`), `<iframe>` khác origin tải ở trạng thái signed-out và ẩn khỏi snapshot/screenshot trừ khi target rõ (`v2.32+`), tab do agent mở tự mute (`v2.38+`). Đặt prefix `[TEST-QA-<luồng>]`, tách dữ liệu theo luồng và dọn sạch 100% sau test.
4. **Phân Loại 4 Nhãn (Read-Only Codebase khi QA)**:
   - `[FE]` (UI/DTO/route) | `[BE]` (API/BR/auth/status + `curl`) | `[Data DB]` (thiếu seed/config môi trường) | `[OOS/Spec]` (ngoài phạm vi/đúng Spec -> không log bug). Cấm tự sửa code/build/deploy trong phiên QA.
5. **Lọc Trùng & Single-Writer**: Refresh snapshot trước khi ghi. Format bug: `Hiện trạng` + `Mong muốn (Spec/BR/MSG)` + account + bước tái hiện/`curl`. Duy nhất **1 tác tử** ghi vào tracker, **chỉ `append`** cuối bảng (không sửa/xóa dòng cũ).
6. **Read-Back & Báo Cáo**: Đọc lại đuôi tracker xác minh khớp hàng/cột; báo tổng `Pass`/`Fail`, bug mới kèm `[FE]/[BE]/[Data DB]` và link.
- **Goldfish-By-Default Verification & Hybrid Quy Mô Lớn**: Tác tử viết code tính năng KHÔNG tự ký PASS cho `sweep`/`uat`. Mặc định dùng fresh non-forked `swarm` Goldfish worker (`workspace: "inherit"`, Read-Only, `Gemini 4 Hydrogen (Low)` cho triage hoặc `Medium` cho `bug-verifier`; lỗi/timeout ghi `not run`) đọc báo cáo `error-report.md` / `obs_*.md` để thẩm định & lọc trùng -> Single-Writer ghi batch + read-back.
