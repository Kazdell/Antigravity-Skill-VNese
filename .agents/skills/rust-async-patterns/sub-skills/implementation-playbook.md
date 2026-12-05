# Rust Async Patterns Implementation Playbook

This file contains detailed patterns, checklists, and code samples referenced by the skill.

# Rust Async Patterns

Production patterns for async Rust programming with Tokio runtime, including tasks, channels, streams, and error handling.

## When to Use This Skill

- Building async Rust applications
- Implementing concurrent network services
- Using Tokio for async I/O
- Handling async errors properly
- Debugging async code issues
- Optimizing async performance

## Core Concepts

### 1. Async Execution Model

```
Future (lazy) → poll() → Ready(value) | Pending
                ↑           ↓
              Waker ← Runtime schedules
```

### 2. Key Abstractions

| Concept | Purpose |
|---------|---------|
| `Future` | Lazy computation that may complete later |
| `async fn` | Function returning impl Future |
| `await` | Suspend until future completes |
| `Task` | Spawned future running concurrently |
| `Runtime` | Executor that polls futures |

## Quick Start

```toml
# Cargo.toml
[dependencies]
tokio = { version = "1", features = ["full"] }
futures = "0.3"
async-trait = "0.1"
anyhow = "1.0"
tracing = "0.1"
tracing-subscriber = "0.3"
```

```rust
use tokio::time::{sleep, Duration};
use anyhow::Result;

#[tokio::main]
async fn main() -> Result<()> {
    // Initialize tracing
    tracing_subscriber::fmt::init();

    // Async operations
    let result = fetch_data("https://api.example.com").await?;
    println!("Got: {}", result);

    Ok(())
}

async fn fetch_data(url: &str) -> Result<String> {
    // Simulated async operation
    sleep(Duration::from_millis(100)).await;
    Ok(format!("Data from {}", url))
}
```

## Patterns

### Pattern 1: Concurrent Task Execution

```rust
use tokio::task::JoinSet;
use anyhow::Result;

// Spawn multiple concurrent tasks
async fn fetch_all_concurrent(urls: Vec<String>) -> Result<Vec<String>> {
    let mut set = JoinSet::new();

    for url in urls {
        set.spawn(async move {
            fetch_data(&url).await
        });
    }

    let mut results = Vec::new();
    while let Some(res) = set.join_next().await {
        match res {
            Ok(Ok(data)) => results.push(data),
            Ok(Err(e)) => tracing::error!("Task failed: {}", e),
            Err(e) => tracing::error!("Join error: {}", e),
        }
    }

    Ok(results)
}

// With concurrency limit
use futures::stream::{self, StreamExt};

async fn fetch_with_limit(urls: Vec<String>, limit: usize) -> Vec<Result<String>> {
    stream::iter(urls)
        .map(|url| async move { fetch_data(&url).await })
        .buffer_unordered(limit) // Max concurrent tasks
        .collect()
        .await
}

// Select first to complete
use tokio::select;

async fn race_requests(url1: &str, url2: &str) -> Result<String> {
    select! {
        result = fetch_data(url1) => result,
        result = fetch_data(url2) => result,
    }
}
```

### Pattern 2: Channels for Communication

