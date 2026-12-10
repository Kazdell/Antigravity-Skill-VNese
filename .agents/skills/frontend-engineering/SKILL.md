---
name: frontend-engineering
description: "[react|tailwind|audit] React/Next perf, Tailwind v4, A11y audit. T: tối ưu FE, React, Tailwind, web audit."
---

# /frontend-engineering — React/Next Performance, Tailwind v4 & Web Audit

> Respect `Frozen DS > DESIGN.md > /ui-design`. NEVER run `tsc`/`build` when live watcher is active.

## 1. Modes
- `react` *(R/W)*: 4-tier React/Next.js perf optimization + Composition & React 19 patterns.
- `tailwind` *(R/W)*: Tailwind CSS v4 (`@theme`, OKLCH, `@custom-variant dark`, `@starting-style`), CVA + `cn()`.
- `audit` *(Read-Only default)*: 16-point Web Guidelines + A11y + Perf scan -> `| Severity | file:line | Area | Fix |` + `slop-check.py`.

## 2. `react` — Priority Tiers & Composition
1. **Tier 1 — Async Waterfalls (`CRITICAL`)**: Run independent fetches via `Promise.all()`; initiate promises early, `await` late; isolate slow blocks in `<Suspense>`.
2. **Tier 2 — Bundle Size (`CRITICAL`)**: Direct imports (ban barrel imports of icon/chart libs); lazy-load heavy modals/editors/charts (`next/dynamic` / `React.lazy`); defer 3P analytics post-hydration.
3. **Tier 3 — Server / RSC (`HIGH`)**: Server Components by default (`'use client'` strictly on interactive leaves); serialize minimal props Server -> Client (no raw ORM objects); dedup per-request via `React.cache()`; verify auth inside every Server Action.
4. **Tier 4 — Client State & Re-renders (`MED`)**:
   - Compute derived state inline (ban `useEffect` state syncing); never declare child components inside render; use functional `setState(prev => ...)` & `startTransition` for heavy filtering; use ternary `cond ? <A /> : null` (never `count && <A />`).
   - Lists `> 50` items -> virtualization or `content-visibility: auto`.
5. **Composition & React 19**: Ban boolean prop explosion -> Compound Components + Explicit CVA Variants; React 19 uses direct `ref` prop (drop `forwardRef`) and `use()` over `useContext()`.

## 3. `tailwind` — Modern Token Architecture
- CSS-first `@import "tailwindcss";` + `@theme` with perceptually uniform **OKLCH** tokens: `Brand -> Semantic (--color-canvas/surface/ink/accent/border) -> Component`.
- Dark mode via `@custom-variant dark (&:where(.dark, .dark *));`; entry transitions via `@starting-style`; component variants via **CVA** + `cn()` (`clsx` + `tailwind-merge`).

## 4. `audit` — Web Interface Guidelines & React Evidence Audit
- Load [references/react-tailwind-checklist.md](./references/react-tailwind-checklist.md) for 16-area Web inspection & React Leverage Audit rubric.
- Run static evidence scans: `python -B .agents/skills/ui-design/scripts/slop-check.py <src_dir>` and (for React repos, when user permits CLI scan) `npx react-doctor@latest` (verify fixes with `--scope changed`).
- **Evidence & Leverage Gate**: Confirm every finding at exact `file:line`; rank by **impact / effort** (`HIGH` bug/hot-path -> `MEDIUM` bounded waste -> `LOW` hygiene); **never invent a new canonical pattern** when the repo already has an exemplar. Report 2–4 additive **Missed Opportunities** (Error Boundary, Suspense, optimistic UI, context split) separately, then stop for user selection before editing.
