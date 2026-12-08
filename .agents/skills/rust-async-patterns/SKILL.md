---
name: rust-async-patterns
description: "Rust async Tokio (cancellation safety, spawn_blocking, channels). T: code Tokio, async Rust."
---

# /rust-async-patterns — Production Tokio & Async Rust

*(For HTTP/Axum/Actix/SQLx web backends, load [rust-backend-patterns](../rust-backend-patterns/SKILL.md).)*

## 1. Runtime & Blocking Safety
- **NEVER block Tokio workers**: offload CPU-heavy work or sync I/O (`std::fs`, blocking DB/FFI) to `tokio::task::spawn_blocking`.
- **NEVER hold `std::sync::Mutex` across `.await`**: shorten critical section before `.await`, or use `tokio::sync::Mutex` ONLY when lock must span `.await`.
- Ban `.unwrap()` / `.expect()` in production paths -> propagate typed errors (`thiserror` for libs, `anyhow` at binary boundary).

## 2. Concurrency, Backpressure & Cancellation Safety
- **Bounded Channels**: prefer `tokio::sync::mpsc::channel(cap)` over `unbounded_channel` to enforce backpressure; use `oneshot` for request-reply, `watch` for latest config/state, `broadcast` for fan-out.
- **Structured Shutdown**: track tasks with `tokio_util::task::TaskTracker` + `CancellationToken` (pass token down, cancel -> close -> `tracker.wait().await`).
- **`tokio::select!` Cancellation Safety**: ONLY poll cancel-safe futures directly in `select!` (`mpsc::recv`, `TcpListener::accept`, `CancellationToken::cancelled`); pin stateful futures outside the loop (`tokio::pin!`) so partial state isn't dropped.
- Set `tokio::time::timeout(...)` on all external I/O; bound fan-out with `Semaphore` or `buffer_unordered(n)`.
- Verify 1x at crate root: `cargo check` / `cargo clippy -- -D warnings`.
