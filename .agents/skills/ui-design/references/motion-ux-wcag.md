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

## 3. Surface, Overlay & Icon Polish (Exact Values)
- **Concentric Radius**: `outer = inner + pad + border`; past `24px` padding or deliberately asymmetric padding, treat layers as separate surfaces with their own radius tokens.
- **Optical Alignment**: When geometric centering looks off, nudge visually — buttons take `2px` less padding on the icon side; shift asymmetric glyphs (e.g., play triangle) toward their visual weight.
- **Shadow Rings & High Contrast**: Shadow-ring elevation (`box-shadow: 0 0 0 1px ...`) MUST include `border: 1px solid transparent` so `forced-colors` mode still renders edges. Keep real borders on inputs (`>= 3:1`), dividers, tables, and selected states.
- **Content Image Outlines**: Add `1px` inset outline in pure black/white (`oklch(0 0 0 / 0.1)` light, `oklch(1 0 0 / 0.1)` dark) to prevent edge blending; never use tinted neutral/accent hues; skip transparent logos/illustrations.
- **Pointer & Scroll Containment**: Wrap plain-CSS/TW3 `:hover` inside `@media (hover: hover)` (built-in on Tailwind v4) so touch taps never latch; set `-webkit-tap-highlight-color: transparent` on custom pressed controls; add `overscroll-behavior: contain` to scrollable dialogs, drawers, menus, and side panels.
- **Icons**: Match icon stroke to adjacent font-weight (`1.5px` @ 400 -> `2.5px` @ 700); stick to 1 icon library per surface; use 1 SVG with `currentColor` (outline default, fill active; never separate SVGs per state); mirror only directional icons under `dir="rtl"`.

## 4. Critique Proof Gate (Read-Only Evidence Protocol)
Before reporting any UI critique finding, require all **3 Proofs** then run a **Falsify/Vet pass**:
1. **Contract**: Cite a binding design token/rule or direct UI contradiction in the same task (omissions, names, or "prefer" are NOT contracts).
2. **Runtime**: Trace that the cited owner/value actually reaches the target surface at runtime (no cross-layer guesses).
3. **Correction**: State **one** deterministic fix naming exact existing token/variant/exemplar; drop any candidate that has multiple ambiguous choices or invents product intent.
- **Falsify & Cap**: Re-open cited files to try disproving each candidate; drop duplicates or deliberate exceptions; order survivors by confidence + leverage and **cap at top 3** + 1 `Improve first` pick. Wait for user selection before editing or writing implementation plans.

## 5. Purpose-Gate (No 1-line purpose -> cut it)
- Glassmorphism/Glow: max 1–2 focal elements/page (never blanket navbar/cards/buttons).
- Radius/Shadow: consistent scale (never `9999px` on every box); shadow only for deliberate elevation.
- Color/Font: 2–3 core + 1 accent; avoid default `Inter`/`Space Grotesk`/`JetBrains Mono` without reason; dark mode only when domain-fit or full light/dark toggle exists.

## 6. WCAG 2.x Reference Table (Used by `contrast-check.py --selftest`)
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
