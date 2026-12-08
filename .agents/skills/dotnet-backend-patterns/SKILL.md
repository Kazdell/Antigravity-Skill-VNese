---
name: dotnet-backend-patterns
description: "C#/.NET backend (ASP.NET, EF Core, Dapper, DI, IOptions, xUnit). T: code C#, .NET, ASP.NET."
---

# /dotnet-backend-patterns — Production C# / .NET Backend

## 1. Architecture, DI & Config
- Clean layering: `Endpoints/Controllers -> Application Services -> Repositories/DbContext`. Use Minimal APIs or thin Controllers with `ProblemDetails` (RFC 7807) via `IExceptionHandler`.
- DI lifetimes: NEVER inject `Scoped` (e.g. `DbContext`) into `Singleton` (captive dependency); use `IServiceScopeFactory` in `BackgroundService`.
- Config: Strongly typed `IOptions<T>` / `IOptionsMonitor<T>` with `.ValidateDataAnnotations().ValidateOnStart()`.
- HTTP: Use `IHttpClientFactory` + `Microsoft.Extensions.Http.Resilience` (Polly retries/circuit-breaker/timeouts) — NEVER `new HttpClient()` in loops.

## 2. Data Access (EF Core & Dapper)
- **EF Core**: `.AsNoTracking()` on reads; project directly to DTOs (`.Select(...)`) — never return raw Entities; avoid N+1 (`.Include()` / `.AsSplitQuery()`); pass `CancellationToken` on every async call.
- **Dapper**: Parameterized SQL only (`new { Id = id }`); use for hot read paths/complex reporting; wrap multi-statement writes in explicit transactions.
- Deep refs (on-demand): [ef-core-best-practices.md](./references/ef-core-best-practices.md) | [dapper-patterns.md](./references/dapper-patterns.md).

## 3. Async, Precision & Verification
- Always `async`/`await` end-to-end (ban `.Result`/`.Wait()` deadlocks); use `decimal` for money; `TimeProvider` over `DateTime.UtcNow`.
- Verify 1x at service root: `dotnet build --no-restore` (`dotnet test --filter <Name>` only on request).
