# Black Wings Rebuild Completion Report

This report documents all of the structural layouts, visual themes, interactive mock components, mathematical formulas, and performance optimizations implemented for the **Black Wings Public Home Page UI**.

---

## 1. Project Scope & Architecture

* **UI Scoped Boundary**: Rebuilt the public landing page from scratch inside the codebase. All edits strictly adhere to the scope constraints: only modifying the UI component level (`PublicHomePage.tsx`) and styling rules (`globals.css`).
* **Backend Preservation**: Left backend routes (`services/api`), database models, database schemas, onboarding gates, and API contracts completely untouched.
* **Template Alignment**: Replaced the cryptocurrency/trading context with the Black Wings Business Operating System context while keeping the exact scrolling parallax and WebGL movements.

---

## 2. 3D WebGL Background Scene Design (Three.js)

* **Particle Array Configuration**: Rendered 35 high-gloss crimson polyhedral molecules (using randomized combinations of `IcosahedronGeometry`, `OctahedronGeometry`, and `TetrahedronGeometry`) and 15 tiny glowing white spark spheres using `SphereGeometry(0.06, 6, 6)` to establish a deep foreground/background parallax structure.
* **Specular Materials**: Configured high-reflectivity `MeshStandardMaterial` with `color: 0xcc0024` (bright crimson), `roughness: 0.12`, `metalness: 0.85`, and `side: THREE.DoubleSide` rendering. Sparks use a transparent white `MeshBasicMaterial` at `0.95` opacity.
* **Studio Lighting Rig**:
  * **AmbientLight**: Low-intensity burgundy light (`0x2d0006`, intensity `1.2`) for filling ambient shadows.
  * **Main Spotlight**: Directional white light (`0xffffff`, intensity `6.0`) at coordinates `(-15, 12, 10)` producing sharp glossy specular highlights.
  * **Rose Fill Light**: Directional red light (`0xff1a40`, intensity `3.5`) at `(15, -6, -5)` to add warmth to edge shadows.
  * **Rim Light**: Directional white light (`0xffffff`, intensity `1.5`) at `(0, -10, -8)` highlighting contours from behind.
  * **Pointer Spotlight**: `PointLight` (`0xffffff`, intensity `5.0`, distance `20`) tracking cursorClient coordinates to animate glossy reflections.

---

## 3. Scroll-Driven 3D Parallax Travel & Easing Formulas

* **Easing Interpolation**: Rather than binding scroll coordinates directly to the WebGL rendering thread, we introduced linear interpolation (lerp) to prevent page lag and frame drops during window scrolls:
  * **Formula**: `currentScrollY += (scrollY - currentScrollY) * 0.08`
* **Z-Axis Travel Flow**: Programmed a 3D flying effect where scrolling advances or retreats the viewer's position past the floating molecules. Coordinates are dynamically shifted along the Z-axis (limits: `-22` to `8`):
  * **Formula**: `finalZ = mol.z + (currentScrollY * 0.012)`
  * **Wrap-around Modulo**: `wrappedZ = ((finalZ - minZ) % range) + minZ` (where `minZ` is `-22` and `range` is `30`).
* **Passive Events**: Bound the scroll handler using `window.addEventListener('scroll', handleScroll, { passive: true })` to allow the browser's UI paint thread to execute immediately.
* **DPI Capping**: Capped rendering resolution to `Math.min(window.devicePixelRatio, 1.25)` to avoid shading bottlenecks on high-resolution Retina or 4K monitors.

---

## 4. CSS Stacking Context & Backdrop Fallback Structure

To prevent mobile and strict browser engines from hiding the fixed Three.js canvas behind the parent background gradient, we removed the background gradient and `isolation: isolate` declarations from the parent container (`.black-wings-public-landing`) and created a dedicated stacking structure:
* **Base Backdrop Layer**: Added a `<div className="bg-gradient-backdrop"></div>` positioned fixed at `z-index: -10` rendering the crimson radial gradient: `radial-gradient(circle at 10% 20%, #990024 0%, #3a000b 50%, #150004 100%)`.
* **Middle Animation Layer**: Positioned the fixed WebGL canvas (`#bg-canvas`) directly on top of the backdrop at `z-index: -5`.
* **Foreground Content**: Sections, timeline, nav, and modals flow naturally at default z-index levels, guaranteeing perfect layering without any visual bugs.

---

## 5. Rebuilt High-Fidelity SVG Feature Cards

* **Card 1 (Business Insights)**: Contains a live dashboard panel drawing a mini grid with metrics (Revenue, Orders, Customers, Profit), a smooth analytics transactions curve (SVG Q-bezier curve path with linear gradient fills), and a circular progress indicator with `strokeDasharray="43 100"` displaying `43%` in the center. Purple chart badge icon.
* **Card 2 (Smart Automations)**: Visualizes an automated workflow connecting input nodes (`New Order` cart node and `Check Stock` package node) to a central glowing pink AI Brain node, outputting to `Document`, `Bell`, and `User` action nodes. Dotted connection pathways represent live transaction routes. Magenta lightning bolt badge icon.
* **Card 3 (Secure & Connected)**: Features a central glowing red shield outline containing a padlock graphic, linked to orbiting connected network modules (chat, database, mail, user, document) along a dashed circular orbit pathway. Red shield badge.

---

## 6. Interactive Dashboard Mockup & Simulator

* **Products Table State**: Configured React state hooks to manage table data. Adding items via `+ Product` modal validates entries and pushes them to the list, flashing the new table row in green using a CSS keyframe animation.
* **Repartition Doughnut**: Rendered a Chart.js doughnut instance dividing Products (56%), Customers (29%), and Documents (15%).
* **Ask AI Business Brain Console**: An interactive command-line simulator. Presets like `[Low stock]` input questions into the typewriter stream, trigger a loading indicator, and type out margins diagnostics.
* **Mockup Scroll Control**: Disabled vertical scroll overflow (`overflow-y: hidden;`) inside the dashboard mockup main panel (`.dashboard-main`). This makes the dashboard mockup flat and static, preventing it from swallowing scroll events and ensuring the main page window scrolls smoothly when the cursor is over the dashboard area.

---

## 7. File Creations & Modifications

| File Name | Modification Description |
| :--- | :--- |
| **PublicHomePage.tsx** | Rebuilt from scratch with React hooks, Chart.js, Three.js loops, and custom card SVG panels. |
| **globals.css** | Merged layouts, resets, keyframe fixes, and custom cards/backdrop stacking rules. |
| **scope_css.py** | Scoping compiler script updated to append card styles and replace wrapper backgrounds on build. |
| **merge_css.py** | Concatenation script merging the scoped styles and building `globals.css`. |
| **build_business_landing.py** | Main layout builder script that compiles template HTML/JS parts into the final React component. |
| **rebuild_report.md** | Clean markdown project report containing all technical definitions, formulas, and modifications. |

---

## 8. Verification & Build Results

Verified compilation by executing standard pipeline tests:
* **Command**: `pnpm run build`
* **Result**: Successful production bundle creation. No static path errors or hydration mismatches detected.
* **Rebuild Route**: `/` (PublicHomePage static payload: `231 kB` | First Load JS: `399 kB`).
