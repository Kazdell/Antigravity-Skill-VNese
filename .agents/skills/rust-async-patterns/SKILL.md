---
version: 4.1.0-fractal
name: rust-async-patterns
description: Master Rust async programming with Tokio, async traits, error handling, and concurrent patterns. Use when building async Rust applications, implementing concurrent systems, or debugging async code.
---

# Rust Async Patterns

Production patterns for async Rust programming with Tokio runtime, including tasks, channels, streams, and error handling.

## Use this skill when

- Building async Rust applications
- Implementing concurrent network services
- Using Tokio for async I/O
- Handling async errors properly
- Debugging async code issues
- Optimizing async performance

## Do not use this skill when

- The task is unrelated to rust async patterns
- You need a different domain or tool outside this scope

## Instructions

- Clarify goals, constraints, and required inputs (Tokio runtime, concurrency, channels, cancellation).
- For HTTP/REST/Web Backend tasks (Axum, Actix-web, Tower, SQLx, JS/TS bridge), load [`rust-backend-patterns`](../rust-backend-patterns/SKILL.md).
- Avoid `.unwrap()` / `.expect()` in business logic, never block Tokio worker threads (use `spawn_blocking`), and never hold locks across `.await`.
- Open `sub-skills/implementation-playbook.md` for detailed production patterns and examples.

## Resources

- [`sub-skills/implementation-playbook.md`](./sub-skills/implementation-playbook.md) for detailed Tokio, cancellation, and concurrency patterns.


## 🧠 Knowledge Modules (Fractal Skills)

### 1. [implementation-playbook](./sub-skills/implementation-playbook.md)
