---
name: ui-evaluator
description: "[score|compare|gate] Independent pixel-only UI evaluator (0-10, ceiling caps, zero edit). T: chấm điểm UI, đánh giá UI."
---

# /ui-evaluator — Independent Adversarial UI Judge (Read-Only)

> **Hard Goldfish Isolation (Default)**: This skill is a **100% Read-Only visual critic** — NEVER edit app source code, CSS, or `DESIGN.md` during evaluation. When scoring UI edited earlier in the same conversation, **default to spawning a fresh non-forked `swarm` Goldfish worker** (`workspace: "inherit"`, Read-Only, `Gemini 4 Hydrogen (Medium)`) given ONLY screenshots + rubric + `ui_score.py` (zero author chat history; timeout/error = `not run`).
> **Zero Author Bias**: NEVER trust author claims, `DESIGN.md` promises, `cargo check`, or WCAG hex logs as proof of visual quality. **Grade ONLY rendered pixels** (real screenshots). **0 screenshots = `UNVERIFIED (0.0/10)`**.

## 1. Modes
| Mode | Purpose | Required Input |
| --- | --- | --- |
| `score` *(default)* | Brutally honest 0.0–10.0 visual audit of current UI + prioritized surgical fixes | `>= 1` live screenshot (ideally `2–4` key views + narrow/media states) |
| `compare` | Measure real before -> after progress (`+0.7` vs genuine architectural leap) | Previous screenshot(s) + score (`--prev`) + new screenshot(s) |
| `gate` | Go/No-Go visual release gate (`--gate 7.5` utility / `8.5` high-craft) | Key screen screenshots (`>= 2` states); exits non-zero if below floor |

## 2. Mandatory 4-Step Protocol
1. **Acquire Real Pixels**: Inspect target PNGs via `read_file` (Web: `1440x900` + `390x844`; Desktop: `1280x800` primary tabs + wallpaper ON + narrow `900px`). If missing, ask user OR run non-destructive capture only (`0` code edits).
2. **Computational Pixel Telemetry + 5-Second Eye Check** *(load [references/rubric-and-caps.md](./references/rubric-and-caps.md))*:
   - **MUST run objective pixel telemetry first** (eliminates subjective self-inflation):
     `python -B .agents/skills/ui-design/scripts/aesthetic-audit.py <shot1.png> [<shot2.png>] [--ref docs/design-refs/<ref>.png]`
   - Anchor to **2 commercial benchmarks** (default game/mod/desktop tools: **Steam Desktop & Wand (WeMod)**; dev tools: Linear/Raycast/Zed/Halloy; web SaaS: Stripe/Vercel/Notion). If `docs/design-refs/` has PNGs, inspect `1` ref PNG side-by-side via `read_file`.
   - Run **4 Instant Eye Tests** before D1–D8: *(1) 0.5s Gut Check* (commercial app vs hobbyist skin), *(2) 80% Squint Accent Count* (`<= 1` primary), *(3) Visible Borders (`<= 15`) & Backdrop Purity*, *(4) Weakest-Link Hunt* (1 cheapest element).
   - Merge all `suggested_caps` from `aesthetic-audit.py` + visually observed **Ceiling Caps** (`CAP-45`: `media_bleed`, `wireframe_spam`, `broken_layout`, `wrong_os_semantics` | `CAP-50`: `low_craft_graphics` | `CAP-60`: `monogram_crud`, `diacritic_kerning`, `redundant_chrome`, `bottom_void_skew`, `flat_widgets_clones`, `accent_dilution`, `border_cage` | `CAP-75`: `missing_microcraft`, `single_state_only`).
3. **Deterministic Capped Score (Anti-Inflation)**:
   ```powershell
   python -B .agents/skills/ui-evaluator/scripts/ui_score.py --app "<AppName>" --scores D1=5.5,D2=6.0,D3=5.5,D4=5.5,D5=5.5,D6=6.0,D7=6.0,D8=6.5 --caps monogram_crud,diacritic_kerning --prev 5.0
   ```
4. **Emit Report** *(exact schema in [references/rubric-and-caps.md](./references/rubric-and-caps.md))*: Verdict Header (Raw vs Capped + Delta) -> 5-Second Eye Check -> Scorecard -> Pixel Defect Table (`Fixable-in-Stack` vs `Stack-Ceiling`) -> Top `<= 5` ROI fixes -> Toolkit Ceiling & optional Coder Brief.

## 3. Anti-Flattery Hard Rules
- NEVER award `>= 8.0/10` to a flat admin/CRUD screen or checklist-compliant UI (good font + WCAG badges) that still fails visual restraint (`> 18` borders, `>= 4` competing bright accents, dirty-glass bleed, or dark clone cards for light presets).
- ALWAYS enforce the **Weakest-Link Law**: 1 cheap pixelated graphic, gradient banding patch, HUD corner reticle, or wrong OS icon drags the whole screen below commercial grade — never average it away.
- ALWAYS inspect **Vietnamese/Unicode diacritic kerning** (flag split gaps like `"Sẵn  sàng"` or `"4  hồ  sơ"`), **equal-height column bottoms**, **duplicated sidebar/home buttons**, and **real vs placeholder domain media**.
- In `compare` mode, NEVER exaggerate cosmetic hygiene tweaks (`+0.5–0.8`) as a major overhaul; report the exact pixel-verified delta honestly.
- Always state the **practical ceiling of the current UI toolkit** (e.g., `Iced 0.13` ~`8.0–8.5/10` vs `Tauri v2 + Tailwind/shadcn` `9.0–9.5/10`) when visual goals exceed the engine's rendering primitives.

## 4. Self-Verification (`1x`)
```powershell
python -B .agents/skills/ui-evaluator/scripts/ui_score.py --selftest
python -B .agents/skills/ui-design/scripts/aesthetic-audit.py --selftest
```