```rust
use tokio::sync::{mpsc, broadcast, oneshot, watch};

// Multi-producer, single-consumer (bounded capacity for backpressure)
async fn mpsc_example() -> anyhow::Result<()> {
    let (tx, mut rx) = mpsc::channel::<String>(100);

    // Spawn producer
    let tx2 = tx.clone();
    tokio::spawn(async move {
        if let Err(err) = tx2.send("Hello".to_string()).await {
            tracing::warn!(%err, "Receiver dropped before send");
        }
    });
    drop(tx); // Drop original sender so rx.recv() terminates cleanly

    // Consume
    while let Some(msg) = rx.recv().await {
        tracing::info!(%msg, "Received message");
    }
    Ok(())
}

// Broadcast: multi-producer, multi-consumer
async fn broadcast_example() {
    let (tx, _) = broadcast::channel::<String>(100);

    let mut rx1 = tx.subscribe();
    let mut rx2 = tx.subscribe();

    if let Err(err) = tx.send("Event".to_string()) {
        tracing::warn!(%err, "No active broadcast subscribers");
    }

    // Both receivers get the message (handle RecvError::Lagged in production)
    let _ = rx1.recv().await;
    let _ = rx2.recv().await;
}

// Oneshot: single value, single use
async fn oneshot_example() -> anyhow::Result<String> {
    let (tx, rx) = oneshot::channel::<String>();

    tokio::spawn(async move {
        if tx.send("Result".to_string()).is_err() {
            tracing::debug!("Oneshot receiver dropped");
        }
    });

    Ok(rx.await?)
}

// Watch: single producer, multi-consumer, latest value (ideal for hot-reload config)
async fn watch_example() {
    let (tx, mut rx) = watch::channel("initial".to_string());

    tokio::spawn(async move {
        while rx.changed().await.is_ok() {
            tracing::info!(value = %*rx.borrow_and_update(), "Config updated");
        }
    });

    let _ = tx.send("updated".to_string());
}
```

### Pattern 3: Async Error Handling

```rust
use anyhow::{Context, Result, bail};
use thiserror::Error;

#[derive(Error, Debug)]
pub enum ServiceError {
    #[error("Network error: {0}")]
    Network(#[from] reqwest::Error),

    #[error("Database error: {0}")]
    Database(#[from] sqlx::Error),

    #[error("Not found: {0}")]
    NotFound(String),

    #[error("Timeout after {0:?}")]
    Timeout(std::time::Duration),
}

// Using anyhow for application errors
async fn process_request(id: &str) -> Result<Response> {
    let data = fetch_data(id)
        .await
        .context("Failed to fetch data")?;

    let parsed = parse_response(&data)
        .context("Failed to parse response")?;

    Ok(parsed)
}

// Using custom errors for library code
async fn get_user(id: &str) -> Result<User, ServiceError> {
    let result = db.query(id).await?;

    match result {
        Some(user) => Ok(user),
        None => Err(ServiceError::NotFound(id.to_string())),
    }
}

// Timeout wrapper
use tokio::time::timeout;

async fn with_timeout<T, F>(duration: Duration, future: F) -> Result<T, ServiceError>
where
    F: std::future::Future<Output = Result<T, ServiceError>>,
{
    timeout(duration, future)
        .await
        .map_err(|_| ServiceError::Timeout(duration))?
}
```

### Pattern 4: Graceful Shutdown (`CancellationToken` + `TaskTracker`)

```rust
use tokio::signal;
use tokio_util::sync::CancellationToken;
use tokio_util::task::TaskTracker;

async fn run_workers() -> Result<()> {
    let token = CancellationToken::new();
    let tracker = TaskTracker::new();

    for worker_id in 0..4 {
        let child_token = token.child_token();
        tracker.spawn(async move {
            loop {
                tokio::select! {
                    _ = child_token.cancelled() => {
                        tracing::info!(worker_id, "Worker draining and shutting down");
                        break;
                    }
                    _ = do_work() => {}
                }
            }
        });
    }

    // Close tracker so wait() completes once all spawned tasks exit
    tracker.close();

    // Wait for Ctrl+C / SIGTERM
    signal::ctrl_c().await?;
    tracing::info!("Shutdown signal received, cancelling tasks");

    token.cancel();
    // Wait deterministically with an upper-bound timeout instead of blind sleep
    if tokio::time::timeout(Duration::from_secs(10), tracker.wait()).await.is_err() {
        tracing::warn!("Shutdown timed out waiting for background tasks");
    }

    Ok(())
}
```

### Pattern 5: Async Traits (Native RPITIT vs `#[async_trait]`)

- **Rust 1.75+ (Static dispatch — ưu tiên)**: Dùng `async fn` trực tiếp trong `trait` (hoặc `trait_variant::make(Send)` nếu cần `+ Send` cho Tokio multi-thread). Không tốn heap allocation (`Box<dyn Future>`).
- **`#[async_trait]` (Dynamic dispatch)**: Chỉ dùng khi cần `Arc<dyn Repository>` / `&dyn Repository`.

