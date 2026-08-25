# Phase 11A Backend JWT Validation Plan

## 1. Phase 11A purpose

Phase 11A plans backend JWT validation for Supabase-authenticated requests.

The purpose is to define how the FastAPI backend should validate `Authorization: Bearer <token>` before accepting authenticated requests or protected business actions.

This is planning only. No code, env files, tokens, cookies, servers, Supabase commands, database actions, or endpoint tests are used in this phase.

## 2. Current auth/login status

Current status:

- Frontend Supabase env values are present locally.
- Auth configured-state verification passed.
- User manually tested frontend login with an existing Supabase test user.
- Login result category: `SUCCESS_SESSION_CREATED`.
- Safe UI observation: `signed in successfully`.
- No credentials, tokens, cookies, or env values were printed.
- Backend protected endpoints were not tested.

## 3. Why backend JWT validation is required

Frontend login only proves a browser-side Supabase session can be created.

Backend JWT validation is required because:

- Frontend session state is not business authority.
- Backend must verify token signature and expiration.
- Backend must reject missing, malformed, invalid, or expired tokens safely.
- Backend must resolve user profile server-side.
- Backend must verify workspace membership server-side.
- Protected business data must not rely on frontend claims alone.

## 4. Current backend auth/context status

Current backend foundation includes:

- FastAPI app foundation
- Auth dependency structure
- Request context structure
- Authorization helper structure
- Safe error handling
- Backend tests for current foundation

Current limitation:

- Real Supabase JWT validation is not implemented yet.

## 5. Current frontend token forwarding status

Frontend auth helpers can later retrieve a Supabase session token.

Current limitation:

- Dashboard authenticated token forwarding is not wired into protected backend calls yet.
- Backend protected endpoint success with a real token has not been tested.

Future behavior:

```http
Authorization: Bearer <token>
```

The frontend must forward the access token only as an Authorization header and must not expose it in UI, logs, reports, or screenshots.

## 6. Approved planning scope

Approved for this phase:

- Plan backend JWT validation strategies.
- Plan environment values needed later.
- Plan safe failure behavior.
- Plan profile and workspace dependencies.
- Plan Phase 11B test strategy.

Not approved:

- Implement JWT validation.
- Inspect real tokens.
- Request user tokens.
- Test authenticated backend endpoints.
- Run servers.
- Run Supabase commands.

## 7. Deferred scope

Deferred:

- JWT validation implementation
- Real token testing
- Frontend token forwarding implementation
- Authenticated `/api/v1/me` success test
- Authenticated workspace success test
- User profile creation/linking
- Workspace membership setup
- Workspace selector/list
- Business modules

## 8. JWT validation strategy options

Main options:

1. Supabase JWKS strategy
2. Supabase JWT secret strategy

Both must verify:

- Token format
- Signature
- Expiration
- Issuer/audience as appropriate
- Required identity claim

Both must avoid printing token contents or claims unnecessarily.

## 9. Supabase JWKS strategy

JWKS strategy:

- Backend fetches or uses Supabase JWKS metadata to validate token signatures.
- Compatible with asymmetric signing/key rotation patterns.
- Usually better aligned with modern hosted auth validation when available.

Considerations:

- Requires `SUPABASE_JWKS_URL` or equivalent configured endpoint.
- Requires HTTP fetch/caching behavior or a JWKS-capable JWT library.
- Must avoid network fetch on every request if caching is available.
- Must handle JWKS fetch errors safely.

## 10. Supabase JWT secret strategy

JWT secret strategy:

- Backend validates token using a shared JWT secret.
- Simpler for local development if Supabase exposes a local/development JWT secret.

Considerations:

- `SUPABASE_JWT_SECRET` is backend-only.
- It must never enter frontend files.
- It must never be printed.
- Rotating the secret requires backend env update.
- Production use must be confirmed against Supabase's current recommended validation approach.

## 11. Recommended validation strategy

Recommended strategy:

- Prefer JWKS for production-oriented planning when Supabase Auth supports it for the selected project.
- Use JWT secret for local development only if JWKS is not available or if the local Supabase setup is explicitly based on a shared JWT secret.

Phase 11B should inspect current backend dependencies and choose the smallest safe implementation path.

Do not implement either strategy until Phase 11B or later is explicitly approved.

## 12. Required backend env values

Possible backend env values:

