# Phase 10B Supabase Local Auth Environment Implementation Plan

## 1. Phase 10B purpose

Phase 10B converts the Phase 10A Supabase local auth environment plan into an exact future implementation plan.

This is planning only. No env files, real keys, Supabase commands, database connections, code changes, or login tests are performed in this phase.

## 2. Current project/auth status

Current stable project folder:

`C:\Users\Adil\projects\black-wings`

Completed status:

- Phase 7/8 frontend-backend local connection complete.
- Phase 9C Auth/Login UI foundation implemented.
- Phase 9D warm-up verification passed.
- Phase 9E manual browser visual confirmation passed.
- Auth pages safely show `Auth is not configured yet` when Supabase env values are missing.
- Backend tests previously passed: `33 passed`.

## 3. Current environment status

Current environment status:

- No real frontend `.env.local` exists yet.
- No real backend `.env` exists yet.
- No real Supabase values have been used.
- No remote database action has been taken.
- No Supabase commands have been run for this phase.

## 4. Approved future implementation scope

Future Phase 10C may create local env files only if explicitly approved:

- `apps/web/.env.local`
- `services/api/.env`

Future Phase 10C may add user-provided local values into those local-only files.

Future scope should remain limited to local auth environment setup and verification that config is loaded safely.

## 5. Deferred scope

Deferred:

- Real login functional test
- Real signup functional test
- Real password reset functional test
- Backend JWT validation implementation changes
- Workspace selector/list
- Business modules
- AI/RAG/memory/workflows/integrations/billing/deployment UI
- Seed data
- Remote database action
- Supabase CLI commands
- Production deployment configuration

## 6. Frontend local env file plan

Future frontend env file:

`apps/web/.env.local`

Planned values:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
NEXT_PUBLIC_SUPABASE_URL=<user-provided-public-supabase-url>
NEXT_PUBLIC_SUPABASE_ANON_KEY=<user-provided-public-supabase-anon-key>
```

Rules:

- File must remain local-only.
- File must not be committed.
- Values must not be pasted into docs or reports.
- Only public-safe frontend values belong in this file.

## 7. Backend local env file plan

Future backend env file:

`services/api/.env`

Planned values:

```env
SUPABASE_URL=<user-provided-supabase-url>
SUPABASE_SERVICE_ROLE_KEY=<backend-only-service-role-key>
SUPABASE_JWT_SECRET=<backend-only-jwt-secret-if-used>
SUPABASE_JWKS_URL=<jwks-url-if-used-instead-of-local-secret>
SUPABASE_DB_URL=<backend-only-local-or-approved-db-url>
```

Rules:

- File must remain local-only.
- File must not be committed.
- Backend-only values must never be copied into frontend files.
- Backend-only values must never be printed in logs, docs, reports, memory, RAG, workflows, or audit artifacts.

## 8. Public frontend values required

Frontend values required later:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Notes:

- `NEXT_PUBLIC_API_BASE_URL` points the browser to the local backend.
- `NEXT_PUBLIC_SUPABASE_URL` is public-safe.
- `NEXT_PUBLIC_SUPABASE_ANON_KEY` is public-safe for browser use, but it is not an authority for business actions.

## 9. Backend-only secret values required

Backend-only values required later:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

Notes:

- Service role key must never enter frontend code or frontend env files.
- Database URL must never enter frontend code or frontend env files.
- JWT secret/JWKS config belongs to backend validation only.

## 10. Where to get Supabase URL

Future source:

- Supabase project settings, local Supabase output, or approved development project configuration.

Safety:

- Do not fetch or paste the value in this planning phase.
- User should manually provide or enter it only in the approved local env file during Phase 10C.

## 11. Where to get Supabase anon key

Future source:

- Supabase project API settings, local Supabase output, or approved development project configuration.

Rules:

- Use the anon/public key only for frontend.
- It may be exposed to the browser by design.
- It must not be confused with the service role key.
- Do not paste it into docs or reports.

## 12. Where to get service role key

Future source:

- Supabase project API settings or approved local development project configuration.

Rules:

- Backend-only.
- Never use in frontend.
- Never prefix with `NEXT_PUBLIC_`.
- Never commit.
- Never print.
- Use only when a backend operation explicitly requires elevated server-side authority.

## 13. Where to get JWT secret or JWKS config

Future source depends on the approved validation approach:

- Local JWT secret if using a local development Supabase JWT secret.
- JWKS URL if using Supabase JWKS-based validation.

Decision required before implementation:

- Confirm whether Phase 10C should configure local JWT secret, JWKS URL, or both.

Production note:

- Production should use the safest official Supabase-supported token validation strategy for the deployed project.

## 14. Rules for .env.local

Rules for `apps/web/.env.local`:

- Local-only.
- Must be gitignored.
- May contain only `NEXT_PUBLIC_*` values approved for frontend exposure.
- Must not contain service role key.
- Must not contain database URL.
- Must not contain backend JWT secret.
- Must not contain OpenAI, billing, email, SMS, WhatsApp, storage, or other backend secrets.

## 15. Rules for backend .env

Rules for `services/api/.env`:

- Local-only.
- Must be gitignored.
- May contain backend-only Supabase secrets.
- Must not be copied to frontend.
- Must not be printed by tests, logs, errors, docs, reports, RAG, memory, workflows, or audit.
- Must be loaded safely by backend config only.

## 16. Rules for .env.example

Rules for `.env.example`:

- Placeholder-only.
- No real values.
- Can document variable names.
- Can include safe local examples only for non-secret values, such as `NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001`.
- Must never include real anon key, service role key, JWT secret, database URL, or other secrets.

## 17. Git ignore and secret safety checklist

Before creating real env files in Phase 10C, verify:

- `.env`
- `.env.*`
- `apps/web/.env.local`
- `services/api/.env`
- Any other local secret files

are ignored by git or otherwise excluded from commits.

Checklist:

- Confirm no real env files are staged.
- Confirm no secrets appear in source files.
- Confirm no secrets appear in docs.
- Confirm no secrets appear in logs.
- Confirm no service role key appears in frontend bundle or frontend env.

## 18. Manual user action checklist

Future user-controlled actions for Phase 10C:

1. Confirm the Supabase environment source: local Supabase or approved dev project.
2. Manually obtain `NEXT_PUBLIC_SUPABASE_URL`.
3. Manually obtain `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
4. Manually obtain backend-only values only if Phase 10C scope requires them.
5. Confirm the intended JWT validation strategy.
6. Approve creation of `apps/web/.env.local`.
7. Approve creation of `services/api/.env` only if backend env setup is in scope.
8. Verify no secrets are copied into docs, chat, source code, or reports.

