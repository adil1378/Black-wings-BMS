# Web App

Minimal Next.js/TypeScript frontend foundation for Black Wings.

Phase 7E status: minimal dashboard/status UI connected to typed backend context
API client utilities.

Allowed in this phase:

- Base Next.js configuration.
- Base TypeScript configuration.
- Base Tailwind/PostCSS configuration.
- Minimal root layout.
- Minimal non-business foundation screen.
- Auth and permission boundary placeholders.
- Typed API client utilities for backend health and context endpoints.
- Dashboard context state mapping helper.
- Minimal dashboard/status UI for backend health, current user state, and
  current workspace state.

Not allowed in this phase:

- Authentication UI.
- Tenant or workspace UI.
- Roles or permissions UI.
- Supabase client wiring.
- Real session handling.
- Business dashboard modules.
- AI, RAG, memory, workflow, integration, or billing UI.

## Local Backend Connection

Use this placeholder in local environment files:

```text
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

Frontend API utilities use this public URL to call the backend. Do not put
service-role keys, database URLs, provider secrets, or production tokens in
frontend environment variables.

For local UI verification, start the backend separately on `127.0.0.1:8001`,
then run the frontend dev server only when that phase is explicitly approved.
Without a frontend auth session, the dashboard should safely show
unauthenticated and workspace-missing states.

## Auth UI Foundation

Phase 9C adds minimal local auth UI foundation routes:

- `/login`
- `/forgot-password`

These routes use placeholder-safe Supabase auth helpers. If `NEXT_PUBLIC_SUPABASE_URL`
and `NEXT_PUBLIC_SUPABASE_ANON_KEY` are not configured with real approved local
values, the UI shows `Auth is not configured yet.` No service-role key or backend
secret belongs in frontend environment variables.

Phase 9C auth UI foundation routes:

- `/login`
- `/signup`
- `/forgot-password`

These routes require approved public Supabase values before real auth can run:

```text
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
```

Leave those values blank until local Supabase auth configuration is explicitly approved.