```rust
// Modern Rust 1.75+ static dispatch (zero Box allocation)
#[trait_variant::make(Send)]
pub trait UserRepository {
    async fn find_by_id(&self, id: &str) -> Result<Option<User>, ServiceError>;
}

// Use #[async_trait] only when trait objects (&dyn Repository / Arc<dyn Repository>) are required
use async_trait::async_trait;

#[async_trait]
pub trait Repository: Send + Sync {
    async fn get(&self, id: &str) -> Result<Entity>;
    async fn save(&self, entity: &Entity) -> Result<()>;
    async fn delete(&self, id: &str) -> Result<()>;
}

pub struct PostgresRepository {
    pool: sqlx::PgPool,
}

#[async_trait]
impl Repository for PostgresRepository {
    async fn get(&self, id: &str) -> Result<Entity> {
        sqlx::query_as!(Entity, "SELECT * FROM entities WHERE id = $1", id)
            .fetch_one(&self.pool)
            .await
            .map_err(Into::into)
    }

    async fn save(&self, entity: &Entity) -> Result<()> {
        sqlx::query!(
            "INSERT INTO entities (id, data) VALUES ($1, $2)
             ON CONFLICT (id) DO UPDATE SET data = $2",
            entity.id,
            entity.data
        )
        .execute(&self.pool)
        .await?;
        Ok(())
    }

    async fn delete(&self, id: &str) -> Result<()> {
        sqlx::query!("DELETE FROM entities WHERE id = $1", id)
            .execute(&self.pool)
            .await?;
        Ok(())
    }
}

// Trait object usage
async fn process(repo: &dyn Repository, id: &str) -> Result<()> {
    let entity = repo.get(id).await?;
    repo.save(&entity).await
}
```

### Pattern 6: Streams and Async Iteration

```rust
use futures::stream::{self, Stream, StreamExt};
use async_stream::stream;

// Create stream from async iterator
fn numbers_stream() -> impl Stream<Item = i32> {
    stream! {
        for i in 0..10 {
            tokio::time::sleep(Duration::from_millis(100)).await;
            yield i;
        }
    }
}

// Process stream
async fn process_stream() {
    let stream = numbers_stream();

    // Map and filter
    let processed: Vec<_> = stream
        .filter(|n| futures::future::ready(*n % 2 == 0))
        .map(|n| n * 2)
        .collect()
        .await;

    println!("{:?}", processed);
}

// Chunked processing
async fn process_in_chunks() {
    let stream = numbers_stream();

    let mut chunks = stream.chunks(3);

    while let Some(chunk) = chunks.next().await {
        println!("Processing chunk: {:?}", chunk);
    }
}

// Merge multiple streams
async fn merge_streams() {
    let stream1 = numbers_stream();
    let stream2 = numbers_stream();

    let merged = stream::select(stream1, stream2);

    merged
        .for_each(|n| async move {
            println!("Got: {}", n);
        })
        .await;
}
```

### Pattern 7: Resource Management & Concurrency Limits

- **Prefer `std::sync::Mutex` / `parking_lot::Mutex` for short in-memory critical sections** (never hold the guard across `.await`).
- **Use `tokio::sync::RwLock` / `Mutex` only when a guard must cross `.await`**.
- **Do NOT call `tokio::spawn` inside `impl Drop`** (panics if dropped during runtime shutdown). Return pooled resources via a synchronous channel (`std::sync::mpsc` / `tokio::sync::mpsc::try_send`) or use `sqlx::Pool` / `deadpool`.

