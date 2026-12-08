# Design Catalog & Component Craft (On-Demand)

## 1. Core Archetypes
| Archetype | Fit | Surface/Color | Type/Rhythm |
|---|---|---|---|
| **Dark Craft** | IDE, DevTools, AI CLI, Infra | `#090A0D–#111216`, `rgba(255,255,255,.08)` hairline, 1 accent, no wide shadow | Geometric sans `-0.02em` headings, Mono `tabular-nums` |
| **Editorial Paper** | Docs, B2B SaaS, Education | Warm paper `#FAF8F5–#FFF`, ink `#171717`, scale+whitespace over borders | Serif display + clean Sans (or Neo-grotesk), `60–72ch` |
| **AI-Native** | AI assistants, Semantic search | Minimal shell around central prompt/canvas, progressive disclosure | Focused whitespace, restrained teal/blue accent |
| **Data-Dense** | ERP, CRM, Admin, Gov | Neutral slate + 1 brand + semantic status, hairline tables | `DENSITY >= 7`, `tabular-nums`, decision cols first, 1-row filters |

## 2. Domain Starting Points (Verify WCAG via `contrast-check.py`)
- **SaaS/Ops**: `#F8FAFC`/`#0F172A`/`#0F766E` or `#1D4ED8`; `Plus Jakarta Sans` + `IBM Plex Mono`. Avoid purple-pink gradients, 4 identical KPI cards.
- **Fintech**: `#FFF`/`#111827`/`#047857` or `#1E3A8A`; `Manrope`/`Be Vietnam Pro` + `JetBrains Mono`. Avoid neon, fake counter animations.
- **Health/Edu/Gov**: `#FDFCF9`/`#1C1917`/`#0369A1`; `Be Vietnam Pro`/`Source Sans 3`. Avoid low contrast, hairline fonts, tech jargon.
- **Retail/F&B**: Clean light `#FFFDF9` showcasing real product photos + 1 brand color; `Newsreader`/`Lora` + `Be Vietnam Pro`. Avoid forced dark mode/glass over photos.
- **DevTools/Sec**: `#0B0D12`/`#E5E7EB`/`#38BDF8` or `#F59E0B`; `Geist`/`IBM Plex Sans` + `IBM Plex Mono`. Avoid neon glow boxes.
- **Game/Creative**: Material-driven art direction + legible HUD sans; scrim behind text on dynamic backgrounds.

## 3. Chart Selection (Rule: 1 actionable question; if 1 sentence or 4-row table is clearer -> drop chart)
- **Trend (1–3 series)**: Line/Area (labeled Y-axis, no vertical grid). Avoid pie, 3D, >5 lines.
- **Ranking**: Sorted Horizontal Bar + direct end labels. Avoid radar, >5-slice donut.
- **Share (<=5 parts)**: 100% Stacked Bar or table + mini progress bar. Avoid rainbow pie.
- **Detail/Status**: Clean table (`tabular-nums`, status/action cols first). Avoid nested cards.
- **Single KPI**: Big value + real comparison delta (`+4.2% MoM`). Avoid giant gauges.

## 4. Layout Anti-Convergence & Component Craft
- **Rhythm**: `Persuade` -> alternate layouts (Split 60/40 -> Comparison -> Proof -> Compact CTA), never repeat 3-col grids, no next-section peek at `1440x900`. `Operate` -> 1 Primary Workflow (`>= 65%` viewport). Test `1440/1024/768/390`.
- **Layering**: Sidebar matches canvas (hairline `1px` separation). Inset inputs (1 step darker/deeper). **1-Declaration Elevation**: hairline border XOR layered shadow (`0 0 0 1px rgba(0,0,0,.06), 0 2px 4px rgba(0,0,0,.04), 0 8px 16px -4px rgba(0,0,0,.06)` light; `1px rgba(255,255,255,.08)` + `+2-4%` lightness dark). **Concentric Radius**: `outer = inner + pad`.
- **Component Stack**: Native HTML (`<button>`, `<dialog>`, `<details>`, `<label>`) -> Headless primitives (Radix/Ark/React Aria/CDK for focus-trap) -> `Token -> Semantic -> CVA Variant -> Utility`. Ban boolean prop explosion -> use Compound Components + CVA.
- **Tailwind v4 OKLCH Starter**:
```css
@import "tailwindcss";
@custom-variant dark (&:where(.dark, .dark *));
@theme {
  --color-canvas: oklch(0.985 0.003 90); --color-surface: oklch(1 0 0); --color-surface-inset: oklch(0.962 0.004 90);
  --color-ink: oklch(0.18 0.01 260); --color-ink-muted: oklch(0.46 0.01 260);
  --color-accent: oklch(0.52 0.14 195); --color-accent-ink: oklch(0.99 0 0);
  --color-border: oklch(0.89 0.006 260); --color-danger: oklch(0.55 0.21 25);
  --ease-out-craft: cubic-bezier(0.23, 1, 0.32, 1); --ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
}
html { overflow-x: clip; color-scheme: light dark; }
::selection { background: color-mix(in oklch, var(--color-accent) 22%, transparent); color: var(--color-ink); }
:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
```
