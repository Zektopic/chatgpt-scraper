## 2024-03-15 - FastAPI Synchronous I/O Blocking
**Learning:** Found that `os.makedirs` and `json.dump` within a synchronous FastAPI endpoint block the entire application's event loop significantly. Running requests to the `/signin` endpoint synchronously caused the application to handle <5 requests per second under load.
**Action:** When doing synchronous file I/O in FastAPI, move one-time operations (like directory creation) to startup and use FastAPI's `BackgroundTasks` to offload the disk write so the HTTP response can return immediately.
