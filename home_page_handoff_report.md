# Black Wings Public Home Page Handoff Report

This report provides the full technical specifications, visual structure, interactive behaviors, and integration guides for the **Black Wings Public Landing Home Page**. It serves as the official handoff document from **Antigravity** to **Codex** for integration.

---

## 📋 General Page Metadata
* **Page Name**: `PublicHomePage` (React component: [PublicHomePage.tsx](file:///c:/Users/Adil/projects/black-wings/apps/web/src/components/workflow/PublicHomePage.tsx))
* **Route**: `/` (mapped in root page loader: [page.tsx](file:///c:/Users/Adil/projects/black-wings/apps/web/src/app/page.tsx))
* **Purpose**: Serves as the landing page for logged-out users, presenting the value proposition of Black Wings, showcasing visual mockups of workspace modules, and driving signup conversions.

---

## 🎨 Page Structure & Layout Flow

### 1. Section Order (Top to Bottom)
1. **Sticky Header Navbar**: Branding, navigation links, login/get-started actions.
2. **Hero Section**: Primary headings, value proposition subtitles, action buttons, and social stats stack.
3. **Interactive Mock Dashboard (Control Center)**: A live-themed mockup of the logged-in user experience.
4. **Partners Scrolling Track**: An infinite horizontal scrolling marquee of brand logs.
5. **Features Grid Section**: 3 high-fidelity SVG graphic cards demonstrating core capabilities.
6. **Key Capabilities Timeline**: Multi-step workspace features list with conversion buttons.
7. **Tailored Needs Section (Services)**: Grid displaying operational modules.
8. **Operational Pricing Plans**: Clear plans breakdown with actions.
9. **Footer CTA Banner**: Conversion block.
10. **Footer Section**: Branding, site directories, and copyright.

---

## ⚙️ Visual Elements & Animation Specifications

### 2. Backdrop Layer & Three.js WebGL Scene
* **Opaque Backdrop Div**: `<div className="bg-gradient-backdrop"></div>` positioned fixed (`z-index: -10`) with `background: radial-gradient(circle at 10% 20%, #990024 0%, #3a000b 50%, #150004 100%)`.
* **WebGL Canvas**: `<canvas id="bg-canvas"></canvas>` positioned fixed (`z-index: -5`).
* **Meshes & Geometries**:
  * 35 primary molecules: randomized combination of `IcosahedronGeometry`, `OctahedronGeometry`, and `TetrahedronGeometry`.
  * 15 sparks: `SphereGeometry(0.06, 6, 6)`.
* **Materials**:
  * Primary: `MeshStandardMaterial` (`color: 0xcc0024` [glossy crimson], `roughness: 0.12`, `metalness: 0.85`, `side: DoubleSide`).
  * Sparks: `MeshBasicMaterial` (`color: 0xffffff`, `transparent: true`, `opacity: 0.95`).
* **Lighting Rig**:
  * `AmbientLight`: Burgundy fill light (`0x2d0006`, intensity `1.2`).
  * `DirectionalLight` (Spotlight): White specular light (`0xffffff`, intensity `6.0`) at `(-15, 12, 10)`.
  * `DirectionalLight` (Fill): Pink fill light (`0xff1a40`, intensity `3.5`) at `(15, -6, -5)`.
  * `DirectionalLight` (Rim): White rim light (`0xffffff`, intensity `1.5`) at `(0, -10, -8)`.
  * `PointLight` (Mouse Tracker): Dynamic light (`0xffffff`, intensity `5.0`, radius `20`) that updates to follow cursor coordinatesClient.

### 3. Scroll Lerp & Parallax Travel Math
* **Lerp Position Easing**: Scroll coordinates are eased in the render frame loop:
  `currentScrollY += (scrollY - currentScrollY) * 0.08`
* **Z-Axis Travel**: Molecules advance along the Z axis on scroll:
  `finalZ = mol.z + (currentScrollY * 0.012)`
* **Modulo Wrap**: Molecules wrap back to the background when passing the viewport camera:
  `wrappedZ = ((finalZ - minZ) % range) + minZ` (range = 30, minZ = -22).
* **DPI Cap**: Render ratio locked at `Math.min(window.devicePixelRatio, 1.25)`.
* **Listener**: Registered with `{ passive: true }`.

### 4. Chart.js Configurations
* **Line Chart (`#portfolioChart`)**: Configured with curved tension (`0.4`), zero-radius points, custom tooltips, and a linear gradient blue fill.
* **Doughnut Chart (`#repartitionChart`)**: Configured with a `75%` cutout and customized sidebar legend labels rendering.

---

## 🖼️ UI Design System & Component Guidelines

### 5. Color Palette & Typography
* **Primary Background**: Crimson radial gradient spotlight (`#990024` $\rightarrow$ `#3a000b` $\rightarrow$ `#150004`).
* **Secondary Card Backgrounds**: `rgba(13, 17, 24, 0.45)` (45% opaque dark slate).
* **Typography**: Clean sans-serif utilizing `Outfit` for display headings and `Inter` for layout bodies.
* **Accents**: Crimson red (`#cc0024`), Purple (`#8b5cf6`), Pink (`#ec4899`), Teal/Teal-Blue (`#06b6d4`), Green (`#10b981`).

### 6. Mockup Dashboard Layout (Control Center)
* Rendered inside `.dashboard-mockup` (650px fixed height, `overflow: hidden;`).
* **Sidebar**: Workspace links, upgrade badge, and Upgrade action button.
* **Main panel**: `.dashboard-main` has `overflow-y: hidden;` to disable internal scrolls and allow the window scroll to propagate smoothly.
* **Metric rows**: "Workspace Health" reads "Operational (100% Stable)".

### 7. Custom Feature Cards (Features Grid)
* **Card 1: Business Insights**: SVG dashboard widgets panel + purple bar-chart badge icon.
* **Card 2: Smart Automations**: SVG workflow node connection diagram with dotted animation routes + magenta lightning badge.
* **Card 3: Secure & Connected**: SVG lock shield hologram with surrounding orbiting database/user nodes + red shield badge.

---

## ⚡ Mock & Demo Interactions (Client-Only)

All actions inside the demo dashboard are local client-only mock transitions and **must not write to the backend database**.

### 8. Add Product Demo
* Clicking `+ Product` opens a form modal.
* Submitting appends the item to the React state array (`products`).
* The new row is flagged with `isNew: true` which renders a green-background flash (`animation: highlightRow 0.8s ease`).
* **Must not invoke POST APIs.**

### 9. Add Customer Demo
* Clicking `+ Customer` opens a customer form modal.
* Submitting appends the customer to the React state array (`customers`).
* **Must not invoke POST APIs.**

### 10. Ask AI Typing Simulation
* Preset prompts `[Low stock]`, `[Recent docs]`, and `[CRM status]` populate the console input.
* Clicking `Consult AI Brain` simulates a typing indicator and typewriter-streams responses (character interval: 25ms) detailing workspace diagnostics.
* **Must not query database vectors.**

---

## 🔗 Routing & Codex Integration Rules

### 11. Conversion Routing Mappings
The following actions must bypass mock states and route logged-out users to real authentication routes:
* **sticky header "Get Started" / "Login" buttons**:
  * Login $\rightarrow$ `/login`
  * Get Started $\rightarrow$ `/signup`
* **sidebar "Upgrade" button** $\rightarrow$ `/signup`
* **timeline "Sign Up" buttons** $\rightarrow$ `/signup`
* **pricing plan CTA buttons** $\rightarrow$ `/signup`
* **footer CTA get-started banner** $\rightarrow$ `/signup`

### 12. Authentication State Handling (page.tsx)
Codex must preserve the session loader gate:
* If a session check returns `authenticated === true`, the page must automatically redirect to the real `MainDashboard` shell.
* If `authenticated === false`, the page renders the static marketing `<PublicHomePage />` shell.

### 13. Safety & Lifecycle Cleanups
To prevent memory leaks during page transitions, the React cleanups must destroy:
* Chart.js instances (`chart1Ref.current.destroy()`, `chart2Ref.current.destroy()`).
* Three.js anim render loops (`cancelAnimationFrame(threeAnimationIdRef.current)`).
* Window scroll, resize, and mouse listeners (`window.removeEventListener`).
* Mesh geometries and material scopes (`geometries.forEach(g => g.dispose())`, `material.dispose()`).

---

## 📋 Manual QA Checklist for Codex

Before signing off on page integration, verify:
- [ ] No database migrations or env configurations were modified.
- [ ] Logged-in sessions correctly redirect to `/workspace` dashboard and bypass this page.
- [ ] Scroll animations on the background molecules are fluid (60fps) and do not lag.
- [ ] Mouse movements trigger specular point light reflections on the floating polyhedrons.
- [ ] Clicking mockup buttons (`+ Product`, `+ Customer`, console prompts) triggers only local state changes and does not execute API requests.
- [ ] Browser window scrolling propagates smoothly when scrolling directly over the mockup dashboard panel.
- [ ] Mobilized layout collapses the grid columns and navbar menu into the slide-out hamburger drawer correctly.
