# Frontend API Client

Small typed client utilities for calling the backend context APIs.

Current scope:

- backend health check
- current user context
- current workspace context
- safe typed API results

Rules:

- Use `NEXT_PUBLIC_API_BASE_URL` for the backend base URL.
- Do not hardcode local URLs in source code.
- Do not store or expose service-role keys.
- Do not call Supabase directly from the frontend in this phase.
- Frontend workspace IDs are requested context only; backend verifies access.
