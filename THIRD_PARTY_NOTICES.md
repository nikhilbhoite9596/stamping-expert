# Third-Party Notices & Asset Provenance

Stamping Expert is licensed under the MIT License (see `LICENSE`). This document records external libraries, fonts, visual assets, and optional adapters used by this repository.

## External Libraries & Fonts
- **Lucide Icons (`0.460.0`)** — ISC License — https://github.com/lucide-icons/lucide
- **Inter Typeface** — SIL Open Font License 1.1 — https://github.com/rsms/inter
- **JetBrains Mono Typeface** — SIL Open Font License 1.1 — https://github.com/JetBrains/JetBrainsMono
- **Chart.js** — *Removed in V6.1* (all control charts, histograms, and operating-envelope plots render as zero-dependency native inline SVG).

## Optional Eval Adapter
- **Inspect AI (`UKGovernmentBEIS/inspect_ai`)** — MIT License — https://github.com/UKGovernmentBEIS/inspect_ai *(optional; `evals/inspect_ai_adapter.py` wraps the zero-dependency Python stdlib `evals/redteam_eval_suite.py` only when installed).*

## Visual & 3D Assets (`assets/`)
- `assets/hero_biw_cgi.jpg`
- `assets/press_cgi.jpg`
- `assets/vertical_layers_cgi.jpg`
- `assets/blanking_die_v6_2.glb` — Procedurally generated binary glTF 2.0 assembly produced by `cad/generate_blanking_die.py` (Python 3 stdlib, zero external dependencies).

All raster and 3D assets are illustrative synthetic concept/prototype visuals. They do **not** depict real plant equipment, authenticated production lines, or certified production tooling CAD.