## 19. Frontend verification plan after env setup

Future frontend verification plan:

1. Start frontend with local env file present.
2. Open `/login`.
3. Confirm `Auth is not configured yet` is no longer shown if public values are valid.
4. Confirm page still does not expose secrets.
5. Confirm form can attempt Supabase auth without crashing.
6. Do not test real login success until the later functional auth test gate.

## 20. Backend verification plan after env setup

Future backend verification plan:

1. Start backend with local backend env file if approved.
2. Verify config imports without printing secrets.
3. Verify missing/invalid token still returns safe `401`.
4. Verify JWT validation strategy can be configured.
5. Do not validate real tokens until the approved functional auth gate.
6. Do not connect to remote database unless explicitly approved.

## 21. Auth page expected behavior after env setup

Expected auth UI behavior after frontend env setup:

- Auth pages render normally.
- Missing-config message disappears when both public values are configured.
- Login/signup/forgot-password submit actions can call Supabase Auth.
- Errors remain safe and user-friendly.
- No raw secrets or tokens are displayed.

## 22. Login/signup functional test plan for a later phase

Later functional test plan should include:

- Test invalid login credentials safely.
- Test valid login with an approved local/development user.
- Confirm Supabase session exists.
- Retrieve access token safely without printing it.
- Send token to backend as `Authorization: Bearer <token>`.
- Verify backend accepts or rejects token according to configured validation.
- Do not test against production users.

## 23. Backend JWT validation dependency

Functional authenticated backend flow depends on backend JWT validation.

Before protected business features:

- Backend must validate Supabase token signature.
- Backend must validate expiration and relevant claims.
- Backend must resolve user profile server-side.
- Backend must resolve workspace membership server-side.
- Frontend session must not be treated as business authority.

## 24. User profile dependency

A successful authenticated dashboard state requires a `user_profiles` row for the authenticated Supabase user.

Open decision:

- How will the first profile be created for local testing?
  - Manual local test data
  - Backend onboarding flow
  - Admin-only setup
  - Later migration/seed gate

No profile creation is approved in Phase 10B.

## 25. Workspace dependency

A successful workspace-verified state requires:

- A business workspace.
- Active workspace membership for the authenticated profile.
- A workspace ID selected or provided as requested context.

Workspace selector/list remains deferred.

No workspace data creation is approved in Phase 10B.

## 26. Rollback plan if env setup fails

Future rollback plan:

1. Stop local frontend/backend servers.
2. Remove or rename only the local env files created in Phase 10C, if approved.
3. Confirm auth pages return to `Auth is not configured yet` behavior.
4. Do not modify source code unless a separate bug fix is approved.
5. Do not delete migrations, source files, package files, or docs.

## 27. Risks/open questions

Risks:

- Accidentally placing service role key in frontend env.
- Accidentally committing real env files.
- Printing secrets during verification.
- Confusing anon key with service role key.
- Treating frontend session as backend/business authority.
- Testing against remote/prod Supabase unintentionally.

Open questions:

- Local Supabase or remote development Supabase for Phase 10C?
- JWT secret or JWKS for local backend validation?
- How to create a local test auth user safely?
- How to link the Supabase auth user to `user_profiles`?
- How to create first workspace membership for testing without unsafe seed data?

## 28. Recommended Phase 10C gate

Recommended next gate:

`Start Phase 10C Supabase local auth env file creation planning/execution with user-provided placeholders only.`

Phase 10C should explicitly decide whether to create local env files and should require user confirmation before any real values are added.