- `SUPABASE_URL`
- `SUPABASE_JWKS_URL`
- `SUPABASE_JWT_SECRET`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_DB_URL`

JWT validation may require either:

- `SUPABASE_JWKS_URL`, or
- `SUPABASE_JWT_SECRET`

Service role and DB URL are not required for pure token signature validation but may be needed for profile/database resolution depending on backend design.

## 13. Backend dependency/package considerations

Current backend already uses PyJWT from earlier phases.

Potential needs:

- PyJWT for JWT decoding/validation.
- Cryptography support for signature validation.
- HTTP client for JWKS fetch if using JWKS.
- Cache strategy for JWKS keys.

Phase 11B should inspect current `services/api/pyproject.toml` before recommending package changes.

Do not install packages in Phase 11A.

## 14. Authorization header parsing plan

Header format:

```http
Authorization: Bearer <token>
```

Parsing rules:

- Missing header → safe `401`.
- Wrong scheme → safe `401`.
- Empty token → safe `401`.
- Extra malformed parts → safe `401`.
- Do not log token.
- Do not echo token in response.

## 15. Token validation failure behavior

Safe `401` cases:

- Missing token
- Malformed Authorization header
- Invalid signature
- Expired token
- Unsupported algorithm
- Missing required subject/auth identity
- Invalid issuer/audience if those checks are configured

Response should be generic and safe, such as:

- `Invalid authentication token.`
- `Authentication required.`

Do not expose validation internals or token claims.

## 16. User profile resolution plan

After token validation:

1. Extract Supabase auth user ID from validated claims.
2. Query backend database for matching `user_profiles` row.
3. Require active/non-deleted profile as appropriate.
4. Return safe missing-profile behavior if no profile exists.

Profile-missing behavior should be separate from invalid-token behavior.

Possible status:

- `403` if authenticated but not provisioned.
- Or `404` if the API wants to hide profile existence details.

The existing backend error strategy should guide the final choice.

## 17. Workspace membership dependency

Workspace-aware requests require:

1. Valid token.
2. Resolved user profile.
3. Requested workspace context.
4. Active workspace membership verified server-side.

Failure behavior:

- Missing/invalid workspace ID → safe `400`.
- No active membership → safe `403`.

Frontend workspace ID is requested context only, not authority.

## 18. /api/v1/me authenticated behavior plan

Future authenticated `/api/v1/me` behavior:

- Require valid Authorization bearer token.
- Resolve profile server-side.
- Return safe auth/profile summary.
- Do not expose raw JWT claims.
- Do not expose permissions or service secrets.

If token valid but profile missing:

- Return safe profile-missing response according to backend error strategy.

## 19. /api/v1/workspaces/current authenticated behavior plan

Future authenticated `/api/v1/workspaces/current` behavior:

- Require valid Authorization bearer token.
- Require `X-Workspace-Id` header.
- Parse workspace ID before DB-backed membership resolution.
- Resolve profile server-side.
- Verify active workspace membership server-side.
- Return safe workspace/membership summary only.

Do not expose direct permissions or role permissions yet.

## 20. Test strategy for Phase 11B

Phase 11B should plan tests in layers:

1. Missing Authorization header returns safe `401`.
2. Malformed Authorization header returns safe `401`.
3. Fake invalid token returns safe `401`.
4. Expired token fixture returns safe `401` if fixture strategy is approved.
5. Valid token tests only after a safe token fixture or manual token strategy is approved.
6. Profile missing behavior tested with mocked DB.
7. Workspace membership behavior tested with mocked DB.

Real token testing should require separate approval and must not print the token.

## 21. Security and secret-safety rules

Rules:

- Never print access tokens.
- Never print refresh tokens.
- Never print JWTs.
- Never print cookies.
- Never print service role key.
- Never print JWT secret.
- Never print DB URL.
- Never expose raw JWT claims unnecessarily.
- Never trust frontend session as business authority.
- Service role key remains backend-only.

## 22. Logging/redaction rules

Logging rules:

- Log auth failure category only, not token content.
- Do not log Authorization header.
- Do not log decoded token payload unless fully redacted and explicitly approved.
- Do not log env values.
- Do not log service role key or DB URL.

Safe log categories:

- missing_auth_header
- malformed_auth_header
- invalid_token
- expired_token
- missing_profile
- inactive_membership

## 23. Error response rules

Error responses should be safe and minimal:

- `401` for missing/invalid/expired token.
- `403` for authenticated user without required profile/workspace access.
- `400` for missing/invalid workspace header.
- No token content in response.
- No raw validation stack trace in response.
- No service or database details in response.

## 24. Risks/open questions

Risks:

- Using the wrong validation strategy for Supabase project configuration.
- Accidentally logging tokens or claims.
- Treating frontend session as backend authorization.
- Testing real tokens before redaction rules are implemented.
- Profile/workspace missing after successful login causing confusing UX.

Open questions:

- JWKS or JWT secret for local development?
- How should JWKS be cached if used?
- What exact claim should map to `user_profiles.auth_user_id`?
- Should missing profile return `403` or `404`?
- When should frontend token forwarding be wired into the dashboard client?

## 25. Recommended Phase 11B gate

Recommended next gate:

`Start Phase 11B Backend JWT validation implementation planning only.`

Phase 11B should inspect backend files and dependencies, choose JWKS vs JWT-secret implementation path, plan exact code changes, and define tests before implementation.
