# Hexagon Release Gate — 6-Axis Rubric & Capture Guide

> Loaded on-demand ONLY for `/quality-gate release` and `/quality-gate release-fix`.
> Every score (`0.0–10.0`) requires real execution evidence. Floor = `7.5` (configurable via `--floor`).

## 1. Six Axes, Evidence Requirements & Scoring Anchors

| # | Axis Key | Focus | Minimum Mandatory Evidence | Hard-Fail Cap |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `reliability` | Correct logic, zero crash, safe persistence (atomic write / backward-compat schema) | Real build + unit/integration test output (`exit 0`); persistence/migration check | No real build/test run -> **`<= 4.0` (`FAIL`)** |
| 2 | `performance` | Fast startup, non-blocking UI, lean binary/bundle & memory | Real timing/size numbers (ms boot, ms core action, profiler/benchmark, binary or bundle KB/MB) | No real measurement -> **`<= 5.0` (`FAIL`)** |
| 3 | `visual` | Ship-ready craft, zero layout overflow/clipping/broken icons, theme parity | **Launch real app + capture screenshots** (main Dark/Light if supported, key views/tabs, `min_size`/mobile) + visually inspect via `read_file` (+ `slop-check.py` / `contrast-check.py` on Web) | No real app launch & `read_file` screenshot check -> **`<= 3.0` (`HARD-FAIL`)** |
| 4 | `usability` | Clear flows, hard to misclick, instant state feedback | Live check of Loading/Busy, Empty state, actionable Error messages, Confirm/Undo/Sandbox for risky actions | Unverified states -> **`<= 5.0` (`FAIL`)** |
| 5 | `security` | Safe on user's OS/data, zero leaked secrets, least privilege | `sonar analyze secrets` / OWASP/CWE audit (UAC/CORS/Auth/injection); prove tests never touch live user config/OS | Unscanned secrets/auth -> **`<= 5.0` (`FAIL`)** |
| 6 | `shipping` | Clean packaging, maintainability & customer supportability | App/window/favicon icons, manifest/metadata, `0 warnings` (lint/clippy/typecheck), diagnostic logs, docs/changelog match build, zero `.map` leaks | Warnings or broken packaging -> **`<= 6.0` (`FAIL`)** |

### Score Bands (`0.0–10.0`)
- **`9.0–10.0` (Commercial Ready)**: Exceeds target, verified edge cases, zero known P1/P2 defects.
- **`7.5–8.9` (Ship / GO)**: Meets release floor with verified evidence; only minor P3 polish items remain.
- **`5.5–7.4` (Near-Miss / NO-GO)**: Works partially but has visible gaps, warnings, jank, or missing UX states.
- **`0.0–5.4` (Blocked / HARD-FAIL)**: Unverified (evidence cap hit), crashes, broken layout, or security/data hazard.

## 2. App-Type Adaptations
- **Desktop Native (Rust/Iced, Tauri, Electron, .NET/WPF)**:
  - Capture main window (Dark/Light), key tabs/dialogs, and `min_size` window via Windows `PrintWindow` / PowerShell helper.
  - Measure cold start ms, binary/installer MB, and peak RSS MB.
  - System/network/DB apps: **MUST** isolate via temp config directory or read-only/preview non-UAC flag (`--preview`, `--config <tmp>`); NEVER mutate live user OS/network/DB.
- **Web App / SaaS (React/Next/Angular/Vite)**:
  - Run Playwright CLI (`1440x900` desktop + `375x812` mobile, Dark/Light if supported) + `python -B .agents/skills/ui-design/scripts/slop-check.py <src>` + `contrast-check.py` on primary palette.
  - Measure bundle size (`dist/`/`.next/`), zero console/page errors, zero HTTP `>= 400`, zero `.map` files in production output.
- **CLI / Library / Plugin** *(when no GUI exists)*:
  - Axis 3 (`visual`) adapts to **CLI Output & DX Craft**: `--help` legibility, structured error formatting, ANSI/NO_COLOR compliance, exit codes, and real terminal output capture inspected directly.

## 3. Live Visual Capture Recipes (Zero External Plugins)

### Web App (Playwright CLI / Node one-liner)
```bash
npx playwright screenshot --viewport-size="1440,900" http://localhost:<port> <artifact_dir>/shot-desktop.png
npx playwright screenshot --viewport-size="375,812" http://localhost:<port> <artifact_dir>/shot-mobile.png
```

### Windows Desktop Native (`PrintWindow` PowerShell snippet)
```powershell
# Launch app in isolated/preview mode, wait for MainWindowHandle, capture via PrintWindow (works even if occluded)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public struct RECT { public int Left, Top, Right, Bottom; }
public static class WinCap {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdc, uint flags);
}
"@
$p = Start-Process "<app.exe>" -ArgumentList "<isolated_preview_args>" -PassThru
Start-Sleep -Seconds 2; $p.Refresh()
$r = New-Object RECT; [WinCap]::GetWindowRect($p.MainWindowHandle, [ref]$r) | Out-Null
$bmp = New-Object System.Drawing.Bitmap(($r.Right - $r.Left), ($r.Bottom - $r.Top))
$g = [System.Drawing.Graphics]::FromImage($bmp); $hdc = $g.GetHdc()
[WinCap]::PrintWindow($p.MainWindowHandle, $hdc, 2) | Out-Null
$g.ReleaseHdc($hdc); $bmp.Save("<artifact_dir>/shot-main.png"); $g.Dispose(); $bmp.Dispose()
Stop-Process -Id $p.Id -Force
```

## 4. Input JSON Schema for `scripts/hexagon-gate.py`
```json
{
  "app": "MyApp",
  "version": "v1.2.0",
  "app_type": "desktop",
  "floor": 7.5,
  "evidence_flags": {
    "build_test_ran": true,
    "perf_measured": true,
    "visual_inspected": true,
    "ux_checked": true,
    "security_scanned": true,
    "shipping_checked": true
  },
  "axes": {
    "reliability": { "score": 8.8, "evidence": "cargo test: 42/42 passed (0.8s)", "gap": "Add corrupt-file recovery test" },
    "performance": { "score": 8.2, "evidence": "Cold boot 190ms, binary 6.4MB, 28MB RSS", "gap": "Trim startup font scan (-40ms)" },
    "visual":      { "score": 7.9, "evidence": "shot-dark.png, shot-min.png verified via read_file", "gap": "Tighten tab bar padding at min_size" },
    "usability":   { "score": 8.0, "evidence": "Busy/Empty/Error/Undo verified live", "gap": "Add keyboard shortcut hint on primary CTA" },
    "security":    { "score": 9.0, "evidence": "sonar secrets 0 findings; isolated tmp config", "gap": "None" },
    "shipping":    { "score": 8.4, "evidence": "0 clippy warnings, icon+manifest+changelog synced", "gap": "Add crash-log export button" }
  },
  "screenshots": ["shot-dark.png", "shot-min.png"]
}
```
