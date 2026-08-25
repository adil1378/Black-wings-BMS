# Phase 9D Next App Compile Input And Route Isolation Report

## 1. Phase title and purpose

Phase 9D focused app-level Next compile input inspection and route isolation diagnosis investigated whether the previous `/` timeout was caused by shared app-level Next.js inputs, auth pages, dashboard code, or local dev-server cold compilation behavior.

This was diagnostic only. No source code, package, environment, backend, SQL, Supabase, or database changes were made.

## 2. Files inspected

Inspected files:

- `apps/web/src/app/layout.tsx`
- `apps/web/src/app/globals.css`
- `apps/web/tailwind.config.ts`
- `apps/web/postcss.config.mjs`
- root `tailwind.config.*` files if present
- root `postcss.config.*` files if present
- `apps/web/src/app/login/page.tsx`
- `apps/web/src/app/signup/page.tsx`
- `apps/web/src/app/forgot-password/page.tsx`
- `apps/web/src/app/page.tsx`
- `apps/web/package.json`
- `apps/web/next.config.mjs`
- `apps/web/tsconfig.json`

## 3. layout.tsx finding

`apps/web/src/app/layout.tsx` is minimal.

It imports:

```tsx
import type { Metadata } from "next";
import "@/styles/globals.css";
```

It defines static metadata and renders:

```tsx
<html lang="en">
  <body>{children}</body>
</html>
```

Finding:

- No async work.
- No fetch calls.
- No browser-only code.
- No Supabase/auth imports.
- No app-level behavior that should hang rendering.

## 4. globals.css finding

`apps/web/src/app/globals.css` was not present.

The layout imports `@/styles/globals.css`, so the app-level global CSS lives outside `src/app`. That imported file was not included in the approved inspection list for this phase.

Finding:

- No issue was found in `apps/web/src/app/globals.css` because it does not exist.
- If future CSS-specific diagnosis is needed, inspect `apps/web/src/styles/globals.css` explicitly.

## 5. Tailwind config finding

`apps/web/tailwind.config.ts` exists and is narrowly scoped:

```ts
content: ["./src/**/*.{ts,tsx}"]
```

Finding:

- Tailwind is not scanning `node_modules`.
- Tailwind is not scanning the repo root, drive root, OneDrive source, cache folders, or generated dependency folders.
- No overly broad content path was found.

No root `tailwind.config.*` file was found.

## 6. PostCSS config finding

`apps/web/postcss.config.mjs` exists and uses standard plugins:

```js
plugins: {
  tailwindcss: {},
  autoprefixer: {}
}
```

Finding:

- No unusual PostCSS plugins were found.
- No custom plugin behavior was found that would explain a compile hang.

No root `postcss.config.*` file was found.

## 7. Auth route page findings

The auth pages are client components:

- `apps/web/src/app/login/page.tsx`
- `apps/web/src/app/signup/page.tsx`
- `apps/web/src/app/forgot-password/page.tsx`

Each starts with:

```tsx
"use client";
```

They use local React state and safe auth helpers. They do not perform auth calls during render. Auth actions run only on form submit.

Finding:

- No module-scope async work.
- No automatic Supabase network call during page render.
- No obvious browser/server boundary issue.
- Missing Supabase env values should produce safe configuration messaging through the auth helper.

## 8. Dashboard route finding

The dashboard route remains a client component with data loading inside `useEffect`.

Finding:

- No server-render fetch or module-scope await found.
- No direct Supabase import found.
- No obvious infinite loop found.
- Route isolation showed `/` returned successfully after auth routes warmed the dev server.

## 9. Frontend startup result

Frontend startup command:

```powershell
cmd.exe /c "set NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001&& npm.cmd --prefix apps/web run dev"
```

Working directory:

`C:\Users\Adil\projects\black-wings`

Captured logs showed Next.js started and reported ready:

```text
Next.js 14.2.35
- Local: http://localhost:3000
Starting...
Ready in 4.6s
```

A minor issue occurred in the diagnostic wrapper script while polling logs: PowerShell treated an inline `if(...)` expression as a command. This affected the `READY_DETECTED` helper flag, but it did not prevent route probes. The captured Next logs confirm the dev server reached ready state.

