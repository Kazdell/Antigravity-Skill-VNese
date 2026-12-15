---
name: design-patterns
description: "Pragmatic GoF/SOLID/DDD patterns, anti-patternitis. T: refactor mẫu, design pattern."
---

# /design-patterns — Pragmatic GoF & DDD Guardrails

1. **Pattern Table** *(apply ONLY when `>= 2` concrete variants or cross-module reuse; 1 branch -> flat function)*:
   - Multi-arg/config init -> **Builder / Options**
   - Standard error/response -> **Factory / Static Constructor** (reuse project core helpers)
   - Fixed skeleton + custom hook -> **Template Method / Default Trait**
   - Runtime algorithm swap -> **Strategy** (`supports(type)`)
   - Cross-cutting (log/lock/authz) -> **Middleware / Tower Layer / Decorator / AOP**
2. **DDD & Anti-Patternitis Rules**:
   - `ubiquitous-language`: domain terms, never `data`/`item`/`manager`.
   - `bounded-context`: communicate via Public API/Port/Event + ACL (never touch foreign internals).
   - `aggregate-integrity`: mutate through Aggregate Root invariants (no open setters).
   - `value-object`: immutable, compare by value.
   - `domain-logic-in-adapters`: keep calculation out of HTTP handlers/repositories.
   - `patternitis-guard`: ban Strategy+Factory+Registry for 1 `if` or 1-impl interfaces.
