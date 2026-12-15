---
name: create
description: "Implement layered feature/module + build verify. T: tạo feature, thêm module, code mới."
---

# /create — Clean-Room Implementation (Karpathy / YAGNI)

1. **Data / Schema / Protocol**: Declare typed models, approved migrations, or wire structs cleanly.
2. **Data Access / Parser**: Write lean queries (avoid N+1) or bounds-safe decoders.
3. **Boundary Validation (Once)**: Separate external DTOs from internal state; validate ONCE at API/IPC/FFI/input edge.
4. **Core Logic & Pure Split**: Write idiomatic code reusing existing helpers. Do NOT prematurely optimize/port `< 2%` hotspots without real workload profiling; keep pure calculation logic isolated from I/O for Golden I/O testing.
5. **Integrate, Swarm & Verify**: Wire routes/UI. If editing `> 5` files across layers/domains, dispatch via `/orchestrate` (`swarm`, `workspace:"share"`, `Gemini 4 Hydrogen (Medium)`). Finish with **1 compile/lint check** in the modified module (`0` errors).