## 10. Route isolation result for /login

Route checked first:

- `http://127.0.0.1:3000/login`

Result:

- Status: `200`
- Response time: `12066 ms`
- Response length: `7759`

Captured logs:

```text
Compiling /login ...
Compiled /login in 11.5s (594 modules)
GET /login 200 in 11815ms
```

Finding:

- `/login` compiled successfully.
- First-route cold compile was slow but completed.

## 11. Route isolation result for /signup

Route checked:

- `http://127.0.0.1:3000/signup`

Result:

- Status: `200`
- Response time: `9893 ms`
- Response length: `8015`

Captured logs:

```text
Compiling /signup ...
Compiled /signup in 9.5s (600 modules)
GET /signup 200 in 9808ms
```

Finding:

- `/signup` compiled successfully.
- Cold compile for the second auth route was also slow but completed.

## 12. Route isolation result for /forgot-password

Route checked:

- `http://127.0.0.1:3000/forgot-password`

Result:

- Status: `200`
- Response time: `543 ms`
- Response length: `7378`

Captured logs:

```text
Compiled /forgot-password in 364ms (592 modules)
GET /forgot-password 200 in 466ms
```

Finding:

- `/forgot-password` compiled successfully.
- Once shared dependencies were warm, route compilation was fast.

## 13. Route isolation result for /

Route checked last:

- `http://127.0.0.1:3000/`

Result:

- Status: `200`
- Response time: `533 ms`
- Response length: `7936`

Captured logs:

```text
Compiled / in 365ms (604 modules)
GET / 200 in 447ms
```

Finding:

- Dashboard route `/` compiled and returned successfully.
- The previous `/` timeout did not reproduce when `/` was probed after auth routes warmed the dev server.

## 14. Exact terminal logs summary

Relevant logs:

```text
> @black-wings/web@0.1.0 dev
> next dev

Next.js 14.2.35
- Local: http://localhost:3000

Starting...
Ready in 4.6s
Compiling /login ...
Compiled /login in 11.5s (594 modules)
GET /login 200 in 11815ms
Compiling /signup ...
Compiled /signup in 9.5s (600 modules)
GET /signup 200 in 9808ms
Compiled /forgot-password in 364ms (592 modules)
GET /forgot-password 200 in 466ms
Compiled / in 365ms (604 modules)
GET / 200 in 447ms
```

No Next.js compile error appeared in stdout or stderr.

## 15. Most likely cause

Most likely cause of the earlier timeout:

- Next.js dev-server cold first-route compilation exceeded the earlier route probe timeout window.

The evidence points away from a persistent route-specific bug:

- `/login` compiled successfully.
- `/signup` compiled successfully.
- `/forgot-password` compiled successfully.
- `/` compiled successfully.
- No app-level config issue was found.
- Tailwind content paths are narrow.
- PostCSS config is standard.
- Layout is minimal.

The first two route compiles were slow, roughly 10-12 seconds each, which explains why a shorter or unlucky probe can appear as a hang during cold compile.

## 16. Recommended minimal fix plan

No source fix is recommended from this diagnosis.

Recommended next gate:

- Rerun Phase 9D local Auth UI visual verification with a longer warm-up window before browser/manual route checks.

Suggested verification approach:

1. Start frontend.
2. Wait until `Ready` appears.
3. Warm up `/login` once with a 45-60 second timeout.
4. Then manually verify `/`, `/login`, `/signup`, and `/forgot-password`.

No code changes are needed unless the timeout reproduces after a longer warm-up window.

## 17. Safety confirmation

Confirmed:

- No frontend source code was modified.
- No backend code was modified.
- No SQL migrations were modified.
- No packages were installed.
- No Supabase commands were run.
- No migrations were run.
- No seed data was added.
- No remote database was touched.
- No real env files were created.
- No secrets were used.
- No workspace selector was implemented.
- No business modules were implemented.
- No AI/RAG/memory/workflow/integration/billing/deployment UI was implemented.
- `node_modules` was not removed.
- `.next` was not removed in this step.
- The frontend process started for diagnosis was stopped.

## 18. Recommended next gate

Recommended next gate:

Phase 9D rerun Auth UI local visual verification with warm-up window only.
