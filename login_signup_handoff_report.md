# Black Wings Login & Signup UI Handoff Report

This report documents the visual designs, forms structures, client validations, Three.js backgrounds, and safe integration protocols for the redesigned **Login** and **Signup** pages of Black Wings.

---

## 📋 Route & File Index

| Page Name | Route | Source Code File Path |
| :--- | :--- | :--- |
| **Login Page** | `/login` | [page.tsx (login)](file:///c:/Users/Adil/projects/black-wings/apps/web/src/app/login/page.tsx) |
| **Signup Page** | `/signup` | [page.tsx (signup)](file:///c:/Users/Adil/projects/black-wings/apps/web/src/app/signup/page.tsx) |

---

## 🎨 Visual Theme & Backdrop Architecture

1. **Crimson radial spotlight**: Both pages share a fixed background gradient:
   `radial-gradient(circle at 50% 30%, #990024 0%, #1c0005 55%, #050001 100%)`
2. **Three.js background canvas**: Instantiates 24 slowly floating, glossy crimson polyhedrons (combining icosahedrons, octahedrons, and tetrahedrons) orbiting in a point-light/spotlight rig.
3. **Glassmorphism auth card**:
   * Centered alignment wrapper.
   * Styled card panel: `background: rgba(13, 17, 24, 0.45); border: 1px solid rgba(255, 255, 255, 0.08); backdrop-filter: blur(16px);`.
4. **Wing logo**: Dynamic float image display without any surrounding white background frame details.

---

## 📝 Form Structure & Client-Side Validations

### 1. Login Form Fields
* **Email Input**: Standard email verification constraints.
* **Password Input**: Custom wrapper containing a "Show/Hide" toggle to switch input types.
* **Remember Me Checkbox**: Client-side state hook (`rememberMe`).
* **Submit Action**: Submits credentials to `signInWithEmailPassword`.
* **Forgot Password Link**: Routes directly to `/forgot-password`.

### 2. Signup Form Fields
* **Full Name**: Standard input field. Validated client-side to ensure it is not empty. *Note: Omitted from the API client call to preserve the existing auth signature contract.*
* **Email Input**: Standard email verification.
* **Password Input**: Password verification. Contains "Show/Hide" toggle support.
* **Confirm Password**: Validated client-side:
  `if (password !== confirmPassword) { setResult({ ok: false, message: "Passwords do not match." }); return; }`
* **Terms & Conditions Acceptance**: Custom checkbox. Validated client-side to block submits if unchecked:
  `if (!acceptTerms) { setResult({ ok: false, message: "You must accept the terms and conditions." }); return; }`
* **Submit Action**: Submits values to `signUpWithEmailPassword`.

---

## 🧪 Development-Only Design Preview Console

To facilitate thorough design validation, a floating preview bar is rendered **only in local development environment** (`process.env.NODE_ENV === "development"`):
* **State Toggles (Login)**:
  * Simulated submits loading spinner (on the primary Sign In action button).
  * Simulated "Invalid Credentials" error alert block.
  * Simulated "Server Error (500)" database connection alert block.
* **State Toggles (Signup)**:
  * Simulated submits loading spinner.
  * Simulated "Validation Error" (e.g. weak password warning block).
  * Simulated "Duplicate Email" registered warning block.
  * Simulated "Registration Success / Email Verification sent" state (which renders a verified success overlay screen).

*Safety Rule: If the user types credentials and clicks the main submit button, it bypasses preview state values and runs the actual production API calls.*

---

## ⚙️ Performance & Three.js Cleanups

To guarantee no memory leaks or rendering errors occur during routing transitions:
1. **Unmount cleanup hook**:
   * Cancels the active rendering animation frame (`cancelAnimationFrame`).
   * Disposes of the active WebGL renderer instance (`renderer.dispose()`).
   * Disposes of all geometry segments and material layers (`geometries.forEach(g => g.dispose())`, `material.dispose()`).
   * Removes window resize and mouse movement event listeners.
2. **Motion Reduction**: Listens to the `(prefers-reduced-motion: reduce)` media query to freeze floating translations and drop particle count from 24 to 6.
3. **Retina Display Limiter**: Locks device rendering ratios at `Math.min(window.devicePixelRatio, 1.25)` to prevent GPU throttling on high-DPI screens.

---

## 🔒 Existing Auth Bindings Preserved (Unchanged)
The following helper routines, state checks, and redirect routines were kept **100% intact**:
* `signInWithEmailPassword` (Login submit controller).
* `signUpWithEmailPassword` (Signup register controller).
* `getCurrentSessionSummary` (Gate status verification).
* `getAuthConfigurationMessage` (Supabase connection parameters warning helper).
* Successful redirects (`router.replace("/")` and `/business-profile` navigation loops).
