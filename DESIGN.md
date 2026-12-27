# DESIGN.md — Stamping Expert V5.7

Canonical design specification following a **subtractive, precision-instrument dark aesthetic** (inspired by `google-labs-code/design.md`, `google-gemini/demolab` research-visuals, `Anatomy`/`Inkworks` engineering-sheet clarity, and `transitions.dev` reduced-motion guards).

## 1. Visual Principles
- **Subtractive restraint:** Every border, surface step, and color must carry semantic or structural meaning. No decorative neon halos, heavy drop shadows, or redundant nested card chrome.
- **Single restrained accent:** `#38bdf8` cyan (`#0369a1` solid for interactive active states) handles focus, active selection, and primary action. Emerald, amber, and rose are reserved **strictly** for engineering gate states (`PASS`, `REVIEW_REQUIRED`, `CRITICAL_BLOCK`).
- **Numerics first:** All KPIs, tolerances, SPC limits, and parity deltas use `JetBrains Mono` with `tabular-nums`.
- **Fail-closed transparency:** Synthetic provenance, browser-demo scope, and reduced-motion state remain visibly legible at every viewport from `390×844` to `1920×1080`.

## 2. Color Tokens
| Token | Value | Role |
| :--- | :--- | :--- |
| `--surface-0` | `#06080d` | App void & inset instrument recesses |
| `--surface-1` | `#0b0f17` | Primary structural panels & inactive controls |
| `--surface-2` | `#101622` | KPI telemetry cards |
| `--surface-3` | `#161e2e` | Hover / elevated control states |
| `--border-subtle` | `rgba(226, 232, 240, 0.08)` | Secondary hairlines |
| `--border-default` | `rgba(226, 232, 240, 0.13)` | Primary panel borders |
| `--accent` | `#38bdf8` | Focus rings, selected DAG outlines, sliders |
| `--accent-solid` | `#0369a1` | Active tabs & mode pills (`5.93:1` WCAG AA with `#ffffff`) |

## 3. Typography
- **UI & Headings:** `Inter` (`-0.01em` tracking, crisp `system-ui` fallback)
- **Data, Metrics & Logs:** `JetBrains Mono` with `font-variant-numeric: tabular-nums`

## 4. Motion & Accessibility Floor
- **Easing:** `cubic-bezier(0.22, 1, 0.36, 1)` (`140ms` fast / `180ms` base)
- **WCAG 2.1 AA:** Verified `0` violations across all 5 workspace tabs via `@axe-core/playwright` (`wcag2a`, `wcag2aa`).
- **Responsive floor:** Zero horizontal overflow across `390×844`, `768×1024`, `1024×768`, `1440×900`, and `1920×1080`.
- **Reduced motion:** CSS `@media (prefers-reduced-motion: reduce)` + JS `applyReducedMotionState()` covering both initial load and mid-session OS preference changes.
