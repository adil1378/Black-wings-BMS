# Phase 10A Supabase Local Auth Environment Plan

## 1. Phase 10A purpose

Phase 10A plans the safe local Supabase auth environment setup needed before testing real login/session behavior.

This is planning only. No real env files, secrets, Supabase commands, database actions, or code changes are part of this phase.

## 2. Current completed status

Completed and preserved:

- Phase 7/8 local frontend-backend connection was verified.
- Phase 9C Auth/Login UI foundation was implemented.
- Phase 9D Auth UI local warm-up verification passed.
- Phase 9E user-side manual browser visual confirmation passed.

Current canonical Phase 9E status:

- Visual pass.
- `/login`, `/signup`, `/forgot-password`, and `/` loaded correctly in the real browser.
- Auth pages showed safe missing-config behavior.

## 3. Current Auth UI status

Auth UI foundation exists for:

- Login
- Signup
- Forgot password

Current behavior without Supabase env values:

- Auth pages render safely.
- Auth pages show `Auth is not configured yet.`
- Form submit does not proceed because auth is intentionally not configured.
- No real Supabase keys are present.

## 4. Current backend auth/context status

Backend foundation exists for:

- Auth dependency structure
- JWT validation structure
- Request context resolution
- User profile lookup plan/implementation foundation
- Workspace membership lookup plan/implementation foundation
- Safe API errors

Backend remains the authority for:

- Token validation
- User profile resolution
- Workspace membership verification
- Protected business actions
- Protected business data

Frontend session state is not business authority.

## 5. Current Supabase/database status

Current database/RLS foundation exists locally from earlier phases:

- Identity/workspace database migration passed local testing.
- RLS read policy migration passed local testing.
- RLS is enabled on identity/workspace tables.
- Minimal authenticated read policies exist for approved tables.

Remote Supabase database has not been touched in this workflow.

## 6. Why Supabase env setup is needed next

Supabase env setup is needed before the frontend can create a real Supabase auth session.

Without local Supabase public values:

- Auth UI can render.
- Login/signup/reset actions are intentionally disabled by config guard.
- Dashboard remains unauthenticated/display-only.

With proper local Supabase public values in a later phase:

- Frontend can call Supabase Auth using the anon key.
- Supabase can manage the browser session.
- Frontend can retrieve an access token from the session.
- Frontend can send `Authorization: Bearer <token>` to the backend.

## 7. Frontend env values needed later

Future frontend env placeholders:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
NEXT_PUBLIC_SUPABASE_URL=
NEXT_PUBLIC_SUPABASE_ANON_KEY=
```

Notes:

- These values should be added only in a later approved phase.
- Real values should go into local-only env files such as `.env.local`, not committed docs or source code.
- The frontend should only receive public-safe values.

## 8. Backend env values needed later

Future backend-only env placeholders:

```env
SUPABASE_DB_URL=
SUPABASE_SERVICE_ROLE_KEY=
SUPABASE_JWT_SECRET=
SUPABASE_JWKS_URL=
```

Exact JWT validation strategy must be confirmed before production use:

- Local strategy may use a known local JWT secret only if explicitly approved.
- Production strategy should prefer Supabase JWKS or the safest official validation approach for the deployed Supabase project.

## 9. Which values are public-safe

Public-safe frontend values:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Important:

- `NEXT_PUBLIC_SUPABASE_ANON_KEY` is designed for browser use.
- It is not a service-role key.
- It does not make the frontend an authority.
- RLS and backend authorization still matter.

## 10. Which values are secret/backend-only

Backend-only values:

- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- Private JWKS configuration if applicable
- `SUPABASE_DB_URL`
- Any database password
- Any service account credential

These must never be exposed to:

- Frontend source code
- Browser bundles
- Browser console
- Public docs
- Client env variables
- RAG/memory/workflows/audit logs
- Screenshots or support messages

## 11. Supabase anon key rules

Rules for the Supabase anon key:

- It may be used by the frontend only as `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
- It should be paired with `NEXT_PUBLIC_SUPABASE_URL`.
- It should never be confused with the service role key.
- It should be treated as public but still handled carefully in docs and reports.
- It does not authorize protected business actions by itself.
- Backend must still validate tokens and resolve profile/workspace membership.

## 12. Supabase service role key rules

Rules for the Supabase service role key:

- Backend-only.
- Never put in frontend env variables.
- Never prefix with `NEXT_PUBLIC_`.
- Never commit to source control.
- Never print in logs.
- Never paste into docs, reports, RAG, memory, workflows, or audit artifacts.
- Use only for carefully scoped server-side operations when explicitly approved.
- Do not use it to broadly bypass tenant isolation.

## 13. JWT validation planning notes

Future backend token validation must verify incoming Supabase access tokens from:

```http
Authorization: Bearer <token>
```

Planning requirements:

- Validate token signature.
- Validate issuer/audience as appropriate for Supabase configuration.
- Validate expiration.
- Extract only needed identity fields.
- Do not trust raw frontend claims for business authorization.
- Resolve backend `user_profile` from validated auth identity.
- Resolve workspace membership server-side.

