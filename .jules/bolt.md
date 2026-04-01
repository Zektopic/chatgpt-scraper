## 2024-03-22 - FastAPI Async I/O Blockers
**Learning:** Changing a FastApi endpoint from `def` to `async def` does NOT automatically make it non-blocking if the function contains synchronous blocking I/O (like reading/writing files). It actually causes the event loop to block, creating a massive performance regression.
**Action:** Do not blindly convert FastAPI endpoints to `async def` unless all internal I/O operations are genuinely asynchronous (e.g., using `aiofiles` or async database drivers). Leave blocking I/O endpoints as `def` so FastAPI correctly offloads them to a threadpool.

## 2024-03-22 - Global Scope os.makedirs() Crash Risk
**Learning:** Moving `os.makedirs(os.path.dirname(filepath), exist_ok=True)` to the global scope to avoid redundant filesystem checks can crash the app on startup if the path does not have a directory component (i.e., `os.path.dirname()` returns an empty string `""`).
**Action:** Instead of putting `os.makedirs` in the global scope, use a global boolean flag inside the function to track if the directory has been created, and safely check `if dirname:` before attempting to create it.
