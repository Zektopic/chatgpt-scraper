## 2024-05-24 - [Add Input Validation and Length Limits]
**Vulnerability:** The `/chat` endpoint lacked input validation and length limits on the `query` parameter.
**Learning:** This exposes the application to potential Denial of Service (DoS) attacks by allowing users to send extremely large payloads, consuming server resources unnecessarily.
**Prevention:** Implement input validation and length constraints using FastAPI's `Query` parameter to enforce reasonable limits (e.g., `min_length=1`, `max_length=2000`). This ensures that only well-formed, appropriately-sized data is processed by the application.
