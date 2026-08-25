# API Service

Minimal FastAPI backend foundation for Black Wings.

Phase 5C status: backend auth/database foundation modules only.

Allowed in this phase:

- Base Python project metadata.
- Minimal FastAPI app entry point.
- Minimal non-business health endpoint.
- Placeholder folders for future core and router boundaries.
- Auth context, request context, and authorization foundation modules.
- Configuration loading with placeholder-only environment variables.
- Async PostgreSQL database pool foundation.
- JWT validation structure for Supabase Auth identity.
- FastAPI dependencies for auth and request-context resolution.

Not allowed in this phase:

- Business APIs.
- Frontend auth integration.
- Remote Supabase database access.
- Supabase login/link/db push.
- SQL or migrations.
- Seed data.
- Full role/permission engine.
- AI, RAG, memory, workflow, integration, or billing routes.

Security rules:

- Backend authorization remains the business authority.
- Frontend state is not authority.
- Workspace IDs from clients must be verified server-side.
- Service-role secrets must never be exposed to frontend code, logs, docs with real values, RAG, memory, workflows, or audit.
