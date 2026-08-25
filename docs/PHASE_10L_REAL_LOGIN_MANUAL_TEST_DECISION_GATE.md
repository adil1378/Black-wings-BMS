# Phase 10L Real Login Manual Test Decision Gate

## 1. Phase 10L purpose

Phase 10L defines the decision gate before any real login, signup, or password reset testing.

This phase is decision/planning only. No credentials are submitted, no users are created, no password reset is tested, no Supabase commands are run, and no secrets are printed.

## 2. Current auth readiness status

Current status:

- Frontend Supabase env values are present.
- Auth configured-state visual verification passed.
- Auth pages no longer show `Auth is not configured yet`.
- Real login has not been tested.
- Signup has not been tested.
- Password reset has not been tested.
- Backend JWT validation is not implemented yet.
- User profile and workspace setup are deferred.

## 3. What is ready now

Ready now:

- Login page renders.
- Signup page renders.
- Forgot-password page renders.
- Frontend Supabase client can be configured from local frontend env values.
- A manual browser login test can be planned.

## 4. What is not ready yet

Not ready yet:

- Backend JWT validation.
- Protected backend authenticated success flow.
- User profile bootstrap/linking.
- Workspace membership setup.
- Workspace selector/list.
- Business modules.
- Password reset route completion.

## 5. Real login test decision options

Options:

A. Test login with an existing Supabase test user manually prepared by the user.

B. Test invalid login only, to verify safe failure behavior without needing a valid user.

C. Defer real login until backend JWT validation planning is complete.

Recommendation:

- Prefer option A when the user has a safe manually created test user.
- Option B is safer if there is no prepared test user yet.
- Option C is acceptable if backend validation should be planned first.

## 6. Signup test decision options

Options:

A. Do not test signup yet.

B. Test signup only after confirming Supabase signup and email confirmation behavior.

C. Use Supabase dashboard to manually create a test user instead of UI signup.

Recommendation:

- Prefer not testing signup yet unless email confirmation behavior is understood.
- Prefer a manually created Supabase test user for the first login test.

## 7. Password reset test decision options

Options:

A. Do not test password reset yet.

B. Test only request submission with a safe test email after email delivery setup is understood.

C. Defer until reset-password route and email handling are planned.

Recommendation:

- Defer password reset testing.

## 8. Test user strategy

Recommended test user strategy:

- Use a dedicated Supabase development/test user.
- User creates or confirms the test user manually in Supabase dashboard.
- Do not use personal/main password.
- Do not use production user credentials.
- Do not paste test credentials into ChatGPT/Codex.
- Do not include test password in reports.

## 9. Email confirmation decision notes

If email confirmation is enabled:

- Signup may require email confirmation before login succeeds.
- Signup may not create an immediate session.
- Confirmation links must not be pasted into chat.
- Reports may say only whether email confirmation was required.

## 10. Safe credential handling rules

Rules:

- User types credentials manually into browser.
- Credentials are never pasted into chat.
- Passwords are never printed in terminal or reports.
- Tokens/cookies are never inspected or copied unless a later approved diagnostic explicitly requires safe redaction.
- Do not store test credentials in docs.

## 11. Safe browser testing rules

Rules:

- Use local frontend only.
- Do not use production credentials.
- Do not submit password reset unless explicitly approved.
- Do not inspect or copy tokens.
- Do not paste browser console token/cookie output into chat.
- Stop after recording safe result status.

## 12. Safe reporting format

Future safe report format:

```text
login attempted: yes/no
result: success/failure
safe error category if failed: <category only>
credentials shown: no
tokens shown: no
cookies shown: no
env values shown: no
backend protected endpoint tested: no
```

## 13. What must never be pasted into ChatGPT/Codex

Never paste:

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
- Email confirmation links
- Reset password links

## 14. Backend JWT validation limitation

Backend JWT validation is not implemented yet.

A successful frontend login only proves the browser can create a Supabase session. It does not prove backend authorization, backend profile resolution, backend workspace membership, or protected API access.

## 15. User profile limitation

After login, the backend may still report missing user profile until a `user_profiles` row is created and linked to the Supabase auth user.

User profile setup remains deferred.

## 16. Workspace limitation

Workspace success requires:

- Business workspace
- User profile
- Active workspace membership
- Workspace context selection

Workspace selector and workspace setup remain deferred.

## 17. What success would mean

A successful manual frontend login test would mean:

- Supabase frontend env values are usable.
- Supabase Auth accepts the test credentials.
- Browser session creation works.
- Auth UI can transition out of basic credential submission.

## 18. What success would NOT mean

A successful manual frontend login test would not mean:

- Backend JWT validation works.
- Backend authorization is complete.
- User profile exists.
- Workspace membership exists.
- Protected backend APIs are ready.
- Workspace selector is ready.
- Business modules are ready.

## 19. What failure categories are acceptable

Acceptable safe failure categories:

- Invalid credentials
- Email confirmation required
- Signup disabled
- Auth project misconfigured
- Network/CORS issue
- Supabase unavailable
- Unexpected safe error

Do not report raw error payloads if they contain sensitive details.

## 20. Cleanup/rollback plan

If a test user is created later:

- Cleanup must be approved separately.
- User should delete test user manually from Supabase dashboard if appropriate.
- Do not delete production users.
- Do not run cleanup scripts without approval.
- Do not paste test credentials or tokens in cleanup reports.

## 21. Recommended option

Recommended option:

- Use an existing Supabase test user created manually by the user in the Supabase dashboard.
- Do not use personal/main password.
- Do not paste credentials into chat.
- Report only safe result labels.

If no test user exists, choose either:

- invalid-login-only test first, or
- plan manual test user creation in the Supabase dashboard before login testing.

## 22. Recommended Phase 10M gate

Recommended next gate:

`Start Phase 10M real login manual test execution with existing test user only.`

Phase 10M should proceed only if the user confirms they have a safe test user and will type credentials manually in the browser without sharing credentials, tokens, cookies, or env values.
