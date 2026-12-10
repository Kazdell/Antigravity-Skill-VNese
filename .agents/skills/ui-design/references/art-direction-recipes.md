# Art-Direction, Optical Materiality & Visual Perception Recipes (On-Demand)

> **Purpose**: Bridge the gap between *knowing what is ugly* and *crafting commercial-grade visual beauty*. Load before `discover`/`redesign`/`polish` or whenever elevating a UI from `5–6/10` to `8.5–9.5/10`.

## 1. The Subtraction-First Composition Method ("Zero-Border Start")
AI defaults to wrapping every group in `1px` rounded boxes. Invert the workflow:
1. **Pass 1 — Zero Borders**: Lay out the screen with **`0` borders** (`border: none` / `width: 0.0`). Solve all visual grouping strictly via **scale, typography weight, whitespace rhythm (`4/8/16/24/32px`), alignment, and 4-step tonal luminance** (`Canvas -> Rail -> Card -> Hover`).
2. **Pass 2 — Spend Border Budget Surgically**: Only AFTER the layout reads cleanly at `0` borders, spend `<= 10–15` total `1px` borders exclusively on: *(a)* outer structural panel edges (or skip completely if tonal contrast `>= 6%` L*), *(b)* focused/recessed text inputs, *(c)* the single active selection ring.
3. **Pass 3 — Visual Direction Tournament (`explore` mode before heavy coding)**:
   - For greenfield screens or major redesigns, render **2–3 contrasting directions side-by-side** in a fast self-contained HTML preview (`scratch/ui_directions.html` or inline `generative_ui`) BEFORE implementing 500+ lines of app code:
     - **Direction A (Wand Obsidian Calm)**: Deep neutral `#0D0F14`, borderless tonal cards, blurred top mood strip, 1 vivid CTA.
     - **Direction B (Steam Artwork Hero)**: Artwork-led top banner melting into `#0E141B` matte canvas, `2:3` visual covers, compact tabular metadata.
     - **Direction C (Editorial / Light Precision)**: Warm paper `#F6F4EF` or crisp `#F7F7F8`, ink `#111318`, quiet hairline borders, generous whitespace.
   - Let the user pick the winning direction once -> extract its exact tokens into `DESIGN.md` -> implement faithfully.

## 2. Optical Lighting, Atmospheric Backdrops & Anti-Banding Physics
1. **Directional Top-Specular Lighting (Kill Flat Plastic)**:
   - **Primary CTA**: Vertical gradient `+5%` L* at top -> `-3%` L* at bottom + `1px` inner top specular rim (`rgba(255,255,255,0.16)`) + crisp hover lift (`+4%` L* or `-1px` translate).
   - **Elevated Card**: Top border/highlight `rgba(255,255,255,0.08)` brighter than side/bottom (`rgba(255,255,255,0.03)`), paired with soft dark drop shadow (`0 8px 24px rgba(0,0,0,0.32)`).
2. **Steam/Wand Exponential Hero Fade Curve (Never Harsh 2-Stop Linear)**:
   - When fading artwork/banners into solid canvas, use a **5-stop eased opacity ramp** so the seam completely vanishes:
     `0% opacity @ 0% -> 12% @ 30% -> 42% @ 60% -> 82% @ 85% -> 100% solid canvas @ 100%`.
3. **Ambient Hue Tinting (Spotify / Steam Atmosphere)**:
   - Sample the dominant accent hue from the active game/project icon or cover art and project a wide, ultra-soft radial top glow at **`6–9%` opacity** behind the hero header. Zero visual noise, instant product soul.
4. **Anti-Banding Dithering (Dark Mode Essential)**:
   - Large dark gradients on 8-bit displays create ugly concentric rings. Break banding with subtle noise dithering (`±1/255` Bayer/triangular dither in native pixel buffers, or SVG `feTurbulence` grain overlay at `1.5–2%` opacity on web).
5. **Real Frosted Glass Formula**:
   - On Web: `backdrop-filter: blur(20px) saturate(140%)` over `rgba(18,22,30,0.84)`.
   - On Native without live GPU blur (`Iced 0.13`, `egui`): pre-blur wallpaper downscaled `4x` + `fast_blur(sigma 16–24)` + dark edge vignette + matte panels (`alpha >= 0.93`).

## 3. Typography Hierarchy, Ink Restraint & Vietnamese Diacritic Optical Craft
1. **Strict 5-Step Type Ramp**:
   - `Display/Page Title`: `22–26px` SemiBold (`600`), tracking `-0.025em`, `line-height 1.25`.
   - `Section Title`: `15–16px` SemiBold (`600`), tracking `-0.01em`, `line-height 1.35`.
   - `Body / Control`: `13–14px` Regular/Medium (`400/500`), `line-height 1.45`.
   - `Label / Nav`: `12.5–13px` Medium (`500`), `line-height 1.35`.
   - `Meta / Hex / Keycap`: `11–12px` Mono + `tabular-nums`.
2. **Strict 3-Tier Ink Opacity (Ban 15 Random Grays)**:
   - Derive ALL neutral text from 1 ink color (`#E6EBF2` on dark, `#111318` on light): **Primary `94%`** | **Secondary `62%`** | **Muted/Placeholder `38%`**.
3. **Vietnamese & Unicode Diacritic Safety**:
   - Lock **1 full-Vietnamese bundled font family** (`Be Vietnam Pro`, `Inter` v4, or `Plus Jakarta Sans`) across Regular/Medium/SemiBold so OS font fallback NEVER splits words (`"Sẵn  sàng"`).
   - Keep `line-height >= 1.38` on headings and `>= 1.45` on inputs/buttons so stacked diacritics (`ệ`, `ổ`, `ữ`, `ắ`) never clip against top borders.
4. **Optical Alignment Tweaks**:
   - Horizontal button padding = `1.6–2.0x` vertical padding (e.g., `16px x 9px`, pill buttons `+4px` wider).
   - Icons next to labels: size `15–16px` for `13–14px` text (`1.15x`), `gap: 8px`, optical `translateY(-0.5px)`.

## 4. High-Craft Custom Widgets & Reference-DNA Workflow
- **Smooth Color Pickers (`>= 256` Steps)**: Render a continuous `256x256` bilinear HSV/OKLCH RGBA pixel buffer (Web Canvas or Rust `iced::widget::image::Handle::from_rgba`) + `360`-step smooth hue bar + anti-aliased dual-ring reticle (white inner + dark outer ring). Never draw discrete grid cells.
- **True-Surface Theme Preset Cards**: Render each preset as a real scaled **mini-workbench thumbnail** (`mini-rail | mini-surface | mini-text | mini-CTA`) painted with **that preset's actual tokens** (a light theme card renders bright warm paper; dark themes render their exact obsidian/slate/emerald hues) in symmetrical `4` or `6` grids.
- **Computational Aesthetic Eyes (`aesthetic-audit.py`)**:
  - Extract exact Visual DNA from any real `9/10` reference screenshot (`Steam`, `Wand`, `Linear`, `Arc`):
    `python -B .agents/skills/ui-design/scripts/aesthetic-audit.py --extract-dna docs/design-refs/wand.png`
  - Measure objective perception telemetry on live captures (and diff against a reference):
    `python -B .agents/skills/ui-design/scripts/aesthetic-audit.py scratch/ui_capture/home.png --ref docs/design-refs/wand.png`
  - **Hard Gate**: Never override a `FAIL` from `aesthetic-audit.py` (`backdrop_noise_bleed`, `border_cage`, `accent_dilution`, `lonely_void_box`) with subjective self-praise — fix the rendered UI and re-capture until `PASS`.
