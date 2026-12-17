# Octagon 8-Pillar Rubric & Capture Guide

> Default `hexagon-gate.py --mode octagon` (floor `>= 7.5`; `--mode hexagon` keeps 6 legacy keys in §4).

## 1. Eight Pillars, Flags & Hard-Fail Caps
| # | Pillar Key | Flag Key | Mandatory Evidence | Hard-Fail Cap |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `availability` | `availability_checked` | OS single-instance lock, boot/recovery, child kill, no hang | `<= 5.0` |
| 2 | `reliability` | `build_test_ran` | Real build+test `exit 0`, zero panic, atomic I/O | `<= 4.0` |
| 3 | `performance` | `perf_measured` | `perf_probe.py`: boot ms, RAM, binary MB, **Idle CPU% `<= 10%` (desktop)** | `<= 5.0` (`<= 6.5` if Idle CPU `> 10%`) |
| 4 | `scalability` | `scalability_checked` | Concurrency/slot bounds, O(N) hot path & duplicate-load check | `<= 5.5` |
| 5 | `maintainability` | `maintainability_checked` | Paraphrase-First + `/shrink scan` + god-file/test-skew audit | `<= 5.5` |
| 6 | `security` | `security_scanned` | `sonar analyze secrets` / OWASP/CWE; sandboxed tests | `<= 5.0` |
| 7 | `ux_visual` | `visual_inspected` | Isolated launch + screenshots via `read_file` + `/ui-evaluator` | `<= 3.0` |
| 8 | `observability_shipping` | `observability_checked` | Diagnostic logs, `0` warnings, `/shrink weigh`, manifest/docs, no `.map` | `<= 6.0` |

Any `goldfish_workers[w] != "completed"` (or missing/`"not run"`) forces `NO-GO`.

## 2. App-Type Rules
- **Desktop Native**: `PrintWindow` capture (Dark/Light, key views, `min_size`), cold boot ms, RSS MB, Idle CPU%; isolate via temp config/`--preview` (never mutate live OS/user state).
- **Web App**: Playwright `1440x900` + `375x812`, `slop-check.py`, `contrast-check.py`, bundle size, 0 console/`>=400` errors, 0 `.map`.
- **CLI / Lib**: Pillar 7 scores DX Craft (`--help`, error format, `NO_COLOR`, exit codes, real output inspected).

## 3. Capture Recipes
Web: `npx playwright screenshot --viewport-size="1440,900" http://localhost:<port> <artifact_dir>/shot-desktop.png` (`375,812` mobile).
Win32 (`PrintWindow` PowerShell, launch isolated, capture `MainWindowHandle`, kill spawned PID):
```powershell
Add-Type -AssemblyName System.Drawing
Add-Type 'using System; using System.Runtime.InteropServices; public struct RECT{public int Left,Top,Right,Bottom;} public static class WinCap{[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out RECT r);[DllImport("user32.dll")]public static extern bool PrintWindow(IntPtr h,IntPtr d,uint f);}'
$p = Start-Process "<app.exe>" -ArgumentList "<isolated_args>" -PassThru; Start-Sleep 2; $p.Refresh()
$r = New-Object RECT; [WinCap]::GetWindowRect($p.MainWindowHandle,[ref]$r)|Out-Null
$bmp = New-Object System.Drawing.Bitmap(($r.Right-$r.Left),($r.Bottom-$r.Top)); $g=[System.Drawing.Graphics]::FromImage($bmp); $hdc=$g.GetHdc()
[WinCap]::PrintWindow($p.MainWindowHandle,$hdc,2)|Out-Null; $g.ReleaseHdc($hdc); $bmp.Save("<artifact_dir>/shot-main.png"); $g.Dispose(); $bmp.Dispose()
Stop-Process -Id $p.Id -Force
```

## 4. `hexagon-gate.py --mode octagon` Input Schema
```json
{
  "app": "MyApp", "version": "v1.2.0", "app_type": "desktop", "floor": 7.5,
  "idle_cpu_pct": 1.2,
  "goldfish_workers": {
    "gf-avail-rel": "completed", "gf-perf-scale": "completed",
    "gf-arch-maint": "completed", "gf-sec-obs-ship": "completed", "gf-ux-visual": "completed"
  },
  "evidence_flags": {
    "availability_checked": true, "build_test_ran": true, "perf_measured": true,
    "scalability_checked": true, "maintainability_checked": true, "security_scanned": true,
    "visual_inspected": true, "observability_checked": true
  },
  "axes": {
    "availability": {"score": 8.5, "evidence": "CreateMutexW + launch/kill OK", "gap": "None"},
    "reliability": {"score": 8.8, "evidence": "cargo test 144/144", "gap": "Atomic fallback"},
    "performance": {"score": 8.2, "evidence": "perf_probe: 62MB WS, 1.2% idle CPU", "gap": "None"},
    "scalability": {"score": 7.8, "evidence": "5 companions capped", "gap": "Lazy load poses"},
    "maintainability": {"score": 8.0, "evidence": "shrink scan clean", "gap": "Split >1kL files"},
    "security": {"score": 9.0, "evidence": "sonar secrets 0", "gap": "None"},
    "ux_visual": {"score": 7.9, "evidence": "shot-main.png via read_file", "gap": "Tab padding"},
    "observability_shipping": {"score": 8.4, "evidence": "0 clippy warnings, log rotation", "gap": "None"}
  },
  "screenshots": ["shot-main.png"]
}
```
Legacy `--mode hexagon`: `axes` keys `reliability`, `performance`, `visual`, `usability`, `security`, `shipping`; `evidence_flags` `build_test_ran`, `perf_measured`, `visual_inspected`, `ux_checked`, `security_scanned`, `shipping_checked`.
