# UI Evaluator — Calibrated 8-Dimension Rubric, Ceiling Caps & Report Schema

## 1. Industry Benchmark Anchors (Always Name 2 Before Scoring)
| App Category | `9.0+` Commercial Reference | `8.0` Lean Native Reference | Typical `5–6/10` AI Failure |
| --- | --- | --- | --- |
| **Game Modding / Launcher** | Steam Desktop, Wand (WeMod), Modrinth | Prism Launcher | Lonely dropzone over noisy wallpaper OR SaaS CRUD list with `SA/CH` monogram boxes |
| **Dev / Technical Workbench** | Linear, Raycast, Zed | Halloy (`Iced`), Ghostty | Wireframe boxes-in-boxes, flat 1-color buttons, muddy dark gradients |
| **Web SaaS / Dashboard** | Stripe, Vercel, Notion | Tailwind UI Clean | Generic Inter + purple gradient + nested cards + dead bottom void |

## 2. 8-Dimension Weighted Scorecard (`0.0–10.0` each; total weight `100%`)
| ID | Dimension | Weight | `<= 4.5` (Broken/Slop) | `5.5–6.5` (Clean CRUD) | `8.0–9.0` (High Craft) |
| --- | --- | --- | --- | --- | --- |
| **D1** | First-Impression & Domain Soul | `15%` | Cluttered/amateur; no identity | Clean but looks like generic admin table (`SA/CH` boxes) | Unmistakable domain feel; real icons/artwork/personality |
| **D2** | Spatial Architecture & Balance | `15%` | Lonely box in void OR flat 5-widget wall | Rail/Bento present, but uneven bottoms / `> 25%` dead void | Purposeful focal stage, equal-height columns, balanced fill |
| **D3** | Materiality, Lighting & Depth | `15%` | Wallpaper bleed; nested border spam | Flat surfaces; Rail blends into Canvas; zero lighting | Distinct Rail/Canvas tones, `<= 1` border/group, top rim & real blur |
| **D4** | Typography, Diacritics & Readability | `15%` | Low contrast; unreadable text over media | Readable, but broken VN/Unicode kerning (`"Sẵn  sàng"`) | Unified bundled font, razor-sharp diacritics, tabular nums, hierarchy |
| **D5** | Controls, Graphics & Variety | `10%` | Blocky pickers; toy 3-button preview | Flat 1-color CTAs; 4+ clone presets; half-empty preview | Tactile gradient/rim CTAs, smooth graphics, distinct presets, rich preview |
| **D6** | Chrome, Alignment & Redundancy | `10%` | Wrong OS (`⌘` on Win), light titlebar, bad icons | OS chrome OK, but staggered CTA axis / duplicated nav buttons | Crisp axes, OS-native chrome, exact icons, zero redundant buttons |
| **D7** | Real Data, States & Edge Cases | `10%` | Fake metrics / broken narrow or media state | Happy path OK; narrow/empty/wallpaper states unpolished | Empty/loading/error/narrow (`900px`/`390px`)/media states all verified |
| **D8** | Toolkit Fit & Visual Leverage | `10%` | Fighting toolkit with broken hacks | Standard default widgets only; unleveraged capabilities | Maximizes toolkit strengths (DWM, blur, shadow, motion) cleanly |

## 3. Hard Ceiling Caps (Enforced by `scripts/ui_score.py`)
If ANY defect below is visibly present in rendered screenshots, pass its cap ID to `--caps` — the final score **CANNOT** exceed the cap regardless of the weighted average:

