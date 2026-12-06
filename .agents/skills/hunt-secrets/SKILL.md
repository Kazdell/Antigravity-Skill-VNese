---
name: hunt-secrets
description: "Săn secret lộ (.git, .env, JS/source map, S3/blob, repo/CI logs) kèm bắt buộc xác minh LIVE."
---

# /hunt-secrets — Exposed Credentials & Secret Hunting (Authorized RoE)

> **Validation Gate (BẮT BUỘC)**: Cấm báo cáo chuỗi chỉ vì "trông giống key" (high-entropy string, `.env.example`, token đã rotate). Bắt buộc xác minh **LIVE + chưa rotate**; **tuyệt đối không** dùng secret lộ để truy cập hệ thống ngoài phạm vi `.agents/state/RoE.md`.

## 1. Attack Surface Signals
- **Dotfiles / Configs**: `/.git/HEAD`, `/.env`, `/.env.local`, `/.env.prod`, `/.git-credentials`, `/.aws/credentials`, `/config.json`, `/.npmrc`, `/.netrc`, `/backup.zip`.
- **Client JS & Source Maps**: `main.*.js`, `*.js.map`, webpack chunks, `__NEXT_DATA__`, inline `<script>`, `firebaseConfig`.
- **Cloud / Repos / CI**: S3 (`s3.amazonaws.com/<name>`), GCS (`storage.googleapis.com/<name>/`), Azure Blob (`*.blob.core.windows.net`), GitHub/GitLab org repos/gists, logs CI/CD & `pull_request_target` artifacts.

## 2. Extraction & Live Verification
1. **Exposed `.git/`**: Nếu `/.git/HEAD` trả `ref:` -> dump repo (`git-dumper`) rồi quét history bằng `trufflehog filesystem ./dump --only-verified` / `gitleaks detect`.
2. **JS + Source Maps**: Tái tạo mã nguồn từ `.js.map` (`source-map-explorer`), grep pattern key (`AKIA...`, `AIza...`, `sk_live_...`, `ghp_...`, `xox...`) rồi verify.
3. **Cloud Storage**: Kiểm tra public listing không cần auth (`aws s3 ls s3://<name> --no-sign-request`, `curl "https://storage.googleapis.com/<name>/"`, `?comp=list` cho Azure).
4. **Live Validation**: Chỉ xác nhận key còn sống qua endpoint kiểm tra danh tính an toàn (VD: `aws sts get-caller-identity`, `GET https://api.github.com/user`, `slack.com/api/auth.test`, hoặc `trufflehog --only-verified`) — không ghi/xóa dữ liệu thật.

## 3. Severity & Evidence Hygiene
- `CRITICAL` (cloud admin/prod-DB/org-wide token LIVE); `HIGH` (scoped prod API key LIVE); `MEDIUM` (limited read-only key LIVE); `LOW` (exposed `.git`/config chỉ chứa key đã rotate nếu bản thân lộ file config là lỗ hổng).
- Che `[REDACTED]` phần secret thật trong PoC (`../bb-triage-validator/SKILL.md`), chỉ giữ 4 ký tự đầu/cuối + output lệnh verify danh tính.
