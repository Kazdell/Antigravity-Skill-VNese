---
name: memory-safety-patterns
description: "Memory safety (RAII, ownership, smart pointers) Rust/C++/C. T: memory safety, ownership, RAII."
---

# /memory-safety-patterns — RAII, Ownership & Resource Safety

## 1. Core Principles (Rust / C++ / C)
- **RAII Everywhere**: bind every resource (memory, FD, socket, lock, transaction) to an owning object whose destructor (`Drop` / `~T()`) deterministically releases it; never rely on manual paired `alloc`/`free`.
- **Single Ownership Default**: Rust moves + borrows (`&T`/`&mut T`); C++ `std::unique_ptr` / value semantics; reach for shared ownership (`Arc`/`Rc`/`std::shared_ptr`) only when graph/multi-thread lifetimes require it, and break cycles with `Weak` / `std::weak_ptr`.
- **Bounds & Lifetimes**: use slices/spans (`&[T]`, `std::span<T>`) instead of raw pointer+length pairs; check integer overflow on allocation sizes (`checked_mul`/`checked_add`).

## 2. Language Traps & Unsafe Containment
- **Rust**: isolate `unsafe` in minimal audited modules with `// SAFETY:` invariant comments; avoid `Arc<Mutex<...>>` cycles and self-referential structs; never `mem::forget` owned handles leaking OS resources; for Win32 integer `MAKEINTRESOURCEW(id)` pointers use `std::ptr::without_provenance::<u16>(id)` (NEVER `std::ptr::dangling::<u16>()`).
- **C++**: Rule of Zero (prefer RAII members) or Rule of Five; use `std::make_unique`/`std::make_shared`; NEVER return references/pointers to local stack vars or invalidated vector iterators; compile with `-Wall -Wextra -Werror` and test under ASan/UBSan (`-fsanitize=address,undefined`).
- **C**: single `goto cleanup;` exit path for multi-resource acquisition; zero pointers after `free`; use `snprintf`/`memcpy` with explicit bounds (`strnlen`), never `strcpy`/`gets`/`sprintf`.