| Cap Tier | Max Score | Trigger ID | Observable Pixel Evidence |
| --- | --- | --- | --- |
| **CAP-45** | `4.5` | `media_bleed` | Sharp wallpaper/video pixels bleed behind text, buttons, or unbacked controls (dirty glass) |
| **CAP-45** | `4.5` | `wireframe_spam` | `>= 2` nested `1px` bordered box layers inside the same visual group |
| **CAP-45** | `4.5` | `broken_layout` | Clipped text, overlapping controls, unreadable contrast, or broken responsive layout |
| **CAP-45** | `4.5` | `wrong_os_semantics` | Mac `⌘` on Windows, Play `▷` on file picker, or jarring light OS titlebar on dark app |
| **CAP-50** | `5.0` | `low_craft_graphics` | Weakest-Link break: coarse pixelated color grid, radial banding, HUD corner brackets (`┌ ┐ └ ┘`), or toy 3-button preview |
| **CAP-60** | `6.0` | `monogram_crud` | Generic 2-letter squares (`SA`, `CH`) representing games/apps/media instead of real icons/art |
| **CAP-60** | `6.0` | `diacritic_kerning` | Visible Vietnamese/Unicode fallback spacing breaks (e.g., `"Sẵn  sàng"`, `"4  hồ  sơ"`) |
| **CAP-60** | `6.0` | `redundant_chrome` | Persistent Sidebar/Topbar items duplicated as large buttons inside Home content |
| **CAP-60** | `6.0` | `bottom_void_skew` | Unequal sibling column bottoms, `> 25%` dead void, orphan odd-grid card, or staggered CTA cluster |
| **CAP-60** | `6.0` | `flat_widgets_clones` | Flat 1-color CTAs + 4+ dark clone preset boxes (e.g., light theme painted dark) or `> 30%` empty preview |
| **CAP-60** | `6.0` | `accent_dilution` | `>= 4` bright accent hotspots competing simultaneously in 1 viewport (fails 80% Squint Test) |
| **CAP-60** | `6.0` | `border_cage` | `> 18` visible rounded-rectangle borders in 1 viewport (boxed setting rows / spreadsheet cage) |
| **CAP-75** | `7.5` | `missing_microcraft` | Clean & accurate utility, but lacks directional lighting, tactile motion, or signature craft |
| **CAP-75** | `7.5` | `single_state_only` | Fewer than 2 distinct states/screens audited (narrow/empty/media states unverified) |

## 4. Verdict Bands & Toolkit Honesty
- `<= 5.5`: **REJECT** (Structural or legibility failure — architectural redesign required).
- `5.6 – 6.9`: **NEEDS_REDESIGN** (Clean-CRUD plateau — fix domain soul, typography, lighting, balance).
- `7.0 – 7.9`: **PASS_UTILITY** (Solid engineering tool — ready for internal/MVP use, needs micro-craft for commercial wow).
- `8.0 – 8.9`: **HIGH_CRAFT** (Production-grade polish matching top lean native/web apps).
- `>= 9.0`: **ICONIC** (Commercial benchmark tier: Linear / Raycast / Modrinth / Apple).
- **Toolkit Ceiling Note**: Explicitly classify every finding as `Fixable-in-Stack` or `Stack-Ceiling` (e.g., pure `Iced 0.13` realistically tops out around `8.0–8.5/10`; hitting `9.0–9.5/10` with real live GPU glass blur + 120fps spring layout + DirectWrite text favors `Tauri v2 + Tailwind/shadcn` or `GPUI`).

## 5. Mandatory Evaluation Output Schema
1. **Verdict Header**: App, Benchmarks (2 — plus `docs/design-refs/` PNG if compared side-by-side), Audited PNG paths, **Raw Score**, **Triggered Caps**, **Final Capped Score (`/10.0`)**, **Delta** *(if `compare`)*, **Verdict**.
2. **5-Second Design-Director Eye Check** *(4 terse bullets)*: `0.5s Gut Reaction` | `80% Squint Hotspots (count)` | `Visible Borders & Backdrop Purity` | `Weakest Link`.
3. **8-Dimension Scorecard Table** *(exact output from `ui_score.py`)*.
4. **Pixel-Verified Defect Table**: `| # | Screenshot | Region | Exact Pixel Symptom | Cap/Axis | Scope (Fixable vs Stack-Ceiling) |`
5. **Top `<= 5` Highest-ROI Fixes**: Ranked by score impact (`+X.X` expected gain), concrete & falsifiable.
6. **Toolkit Ceiling & Next Step**: Honest 2-line recommendation (keep polishing in current stack vs evaluate shell switch) + optional ready-to-paste Coder Brief.