Open decision:

- Confirm whether local verification should use Supabase JWKS, local JWT secret, or another official Supabase-supported method.

## 14. Local-only setup strategy

Future local-only setup strategy:

1. Keep `.env.example` placeholder-only.
2. User manually creates local env files only after approval.
3. Add frontend public values to local frontend env file.
4. Add backend-only values to local backend env file.
5. Start local backend and frontend.
6. Verify auth pages no longer show `Auth is not configured yet.`
7. Test login only with an approved local Supabase auth user.
8. Verify backend receives and validates `Authorization: Bearer <token>`.

No remote database action should occur unless a later phase explicitly approves it.

## 15. Remote Supabase safety rules

Rules:

- Do not run `supabase login` unless explicitly approved.
- Do not run `supabase link` unless explicitly approved.
- Do not run `supabase db push` unless explicitly approved.
- Do not connect to production/remote database without explicit approval.
- Do not paste production secrets into local files or docs.
- Do not test with production users.
- Do not seed remote data.

## 16. Real env file creation decision gate

Real env files should not be created in Phase 10A.

A later Phase 10B gate should explicitly decide:

- Which local env files to create.
- Which values the user will manually add.
- Which files must be gitignored.
- How to verify values are loaded without printing them.

Potential local files, if approved later:

- `apps/web/.env.local`
- `services/api/.env`

No real values should be written by Codex unless explicitly approved and provided safely by the user.

## 17. Frontend auth flow after env setup

Future flow:

1. Frontend reads public Supabase URL and anon key.
2. Frontend creates Supabase browser client.
3. User signs in through `/login`.
4. Supabase manages the browser session.
5. Frontend retrieves access token from Supabase session.
6. Frontend sends access token to backend as:

```http
Authorization: Bearer <token>
```

7. Backend validates token and resolves profile/workspace context.

## 18. Backend token validation flow after env setup

Future backend flow:

1. Read `Authorization` header.
2. Require `Bearer` token format.
3. Validate JWT with approved Supabase validation strategy.
4. Resolve authenticated user identity.
5. Resolve `user_profiles` row.
6. Resolve active `workspace_memberships` row when workspace context is requested.
7. Return safe errors for unauthenticated, missing profile, invalid workspace, or inactive membership.

## 19. User profile dependency

Real authenticated dashboard success requires an existing backend `user_profiles` row mapped to the Supabase auth user.

Open planning decision:

- Should profile creation be manual seed/test setup, backend controlled onboarding, or a later profile bootstrap endpoint?

Current rule:

- Do not auto-create profiles in Phase 10A.

## 20. Workspace dependency

Workspace success requires:

- A valid business workspace.
- An active workspace membership for the authenticated user profile.
- A workspace ID sent as requested context where required.

Current rule:

- Do not implement workspace selector/list in Phase 10A.
- Do not create workspace seed data in Phase 10A.

## 21. Testing plan for future Phase 10B

Future Phase 10B testing plan should include:

- Verify env files exist only locally and are ignored.
- Verify frontend can detect configured public Supabase values without printing them.
- Verify auth UI changes from `Auth is not configured yet.` to configured state.
- Verify login failure/success behavior with safe messages.
- Verify Supabase session exists after login.
- Verify access token can be sent to backend.
- Verify backend rejects missing/invalid token safely.
- Verify backend accepts a valid local token only after approved JWT validation strategy is configured.
- Verify no service-role key appears in frontend bundle or browser.

## 22. Risks/open questions

Open questions:

- Which Supabase project/local instance should provide auth values for local testing?
- Should Phase 10B use local Supabase or a remote development Supabase project?
- What is the safest backend JWT validation strategy for the chosen environment?
- How will test users be created without unsafe seed or remote data changes?
- How will `user_profiles` be linked to Supabase auth users?
- How will the first workspace membership be created for testing?

Risks:

- Accidentally exposing service role key to frontend.
- Confusing anon key with service role key.
- Trusting frontend session claims as business authority.
- Testing against remote/prod data unintentionally.
- Printing secrets in logs or reports.

## 23. Safety rules

Safety rules for Phase 10 and later:

- Frontend is not authority.
- Backend validates tokens.
- Backend resolves profile and workspace membership.
- Service role key stays backend-only.
- Do not expose secrets in frontend, logs, docs, reports, RAG, memory, workflows, or audit.
- Do not connect to remote database without explicit approval.
- Do not run Supabase commands without explicit approval.
- Do not create real env files without explicit approval.
- Do not implement workspace selector or business modules until auth foundation is verified.

## 24. Recommended Phase 10B gate

Recommended next gate:

`Start Phase 10B Supabase local auth environment implementation planning only.`

Phase 10B should plan exact env-file names, manual user-provided values, gitignore safety, frontend configured-state verification, backend JWT validation strategy, and local-only test boundaries before any real env files are created.