```rust
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use tokio::sync::{mpsc, Semaphore};

// In-memory cache without holding lock across await
struct InMemoryCache {
    data: Mutex<HashMap<String, String>>,
}

impl InMemoryCache {
    fn get(&self, key: &str) -> Option<String> {
        self.data.lock().ok()?.get(key).cloned()
    }

    fn set(&self, key: String, value: String) {
        if let Ok(mut guard) = self.data.lock() {
            guard.insert(key, value);
        }
    }
}

// Safe bounded pool using Semaphore + synchronous try_send on Drop
struct SafePool {
    semaphore: Arc<Semaphore>,
    return_tx: mpsc::Sender<Connection>,
    idle_rx: tokio::sync::Mutex<mpsc::Receiver<Connection>>,
}

impl SafePool {
    fn new(size: usize) -> Self {
        let (tx, rx) = mpsc::channel(size);
        for _ in 0..size {
            let _ = tx.try_send(Connection::new());
        }
        Self {
            semaphore: Arc::new(Semaphore::new(size)),
            return_tx: tx,
            idle_rx: tokio::sync::Mutex::new(rx),
        }
    }

    async fn acquire(&self) -> anyhow::Result<PooledConnection> {
        let permit = Arc::clone(&self.semaphore).acquire_owned().await?;
        let conn = self
            .idle_rx
            .lock()
            .await
            .recv()
            .await
            .ok_or_else(|| anyhow::anyhow!("Pool closed"))?;
        Ok(PooledConnection {
            conn: Some(conn),
            return_tx: self.return_tx.clone(),
            _permit: permit,
        })
    }
}

struct PooledConnection {
    conn: Option<Connection>,
    return_tx: mpsc::Sender<Connection>,
    _permit: tokio::sync::OwnedSemaphorePermit,
}

impl Drop for PooledConnection {
    fn drop(&mut self) {
        if let Some(conn) = self.conn.take() {
            // Synchronous non-blocking return; safe even outside runtime
            let _ = self.return_tx.try_send(conn);
        }
    }
}
```

### Pattern 8: Offloading CPU-Bound & Blocking Work (`spawn_blocking`)

Never run password hashing (`argon2`), compression, large JSON parsing, or `std::fs` synchronously inside a Tokio task:

```rust
pub async fn hash_secret(input: String) -> anyhow::Result<String> {
    tokio::task::spawn_blocking(move || expensive_cpu_hash(&input))
        .await
        .map_err(|e| anyhow::anyhow!("Blocking task panicked or cancelled: {e}"))?
}
```

### Pattern 9: `tokio::select!` & Cancellation Safety

When a branch in `tokio::select!` wins, **all other branches are dropped immediately**.
- **Cancellation-safe**: `mpsc::Receiver::recv`, `broadcast::Receiver::recv`, `watch::Receiver::changed`, `CancellationToken::cancelled`, `TcpListener::accept`.
- **NOT cancellation-safe**: `AsyncReadExt::read_buf` / multi-step async functions holding partial state — use `tokio::pin!(fut)` outside a loop if you must resume an in-flight future across `select!` iterations!

## Debugging Tips

```rust
// Enable tokio-console for runtime debugging
// Cargo.toml: tokio = { features = ["tracing"] }
// Run: RUSTFLAGS="--cfg tokio_unstable" cargo run
// Then: tokio-console

// Instrument async functions
use tracing::instrument;

#[instrument(skip(pool))]
async fn fetch_user(pool: &PgPool, id: &str) -> Result<User> {
    tracing::debug!("Fetching user");
    // ...
}

// Track task spawning
let span = tracing::info_span!("worker", id = %worker_id);
tokio::spawn(async move {
    // Enters span when polled
}.instrument(span));
```

## Best Practices

### Do's
- **Use `tokio::select!`** - For racing futures
- **Prefer channels** - Over shared state when possible
- **Use `JoinSet`** - For managing multiple tasks
- **Instrument with tracing** - For debugging async code
- **Handle cancellation** - Check `CancellationToken`

### Don'ts
- **Don't block** - Never use `std::thread::sleep` in async
- **Don't hold locks across awaits** - Causes deadlocks
- **Don't spawn unboundedly** - Use semaphores for limits
- **Don't ignore errors** - Propagate with `?` or log
- **Don't forget Send bounds** - For spawned futures

## Resources

- [Tokio Tutorial](https://tokio.rs/tokio/tutorial)
- [Async Book](https://rust-lang.github.io/async-book/)
- [Tokio Console](https://github.com/tokio-rs/console)
