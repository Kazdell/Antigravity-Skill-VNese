---
name: full-stack-scaffold
description: "Multi-stack project scaffold (Node/Py/Rust/Mobile + CI). T: khởi tạo dự án, scaffold."
---

# /full-stack-scaffold — Production Multi-Stack Project Scaffold

> **Scope**: Bootstrap greenfield repositories with production structure, strict linting/typing, CI, and a verified runnable smoke test. Pair with `/customize-stack` to specialize `.agents/` rules afterward.

## 1. Stack Blueprints
| Stack | Layout | Mandatory Tooling & Config |
| --- | --- | --- |
| **Node.js / TS** *(Next.js, Vite, Express/Fastify)* | `src/{api,components,services,types}`, `tests/` | `pnpm`, strict `tsconfig.json`, ESLint/Biome, Vitest, multi-stage `Dockerfile` |
| **Python** *(FastAPI / Django)* | `src/<pkg>/`, `tests/`, `migrations/` | `uv` (`uv.lock`), `ruff`, `mypy --strict`/`ty`, `pytest`, `pyproject.toml`, `.env.example` |
| **Systems** *(Rust / C++)* | Cargo workspace (`crates/`, `src/bin/`, `src/lib.rs`) | `cargo clippy -D warnings`, `rustfmt`, `cargo-audit`, release `lto`/strip profile |
| **Mobile** *(React Native)* | Expo Router file-based routes, `src/{components,features,lib}` | Expo + TypeScript strict, NativeWind/Tailwind, Jest/RNTL |

## 2. Execution Protocol (5 Steps)
1. **Confirm Stack & Constraints**: Lock language/runtime, package manager, DB/auth needs, and target directory before writing files.
2. **Generate Minimal Production Tree**: Create directory layout, config files (`tsconfig`/`pyproject`/`Cargo.toml`), `.gitignore`, `.env.example` (zero hardcoded secrets), and CI workflow (`.github/workflows/ci.yml`).
3. **Wire Health & Entrypoint**: Add 1 runnable entrypoint (`/health` or minimal CLI/UI) + 1 real smoke test.
4. **Harden DX & Rules**: Add concise `README.md` (setup/run/test commands); invoke `/customize-stack` if the repo needs stack-specific `.agents/rules/`.
5. **Verify 1x (Mandatory)**: Run the stack's real install + lint/typecheck + smoke test (`exit 0`) before reporting done.
