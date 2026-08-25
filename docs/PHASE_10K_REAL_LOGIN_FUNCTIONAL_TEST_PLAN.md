# Phase 10K Real Login Functional Test Plan

## 1. Phase 10K purpose

Phase 10K plans how real login functional testing should happen safely in a later phase.

This phase is planning only. It does not submit credentials, create users, test login, test signup, test password reset, run Supabase commands, connect to a database, modify code, or print secrets.

## 2. Current auth UI configured-state status

Current status:

- Frontend auth configured-state verification passed.
- `/login` returned `200`.
- `/signup` returned `200`.
- `/forgot-password` returned `200`.
- Expected form content was visible.
- `Auth is not configured yet` was not visible on checked auth routes.

## 3. Current frontend env status

Frontend Supabase env values are present locally:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_SUPABASE_URL`
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`

No raw values, masked values, key fragments, value lengths, tokens, or secrets were printed during prior checks.

## 4. Current backend auth/JWT status

Current backend state:

- Backend auth/context foundation exists.
- Backend tests previously passed.
- Backend JWT validation for real Supabase tokens is not implemented or verified yet.
- Backend protected actions must not rely on frontend session alone.

## 5. Why real login testing needs a plan

Real login testing needs a plan because it can involve:

- Real credentials
- Supabase Auth network calls
- Browser session tokens
- Access tokens and refresh tokens
- User creation or email confirmation state
- Backend JWT validation dependency
- User profile and workspace setup dependencies

The test must avoid exposing credentials, tokens, cookies, or Supabase values in chat, logs, reports, screenshots, or docs.

## 6. What can be tested safely now

Safe to plan now:

- Which login flow to test later.
- Whether signup should be used to create a test user or whether an existing test user should be prepared manually.
- What safe result reporting should look like.
- How to avoid printing credentials and tokens.
- Which backend dependencies must remain deferred.

## 7. What must not be tested yet

Do not test yet:

- Real login
- Real signup
- Real password reset
- Real email confirmation
- Backend JWT validation with a real token
- Authenticated `/api/v1/me` success flow
- Workspace membership success flow
- Workspace selector/list
- Business modules

## 8. Test user strategy options

Options for a later approved phase:

- Use an existing safe development/test Supabase user.
- Manually create a test user in the Supabase dashboard.
- Use `/signup` from the UI only after signup testing is explicitly approved.
- Defer signup and test only invalid-login behavior first.

Rules:

- Do not paste test passwords into ChatGPT/Codex.
- Do not print test user credentials in reports.
- Do not use production users.

## 9. Signup testing decision gate

Before signup testing, decide:

- Is signup enabled in the Supabase auth project?
- Is email confirmation required?
- Should the test use a disposable test email?
- Who will clean up the test user?
- Is the user profile creation flow ready, or will profile remain missing?

Signup testing should not begin until these are answered.

## 10. Login testing decision gate

Before login testing, decide:

- Which test user will be used.
- Whether the password is known only to the user.
- Whether the user will type credentials manually in the browser.
- Whether success criteria is only frontend session creation.
- Whether backend token validation is in scope or deferred.

Login test reports must never include credentials, tokens, cookies, or env values.

## 11. Password reset testing decision gate

Before password reset testing, decide:

- Is reset email delivery configured?
- Is the target email a safe test email?
- Is a reset-password route implemented?
- Should the test stop after request submission, without following the reset link?

Password reset testing remains deferred until explicitly approved.

## 12. Email confirmation considerations

If Supabase email confirmation is enabled:

- Signup may not immediately create a usable session.
- User may need to confirm email manually.
- Confirmation links should not be pasted into chat.
- Reports should say only whether email confirmation was required.

## 13. Backend JWT validation dependency

Frontend Supabase login may create a frontend session, but backend protected actions must still wait for backend JWT validation.

Backend must eventually:

- Validate `Authorization: Bearer <token>`.
- Verify token signature and expiration.
- Resolve backend user profile.
- Resolve workspace membership.
- Reject missing/invalid tokens safely.

Successful frontend login does not mean backend authorization is complete.

## 14. User profile dependency

After frontend login, backend user/profile state may still be incomplete.

The dashboard or backend may show missing profile until a `user_profiles` row is created and linked to the Supabase auth user.

Profile setup remains deferred.

## 15. Workspace dependency

Workspace success requires:

- Business workspace exists.
- User profile exists.
- Active workspace membership exists.
- Workspace context is selected or provided.

Workspace setup and selector/list remain deferred.

## 16. Safe manual browser test plan

Future safe manual login test plan:

1. Start frontend locally.
2. Open `/login`.
3. User manually enters test credentials in the browser.
4. User submits login.
5. Observe only safe UI outcome.
6. Do not inspect or copy access tokens.
7. Do not paste credentials into chat.
8. Report only safe result labels.

If backend is not part of the test, do not interpret frontend login success as backend auth success.

## 17. Safe result reporting format

Safe report format:

```text
login attempted: yes/no
result: success/failure
safe error category if failed: <category only>
credentials shown: no
tokens shown: no
cookies shown: no
env values shown: no
backend protected endpoint tested: no/yes
```

Do not include:

- Email address unless explicitly approved and non-sensitive.
- Password.
- Access token.
- Refresh token.
- Bearer token.
- Cookie value.
- Supabase env value.

## 18. Secret/password redaction rules

Never print or paste:

- Passwords
- Access tokens
- Refresh tokens
- Bearer tokens
- JWTs
- Cookies
- Supabase service role key
- Supabase anon key value
- Supabase URL value if the user wants it private
- Database URL
- JWT secret
- User confirmation links

Reports should use variable names and status labels only.

## 19. Failure handling plan

If login fails in a later phase:

- Report safe error category only.
- Do not paste raw error payload if it contains sensitive details.
- Do not paste credentials.
- Do not retry repeatedly without a reason.
- Do not modify code automatically.
- Ask for approval before any fix.

Possible safe categories:

- invalid credentials
- email confirmation required
- auth project misconfigured
- network/CORS issue
- Supabase unavailable
- unexpected safe error

## 20. Rollback/cleanup plan for test users

If test users are created later:

- Track only non-sensitive identifiers if needed.
- Clean up test users from Supabase dashboard only after approval.
- Do not delete production users.
- Do not run cleanup scripts unless explicitly approved.
- Do not paste user passwords or tokens in cleanup reports.

## 21. Recommended order before protected backend features

Recommended order:

1. Confirm frontend login can create a Supabase session.
2. Plan backend JWT validation implementation.
3. Implement/verify backend JWT validation.
4. Plan user profile bootstrap/linking.
5. Plan workspace membership setup.
6. Only then test protected backend endpoints and workspace-aware UI.

## 22. Risks/open questions

Risks:

- Exposing credentials or tokens in chat/logs/reports.
- Confusing frontend session success with backend authorization success.
- Testing against production users or production Supabase by mistake.
- Creating test users without cleanup plan.
- Backend protected endpoints tested before JWT validation is ready.

Open questions:

- Should the first functional test be invalid-login only or valid-login with a prepared test user?
- Is signup enabled and safe to test?
- Is email confirmation enabled?
- Which JWT validation strategy should backend use?
- How will user profile and workspace membership be prepared later?

## 23. Recommended Phase 10L gate

Recommended next gate:

`Start Phase 10L real login manual test decision gate only.`

Phase 10L should decide whether to test invalid login, valid login with an existing test user, signup, or defer functional auth until backend JWT validation planning is complete.
