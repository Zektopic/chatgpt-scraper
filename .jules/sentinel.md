## 2024-05-24 - Missing Input Validation
**Vulnerability:** The `/chat` endpoint lacks length limits for the `query` parameter. This can lead to denial-of-service (DoS) or unexpected backend behavior if an extremely large payload is sent.
**Learning:** FastAPI uses Pydantic for validation, but string parameters in the route function directly only have default bounds. Explicit limits using `Query` or Pydantic models must be added.
**Prevention:** Always use `Query(max_length=...)` for string query parameters in FastAPI to enforce sensible input size limits.
