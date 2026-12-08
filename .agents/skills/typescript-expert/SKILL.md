---
name: typescript-expert
description: "TypeScript strict types, generics/mapped/conditional, tsconfig & perf. T: lỗi type TS, generics, tsconfig."
---

# /typescript-expert — Strict TypeScript, Advanced Types & Build Perf

## 1. Strict Defaults & Module Hygiene
- `tsconfig.json`: enable `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` (when compatible), `verbatimModuleSyntax`, `isolatedModules`, `skipLibCheck`.
- Prefer **ESM** (`"type": "module"`, `moduleResolution: "bundler"` or `"nodenext"`); match repo path aliases & import style; use `import type` for type-only imports.
- Ban `any` (use `unknown` + narrowing/type guards); ban unsafe `as T` casts when type predicates or `satisfies` apply.

## 2. Advanced Type-Level Patterns
- **Discriminated Unions**: model state/results with literal `kind`/`status` + exhaustive `never` check (`assertNever`).
- **`satisfies`**: validate config/map literal shapes while preserving narrow literal inference.
- **Branded Types**: prevent primitive mix-ups (`type UserId = string & { readonly __brand: 'UserId' }`).
- **Generics & Inference**: use `infer`, distributive conditional types (`[T] extends [U]` to disable distribution), mapped key remapping (`as`), template literal types, `NoInfer<T>`, and `const` type parameters.
- See [references/utility-types.ts](./references/utility-types.ts) for reusable utility patterns.

## 3. Compiler & Monorepo Performance
- Prefer `interface extends` over `&` intersections on large object hierarchies (faster type-checking & caching).
- Always annotate explicit return types on exported functions/hooks to stop deep inference cascades.
- Avoid deeply recursive conditional types or combinatorial template-literal unions (`> 1000` members).
- Monorepos: use `composite: true` + Project References (`tsc -b`), avoid barrel-file circular deps.

## 4. Verification
- Read `package.json` & `tsconfig.json` via `read_file` first. Run `npx tsc --noEmit` ONLY when no live dev watcher is running (Windows-safe single shot, never watch mode).
