---
trigger: glob
glob: "**/*.{ts,tsx,js,jsx,html,vue,svelte,scss,css}"
---

# FRONTEND HARD GATES

1. **Precedence & Frozen DS (Tier 1)**: `Frozen DS > DESIGN.md > /ui-design > /frontend-engineering`. NEVER edit/add inside `shared/ui/`, `core/`, `src/scss/` — if required, STOP and report `DESIGN_SYSTEM_CHANGE_REQUIRED`. Under Frozen DS, `/ui-design` runs `extract`/Safe-Surface only.
2. **Navigation & Build**: NEVER read `*.routes.*`/`router.*` or recurse `node_modules|dist|build|.next|.angular` (locate via `Select-String` -> `read_file`). NEVER run `tsc`/`build` while a live dev watcher is running (unless user explicitly asks).
3. **Architecture & Utils**: Flow `Component -> Facade -> Abstract Api -> MockApi|HttpApi`; pick Mock/Http in 1 provider file (Components NEVER inject `HttpClient`/`XxxApi` or import `mock/`). Inline error requests MUST set silent-toast flag (`silentHttpErrors`) to prevent double-toast. Validate once at `validate()`/`onSubmit()`. Reuse shared auth/format/download helpers; flatten conditionals; clean up subscriptions/timers on unmount.
4. **Craft & Perf Pointers**:
   - New UI, `DESIGN.md`, visual critique/polish, anti-slop, motion/a11y -> load `/ui-design` (run `python .agents/skills/ui-design/scripts/slop-check.py <src_dir>` 1x after non-frozen UI edits).
   - React/Next.js perf, RSC, Tailwind v4 `@theme`/OKLCH/CVA, 16-area Web Audit -> load `/frontend-engineering`.
