# Phase 2 Auth, Tenant, Role And Permission Foundation

Project: AI Business Operating System / Black Wings

Status: Phase 2 structural foundation only.

## Scope

Phase 2 establishes codebase boundaries for authentication context, request context, tenant context, membership direction, role direction, permission direction, and frontend auth-state planning.

## Architecture Rules

- Supabase Auth identifies the user.
- Backend authorization decides business access.
- Business workspace is the tenant boundary.
- Frontend auth state is not business authority.
- Permission-aware UI is guidance only.
- Request context must fail safely when identity, workspace, or membership context is missing or ambiguous.

## Explicit Non-Scope

- Real JWT validation.
- Login/signup UI.
- Protected pages.
- Database schema.
- SQL.
- Migrations.
- Supabase folders.
- Tenant database lookup.
- Roles or permissions persistence.
- Production business APIs.
- AI, RAG, memory, workflow, integration, billing, Docker, GitHub Actions, or deployment files.
- Real secrets.

## Dependency Decision

`@supabase/supabase-js` is deferred. Backend JWT/JWKS dependencies are also deferred until real auth/session implementation is explicitly approved.

