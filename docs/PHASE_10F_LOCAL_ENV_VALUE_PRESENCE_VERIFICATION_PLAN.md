# Phase 10F Local Env Value Presence Verification Plan

## 1. Phase 10F purpose

Phase 10F plans a safe way to verify whether local env variables are present without printing or exposing real values.

This is planning only. No env files are opened, printed, modified, or validated in this phase.

## 2. Current env setup status

Current status:

- Placeholder env files exist:
  - `apps/web/.env.local`
  - `services/api/.env`
- Phase 10E manual entry instructions exist.
- User may later manually enter real values locally.
- Real values must never be pasted into ChatGPT/Codex.
- Reports must mention only variable names and status.

## 3. Why value presence verification is needed

Presence verification is needed before configured-state or real auth testing.

It helps confirm:

- Required variable names exist.
- Values are not blank.
- Values are no longer placeholders.
- Secret values are not printed.
- Frontend and backend env files are prepared for later verification phases.

## 4. What can be safely checked

Safe checks can report only:

- `PRESENT`
- `MISSING`
- `BLANK`
- `STILL_PLACEHOLDER`
- `NOT_CHECKED`

Safe checks can include variable names, but not values.

## 5. What must never be printed

Never print:

- Service role key
- JWT secret
- Database URL
- Database password
- JWT access token
- Refresh token
- Bearer token
- Production key
- User password
- Backend-only secrets
- Full Supabase anon key value

## 6. Frontend env presence checklist

Frontend file:

- `apps/web/.env.local`

Variables to check by name only:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

Allowed status output:

- Variable name
- Presence status
- Placeholder status

No values should be printed.

## 7. Backend env presence checklist

Backend file:

- `services/api/.env`

Variables to check by name only:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_JWKS_URL`
- `SUPABASE_DB_URL`

JWT validation can use either `SUPABASE_JWT_SECRET` or `SUPABASE_JWKS_URL`, depending on the later approved strategy.

Allowed status output:

- Variable name
- Presence status
- Placeholder status

No values should be printed.

## 8. Safe redaction rules

Redaction rules:

- Do not print raw env file lines.
- Do not echo values.
- Do not log parsed values.
- Do not include partial keys.
- Do not include first/last characters.
- Do not include value lengths if that could reveal sensitive information.
- Report only status labels.

Recommended status labels:

- `PRESENT`
- `MISSING`
- `BLANK`
- `STILL_PLACEHOLDER`

## 9. Safe verification command strategy

Future Phase 10G may use a small local script or command that:

1. Reads env files locally.
2. Checks whether each required variable name exists.
3. Checks whether each value is blank.
4. Checks whether each value contains obvious placeholder text.
5. Prints only variable name and status.
6. Never prints values.

No command should output env file contents directly.

Avoid:

- `Get-Content apps/web/.env.local`
- `Get-Content services/api/.env`
- `type .env`
- Any command that prints raw values

## 10. Frontend configured-state verification plan

Later configured-state verification may:

1. Confirm frontend env variables are no longer placeholders.
2. Start frontend locally only after approval.
3. Open `/login`.
4. Confirm `Auth is not configured yet` is gone if public values are configured.
5. Confirm no values are visible in the UI.
6. Confirm no secrets are printed in browser console.

Do not perform this in Phase 10F.

## 11. Backend config-load verification plan

Later backend config-load verification may:

1. Confirm backend env variables are present or intentionally deferred.
2. Import backend config without printing secrets.
3. Verify missing/invalid token still fails safely.
4. Verify JWT validation strategy is configured only after an approved implementation gate.

Do not perform this in Phase 10F.

## 12. Secret exposure prevention checklist

Before any future verification:

- Ensure reports mention variable names only.
- Ensure commands do not echo env files.
- Ensure terminal output is reviewed for accidental secret printing.
- Ensure browser UI does not display secrets.
- Ensure browser console does not print tokens.
- Ensure service role key is backend-only.
- Ensure frontend env does not contain backend-only variables.

## 13. User report format after manual value entry

Safe user report format:

```text
Frontend env values entered: yes
Backend env values entered: yes/no
No real values pasted into chat: yes
Ready for Phase 10G presence verification: yes
```

Do not include real values.

## 14. What to do if values are missing

If values are missing in a future check:

- Report variable name and `MISSING`.
- Do not print surrounding file contents.
- Ask user to manually update local env files.
- Do not guess or fill values automatically.

## 15. What to do if placeholder values remain

If placeholder values remain:

- Report variable name and `STILL_PLACEHOLDER`.
- Do not print the placeholder value unless it is a known generic placeholder label already documented.
- Ask user whether they want to proceed with manual replacement.
- Do not test real login.

## 16. What to do if wrong values were entered

If wrong values were entered:

- Do not paste or request the wrong value.
- Ask user to replace the value manually.
- Report only the affected variable name.
- If needed, ask user to restore placeholder text manually.
- Do not commit env files.

## 17. What not to test yet

Do not test yet:

- Real login
- Real signup
- Real password reset
- Supabase session persistence
- Backend JWT validation with real token
- Authenticated `/api/v1/me` success flow
- Workspace membership success flow
- Workspace selector/list
- Business modules
- Remote database behavior

## 18. JWT validation dependency

JWT validation remains a backend dependency before protected business features.

Future phases must decide:

- `SUPABASE_JWT_SECRET`, or
- `SUPABASE_JWKS_URL`

The backend must validate token signature and claims before accepting authenticated requests.

Frontend session is not business authority.

## 19. Real login testing dependency

Real login testing depends on:

- Frontend public Supabase values present.
- Supabase auth source confirmed.
- Test user strategy approved.
- Backend JWT validation strategy planned.
- User profile strategy planned.
- Workspace strategy planned if workspace success flow is tested.

## 20. Recommended Phase 10G gate

Recommended next gate:

`Start Phase 10G local env value presence verification execution only.`

Phase 10G should run a safe presence-only check that prints variable names and status labels only, never values.
