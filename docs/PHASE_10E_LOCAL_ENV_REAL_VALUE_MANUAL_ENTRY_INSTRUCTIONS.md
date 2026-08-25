# Phase 10E Local Env Real Value Manual Entry Instructions

## 1. Phase 10E purpose

Phase 10E provides user-side manual instructions for entering real Supabase values into local env files.

This phase is instructions only. No env files are edited, no real values are printed, no Supabase commands are run, and no login testing occurs here.

## 2. Current placeholder env status

Placeholder env files already exist:

- `apps/web/.env.local`
- `services/api/.env`

These files currently contain placeholder-only values from Phase 10C.

## 3. Safety warning before entering values

Before entering real values:

- Do not paste real keys into ChatGPT/Codex.
- Do not paste real secrets into docs or reports.
- Do not share screenshots that show secret values.
- Do not commit local env files.
- Do not put backend-only secrets in frontend files.
- Do not test real login until a later approved verification phase.

## 4. Files the user will edit manually

The user will manually edit these local-only files in a text editor:

Frontend:

- `apps/web/.env.local`

Backend:

- `services/api/.env`

Codex should not edit these files with real values.

## 5. Frontend file instructions

File:

- `apps/web/.env.local`

Use this file only for frontend/browser-safe values.

Allowed value types:

- Local backend API base URL
- Supabase project URL
- Supabase anon/public key

Never put backend-only secrets in this file.

## 6. Backend file instructions

File:

- `services/api/.env`

Use this file only for backend/runtime values.

Allowed value types:

- Supabase URL
- Service role key
- JWT secret or JWKS URL
- Database URL

These values must remain backend-only and local-only.

## 7. Supabase dashboard locations for frontend values

Use the Supabase dashboard manually.

Typical locations:

- Project URL: Project Settings → API
- Anon/public key: Project Settings → API → anon/public key

Copy these values directly into `apps/web/.env.local`.

Do not paste values into ChatGPT/Codex.

## 8. Supabase dashboard locations for backend-only values

Use the Supabase dashboard manually.

Typical locations:

- Service role key: Project Settings → API → service_role key
- JWT secret: Project Settings → API → JWT Settings, if available
- Database URL: Project Settings → Database → Connection string
- JWKS URL: project auth/JWKS endpoint or official Supabase docs for the selected project setup

Copy backend-only values directly into `services/api/.env` only after explicit approval.

Do not paste values into ChatGPT/Codex.

## 9. Values safe for frontend

Frontend-safe values:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

The anon key is designed for browser use. It is public-safe but must not be confused with the service role key.

## 10. Values never safe for frontend

Never put these in frontend files:

- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_DB_URL`
- Database password
- Service role key
- JWT access token
- Refresh token
- Bearer token
- Production secret
- User password

## 11. Exact frontend variables to replace by name only

In `apps/web/.env.local`, replace placeholder values for:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Do not add service role key, database URL, JWT secret, or backend secrets to this file.

## 12. Exact backend variables to replace by name only

In `services/api/.env`, replace placeholder values for:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

Only fill the JWT secret or JWKS URL that matches the later approved backend validation strategy.

## 13. Manual editing steps for apps/web/.env.local

Manual steps:

1. Open `apps/web/.env.local` in a local editor.
2. Keep `NEXT_PUBLIC_API_BASE_URL` pointed at the local backend unless intentionally changed.
3. Replace `NEXT_PUBLIC_SUPABASE_URL` placeholder with the Supabase project URL.
4. Replace `NEXT_PUBLIC_SUPABASE_ANON_KEY` placeholder with the Supabase anon/public key.
5. Save the file locally.
6. Do not paste the values into chat.
7. Do not commit the file.

## 14. Manual editing steps for services/api/.env

Manual steps:

1. Open `services/api/.env` in a local editor.
2. Replace `SUPABASE_URL` placeholder if backend needs it.
3. Replace `SUPABASE_SERVICE_ROLE_KEY` placeholder only if backend service-role usage is approved.
4. Replace either `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL` according to the approved JWT validation strategy.
5. Replace `SUPABASE_DB_URL` placeholder only with an approved local/development database URL.
6. Save the file locally.
7. Do not paste the values into chat.
8. Do not commit the file.

## 15. What not to paste into ChatGPT/Codex

Never paste these into ChatGPT/Codex:

- Service role key
- JWT secret
- Database URL
- Database password
- JWT access token
- Refresh token
- Bearer token
- Production key
- User password
- Any backend-only secret

For frontend public values, prefer reporting only that they were entered, not the full values.

## 16. How to confirm values were entered without exposing them

Safe confirmation wording:

- `Frontend env values entered.`
- `Backend env values entered.`
- `Frontend public values are present.`
- `Backend-only values are present.`

Do not include actual values.

## 17. How to report safely after manual entry

Safe report format:

```text
Frontend env values entered: yes
Backend env values entered: yes/no
No real values pasted into chat: yes
Ready for Phase 10F verification planning: yes
```

Do not paste keys, tokens, DB URLs, or passwords.

## 18. Verification that should happen later, not now

Deferred verification:

- Start frontend and confirm auth pages no longer show missing config.
- Start backend and confirm config loads without printing secrets.
- Confirm invalid/missing token behavior remains safe.
- Plan real login test with an approved user.
- Plan backend JWT validation verification.
- Plan user profile and workspace membership setup.

Do not perform these checks in Phase 10E.

## 19. Rollback instructions if wrong values are entered

If wrong values are entered:

1. Stop any running frontend/backend servers.
2. Open the local env file manually.
3. Replace wrong values with placeholders or correct values.
4. Do not paste wrong values into chat.
5. Do not commit the env file.
6. Report only which variable names were corrected.

## 20. Recommended Phase 10F gate

Recommended next gate:

`Start Phase 10F local env value presence verification planning only.`

Phase 10F should verify presence/configured-state without printing real values, and should still avoid real login until the functional auth test gate is approved.
