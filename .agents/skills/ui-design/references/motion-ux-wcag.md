# Motion Physics, Micro-UX, Purpose-Gate & WCAG Reference (On-Demand)

## 1. Frequency-Gated Motion & Physics
- **100+/day** (shortcuts, command palette, fast tabs, bulk checkboxes): **`0ms`** (zero animation).
- **10–50/day** (dropdown, tooltip, hover, popover): `<= 120–150ms`.
- **Occasional** (modal, drawer, onboarding): `200–300ms` (max `450ms`).
- **Curves**: Entrance `--ease-out: cubic-bezier(0.23,1,0.32,1)`; Drawer `--ease-drawer: cubic-bezier(0.32,0.72,0,1)`; Move `--ease-in-out: cubic-bezier(0.77,0,0.175,1)`. **NEVER `ease-in`** for UI entrance.
- **Scale/Origin**: Open from `scale(0.95) + opacity: 0` (never `scale(0)`); `:active` press `scale(0.97)`; popovers scale from trigger `transform-origin`. Interruptible drags -> spring (`bounce 0.1–0.3`). Animate ONLY `transform`/`opacity` + `@media (prefers-reduced-motion: reduce)`.

## 2. Micro-UX & Browser Surfaces
- Theme `::selection`, `caret-color`, `:focus-visible`, `text-underline-offset`, `color-scheme: light dark`.
- Forms: `Enter` submits; set `name`, `autocomplete`, `inputMode`, `spellCheck={false}` (emails/IDs); **NEVER block `paste`**; inline errors state how to fix + focus first invalid field; prevent double-submit.
- Focus: trap inside open modal/drawer; `Escape`/close restores focus to trigger; `scroll-margin-top` prevents sticky header hiding `:focus-visible`.
- Stability: `font-variant-numeric: tabular-nums` on numbers/prices/timestamps; `min-w-0` on flex children with `truncate`; `text-wrap: balance` on long headings.

## 3. Purpose-Gate (No 1-line purpose -> cut it)
- Glassmorphism/Glow: max 1–2 focal elements/page (never blanket navbar/cards/buttons).
- Radius/Shadow: consistent scale (never `9999px` on every box); shadow only for deliberate elevation.
- Color/Font: 2–3 core + 1 accent; avoid default `Inter`/`Space Grotesk`/`JetBrains Mono` without reason; dark mode only when domain-fit or full light/dark toggle exists.

## 4. WCAG 2.x Reference Table (Used by `contrast-check.py --selftest`)
| Pairing (text on background) | Ratio | Normal text (4.5) | Large text (3.0) |
|------------------------------|-------|-------------------|------------------|
| Black on white | 21.00 | Pass | Pass |
| White on black | 21.00 | Pass | Pass |
| White on #333333 | 12.63 | Pass | Pass |
| White on #666666 | 5.74 | Pass | Pass |
| #777777 on white | 4.48 | Fail | Pass |
| #777777 on #070707 | 4.50 | Fail | Pass |
| White on #888888 | 3.54 | Fail | Pass |
| White on #999999 | 2.85 | Fail | Fail |
| #555555 on black | 2.82 | Fail | Fail |
