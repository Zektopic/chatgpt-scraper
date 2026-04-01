## 2024-05-24 - FastAPI Threadpool Overhead
**Learning:** FastAPI handles synchronous path operations (like `def chat()`) by running them in an external threadpool. For endpoints that perform no blocking I/O (e.g., merely returning a formatted string after dictionary lookup), the context-switching overhead of the threadpool dominates the execution time.
**Action:** Always use `async def` for FastAPI endpoints unless they perform heavy CPU-bound work or blocking I/O (like synchronous database calls).
