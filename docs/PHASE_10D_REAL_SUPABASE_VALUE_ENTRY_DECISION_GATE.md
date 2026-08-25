# Phase 10D Real Supabase Value Entry Decision Gate

## 1. Phase 10D purpose

Phase 10D defines the decision gate for entering real Supabase values into local-only env files in a later approved phase.

This phase is planning and safety guidance only. No real values are entered, printed, copied, tested, or used here.

## 2. Current placeholder env status

Placeholder env files exist:

- `apps/web/.env.local`
- `services/api/.env`

Current values are placeholders only.

Root `.gitignore` contains:

- `.env`
- `.env.*`
- `!.env.example`

Direct `git check-ignore` verification could not fully run because the copied target folder has no `.git` metadata, but rule-based protection is present.

## 3. Why real values are needed

Real Supabase values are needed before the app can test functional auth behavior.

Until real values are entered locally:

- Auth pages can render.
- Auth pages show `Auth is not configured yet.`
- Login/signup/reset actions do not proceed.
- No real Supabase session can be created.

After approved local value entry:

- Frontend can initialize Supabase Auth.
- User can attempt local login/signup/reset flows.
- Frontend can retrieve a Supabase session token.
- Backend can later validate `Authorization: Bearer <token>` after JWT validation setup is complete.

## 4. Values needed for frontend

Frontend env values planned for `apps/web/.env.local`:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Frontend values must be public-safe only.

## 5. Values needed for backend

Backend env values planned for `services/api/.env`:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

Backend values are secret or backend-only unless explicitly documented otherwise.

## 6. Public-safe values explanation

Public-safe values:

- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`
- `NEXT_PUBLIC_API_BASE_URL`

The Supabase anon key is intended for browser use. It can be included in frontend code through `NEXT_PUBLIC_SUPABASE_ANON_KEY`.

However:

- It is not a service role key.
- It is not business authority.
- RLS and backend authorization still matter.
- Reports should still mention variable names only, not full values.

## 7. Backend-only secret values explanation

Backend-only values:

- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_JWKS_URL` if it points to validation infrastructure not intended for frontend configuration
- `SUPABASE_DB_URL`

These values must never be exposed in:

- Frontend files
- `NEXT_PUBLIC_*` variables
- Browser bundles
- Browser console
- Chat prompts
- Docs/reports
- RAG/memory/workflows/audit artifacts
- Screenshots
- Logs

## 8. Exact Supabase dashboard locations to copy values from

When the later value-entry phase is approved, the user should retrieve values from the Supabase dashboard manually.

Common Supabase dashboard locations:

- Project URL and anon key: Project Settings → API
- Service role key: Project Settings → API → service_role key
- JWT secret: Project Settings → API → JWT Settings, if exposed for the project
- Database connection string: Project Settings → Database → Connection string
- JWKS URL: derive from the project auth/JWKS endpoint or official Supabase docs for the project auth configuration

Do not paste values into chat. The user should manually type or paste them directly into the local env files only after approval.

## 9. Manual user entry process

Future approved process:

1. User opens local env file directly on their machine.
2. User copies values from the Supabase dashboard.
3. User pastes values only into the correct local env file.
4. User does not paste values into chat, reports, docs, screenshots, or logs.
5. User saves the env file locally.
6. Verification reports mention only variable names and whether they were present, not values.

## 10. What must never be pasted into chat

Never paste into ChatGPT/Codex chat:

- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_DB_URL`
- Database password
- Full JWT access token
- Refresh token
- Any service key
- Any bearer token
- Any production key
- Any user password

Prefer not to paste full frontend anon key either, even though it is public-safe by design. Reports should use variable names only.

## 11. What may be manually typed into local env files

Future manual local entry may include:

Frontend local file `apps/web/.env.local`:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Backend local file `services/api/.env`:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

Only the user should enter real values, and only after a later approved phase begins.

## 12. Service role key danger warning

The service role key is dangerous because it can bypass normal Row Level Security protections when used server-side.

Rules:

- Never place it in frontend env files.
- Never prefix it with `NEXT_PUBLIC_`.
- Never expose it to the browser.
- Never paste it into chat.
- Never print it in logs.
- Never include it in reports.
- Use it only in narrowly scoped backend operations after approval.

## 13. JWT secret/JWKS decision notes

A decision is still required:

- Use `SUPABASE_JWT_SECRET` for local JWT validation, or
- Use `SUPABASE_JWKS_URL` for JWKS-based validation.

Planning notes:

- Backend JWT validation must be configured before protected authenticated business actions.
- JWT validation must verify signature, expiration, and relevant claims.
- Backend must not trust frontend claims as business authority.
- Backend must resolve profile and workspace membership server-side.

## 14. Remote Supabase safety rules

Rules:

- Do not run Supabase CLI commands in this phase.
- Do not run migrations.
- Do not push schema changes.
- Do not seed data.
- Do not connect to production/remote DB unless explicitly approved.
- Do not test with production users.
- Do not expose remote secrets.

If using a remote development Supabase project later, it must be explicitly approved and treated separately from production.

## 15. Local-only verification plan after value entry

After future approved value entry:

1. Verify env files exist locally.
2. Verify app does not print env values.
3. Start frontend locally.
4. Confirm auth pages no longer show `Auth is not configured yet` if values are valid.
5. Start backend locally if backend env values are in scope.
6. Verify backend rejects missing/invalid token safely.
7. Do not test real login until the functional test gate.

## 16. Real login testing readiness checklist

Before real login testing:

- Frontend public values configured locally.
- Supabase auth project/source confirmed.
- Test user strategy approved.
- Backend JWT validation strategy approved.
- User profile setup strategy approved.
- Workspace membership setup strategy approved if dashboard workspace success will be tested.
- No production users or production secrets involved.

## 17. Backend JWT validation dependency

Backend JWT validation is required before protected backend actions can trust an authenticated request.

The backend must:

- Validate `Authorization: Bearer <token>`.
- Reject missing/invalid/expired tokens safely.
- Extract auth identity safely.
- Resolve `user_profiles` server-side.
- Resolve workspace membership server-side.
- Keep frontend session as non-authority.

## 18. User profile dependency

A real authenticated dashboard success state requires a matching `user_profiles` row.

Open decision:

- How should a test profile be created or linked to the Supabase auth user?

Options for a later phase:

- Manual local test setup
- Backend onboarding endpoint
- Admin-only setup
- Approved local seed gate

No user profile setup is approved in Phase 10D.

## 19. Workspace dependency

Workspace success requires:

- A business workspace.
- Active membership for the user profile.
- A requested workspace context.

Workspace selector/list remains deferred.

No workspace data setup is approved in Phase 10D.

## 20. Rollback plan if wrong values are entered

If wrong values are entered in a later phase:

1. Stop frontend/backend servers.
2. Replace wrong values with placeholders or remove the local env file after approval.
3. Do not commit the env file.
4. Do not paste wrong values into chat for debugging.
5. Report only variable names and error type.
6. Re-run safe configured-state checks.

## 21. Redaction/reporting rules

Reports may include:

- Variable names
- Whether a value is present
- Whether a value is missing
- Whether a value appears placeholder-like
- High-level error category

Reports must not include:

- Actual keys
- Actual tokens
- Actual DB URLs
- Actual JWT secrets
- Actual service-role values
- Passwords
- Refresh tokens

## 22. Risks/open questions

Risks:

- Service role key accidentally copied to frontend.
- Real secrets pasted into chat.
- Real env files accidentally committed.
- Backend uses token without proper validation.
- Frontend session treated as business authority.
- Remote/prod Supabase used unintentionally.

Open questions:

- Local Supabase or remote development Supabase for first auth test?
- JWT secret or JWKS for backend validation?
- How will local test user be created?
- How will `user_profiles` be linked?
- How will workspace membership be created for later workspace success tests?

## 23. Recommended Phase 10E gate

Recommended next gate:

`Start Phase 10E local env real value manual entry instructions only.`

Phase 10E should provide exact user-side manual editing instructions without asking the user to paste secrets into chat and without printing any real values in reports.
