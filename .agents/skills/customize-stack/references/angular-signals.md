# Preset Angular 19–21 Standalone + Signals (`glob: "**/*.{ts,html,scss}"`)

- **Lint & Verification (1 lần cuối)**: `pnpm lint` (Biome/ESLint) — cấm `biome format --write` trùm lên `core/`/`layout/`; check `git diff --stat` không chạm `shared/ui/`, `shared/utils/`, `core/`, `src/scss/`.
- **Architecture & Signals**:
  - 100% Standalone + `ChangeDetectionStrategy.OnPush` + Signals (`signal`, `computed`, `input`, `output`, `inject()`; cấm `NgModule`, constructor DI, `@Input`/`@Output`, `*ngIf`/`*ngFor` — dùng `@if`/`@for (...; track ...)`/`@switch`).
  - Cấu trúc `features/<domain>/{data-access, pages, components, models}` + `<domain>.routes.ts` (lazy-load, route guard, `MODULE_ACCESS`, menu).
  - Luồng bất biến: `Component -> Facade -> Abstract XxxApi -> XxxMockApi | XxxHttpApi` (binding duy nhất tại `api.providers.ts`; Component cấm inject `XxxApi`/`HttpClient`; cấm import `mock/` ngoài `mock/` và `api.providers.ts`).
  - 1 Facade/thực thể; gộp màn Thêm/Sửa/Xem tương đồng bằng `mode`.
- **Angular Gotchas**:
  - Đọc `rxResource` qua guard `hasValue()`; `toSignal(http$)` bắt buộc bọc `catchError`.
  - Cleanup: `takeUntilDestroyed(destroyRef)` / `take(1)` / `DestroyRef.onDestroy()` (cấm `OnDestroy`).
  - Anti Double-Toast: request tự bắt lỗi phải truyền `silentHttpErrors([status])`.
  - UI/Form Traps: `effect()` reset form phải bọc `untracked(...)`; dialog `[focusOnShow]="false"` + `appendTo="body"` (kể cả select/datepicker bên trong); cấm `new Date()` mới trong template binding; dùng design tokens; cấm `[innerHTML]`/`bypassSecurityTrust*` với raw data; icon-only button có `aria-label`.
