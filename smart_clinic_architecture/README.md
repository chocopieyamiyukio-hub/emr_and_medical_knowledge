# Smart Clinic EMR & Medical Knowledge Hub — Animated Architecture & Workflow Viewer

An interactive, enterprise-grade HTML5/SVG presentation viewer generated from `EMR and Medical Knowledge.drawio`, preserving all 15 original diagrams, entities, roles, sequence interactions, state transitions, and deployment components.

## Included Files
- `index.html` — Main application shell (Top Navigation, Categorized Sidebar, Overview Grid, SVG Viewer, Step-by-Step Explanation Panel).
- `styles.css` — Light SaaS design system with white diagram surfaces, dark navy typography, soft blue/teal accents, and responsive/presentation modes.
- `script.js` — Embedded diagram data from `EMR and Medical Knowledge.drawio` plus SVG rendering, pan/zoom, and step-by-step workflow animation engine.
- `smart_clinic_architecture.html` — Standalone single-file version combining HTML, CSS, and JS for instant offline opening.

## How to Run
1. **Direct Browser Open (Zero Setup):**
   Double-click `index.html` (or `smart_clinic_architecture.html`) to open directly in **Google Chrome** or **Microsoft Edge**. No local server or internet connection is required for diagram rendering.
2. **Keyboard Shortcuts (in Diagram Viewer):**
   - `Space` — Play / Pause / Resume workflow animation
   - `Right Arrow` / `Left Arrow` — Next / Previous step
   - `Esc` — Exit Presentation Mode

## External Dependencies (Optional Fonts Only)
- Google Fonts (`Inter` and `JetBrains Mono`) via `https://fonts.googleapis.com` with automatic system font fallbacks (`-apple-system`, `Segoe UI`, `Roboto`, `monospace`) when offline.
