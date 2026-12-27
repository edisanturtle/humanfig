# HumanFig

**English** · [Bahasa Indonesia](README.id.md)

HumanFig is a modular agent-skill ecosystem for precision vector
illustration, human designer logic, and end-to-end FigCraft design work.
It combines inverse vectorization, perceptual color and gradient science,
semantic layer organization, design systems, layout, visual critique,
brand kits, export/handoff, and diagram boards.

> Realistic by design: every script runs on CPU / Apple Silicon with
> fallbacks. CUDA ≥ 12 GB refinement (DiffVG/LIVE) is optional, never
> required. No proprietary engine is claimed to be replicated.

## Skills

| Skill | Version | Purpose |
|---|---|---|
| `inverse-vector-engine` | 2.3.0 | Vector Graph, primitive fitting, palette lock, gradient reconstruction, cutline, 8-slot semantic layers, human pen-tool logic |
| `color-gradient-precision` | 1.1.0 | Oklab/CIELAB + Delta E, color roles, multi-stop gradients, human color/gradient/layer logic |
| `vector-style-figcraft` | 3.1.0 | Multi-stage solid vector pipeline + human craft & QA gate |
| `figcraft-design-system` | 1.0.0 | 3-tier tokens, modes, typography/effect styles, components/variants |
| `figcraft-layout-engine` | 1.0.0 | Canvas presets, safe areas, auto-layout first, multi-format reflow |
| `figcraft-visual-critic` | 1.0.0 | Screenshot → 6-dimension critique → exact fix → verify (max 3 rounds) |
| `brand-kit-figcraft` | 1.0.0 | Isolated multi-brand specs, anti-contamination, campaign templates |
| `figcraft-export-handoff` | 1.0.0 | Social/web/print presets, dev handoff, motion/game layer prep |
| `figcraft-diagram-board` | 1.0.0 | FigCraft Board flowcharts via `mermaid_to_board` |
| `poster-style-transfer` | 1.0.0 | Poster style grammar extraction and transfer |
| `illustration-style-clone` | 1.0.0 | Illustration style spec extraction |

## Core rules (never regress)

1. Outline separation uses a strict **HSV** filter (low Value **and** low
   Saturation) so colored shadows never enter the outline layer.
2. Color quantization is **per object / per character**, never a global
   16–23 color flattening of a whole poster or sheet.
3. Never delete micro-paths globally; protected groups: `text`,
   `brand_logo`, `ui_icons`, `postcard`, face details.
4. **LOGO ≠ TEXT** — logos are high-resolution traced paths; editable text
   stays live text, locked by bounding box.
5. Final SVG layers follow the **8-slot hierarchy**:
   `01-cutline` → `02-background` → `03-ground-shadows` → `04-artwork` →
   `05-geometric-ui` → `06-brand-logo` → `07-editable-text` →
   `08-ui-icons` (+ optional `09-global-lighting`).
6. Verify FigCraft MCP command IDs with `list_commands` before running
   any mutating command. Never guess command IDs.

## End-to-end workflow

```text
brand-kit-figcraft + figcraft-design-system
  → figcraft-layout-engine
  → poster-style-transfer / illustration-style-clone
  → color-gradient-precision → inverse-vector-engine → vector-style-figcraft
  → figcraft-diagram-board (when a board is needed)
  → figcraft-visual-critic (screenshot → critique → fix → verify)
  → figcraft-export-handoff (social / web / print / dev / motion)
```

See [docs/STYLE_WORKFLOW.md](docs/STYLE_WORKFLOW.md) for the full guide.

## Install

Copy any skill folder into your agent's skills directory, for example:

```bash
cp -R skills/inverse-vector-engine ~/.claude/skills/
cp -R skills/inverse-vector-engine ~/.codex/skills/
cp -R skills/inverse-vector-engine .agents/skills/   # Antigravity / canonical
```

VS Code prompt files live in [`prompts/vscode/`](prompts/vscode/).

## Scripts

| Script | Skill | What it does |
|---|---|---|
| `subpixel_vectorize.py` | inverse-vector-engine | Inverse anti-aliasing, HSV outline, sub-pixel tracing |
| `vector_graph_fit.py` | inverse-vector-engine | Primitive fitting, curve fairing, symmetry/repeat detection |
| `palette_gradient_cutline.py` | inverse-vector-engine | Must-keep colors, gradient reconstruction, die-cut cutline |
| `organize_layers.py` | inverse-vector-engine | 8-slot semantic layer organizer with diff check |
| `human_pen_tool_check.py` | inverse-vector-engine | Open-stroke / clipPath / anchor-density audit |
| `analyze_color_gradient.py` | color-gradient-precision | Oklab palette, color roles, gradient fitting, Delta E map |
| `human_craft_qa.py` | vector-style-figcraft | Optical/typography/stroke/false-hole QA, silhouette + thumbnail sheet, dual export |
| `contrast_check.py` | figcraft-visual-critic | WCAG 2.1 contrast ratio + passing-color suggestion |
| `validate_brand_kit.py` | brand-kit-figcraft | Brand spec validation (HEX, fonts, logo rules, contrast) |

## Requirements

- Python 3.10+; scripts prefer `numpy` + `Pillow` and use
  `scipy` / `opencv-python` / `scikit-image` / `shapely` /
  `svgpathtools` / `cairosvg` / `fontTools` when available, with safe
  fallbacks when they are not.
- Optional CLI tools: `potrace`, `vtracer`, `svgo`, `tesseract`.
- FigCraft MCP for design-system, layout, critic, export, and board skills.

## Repository layout

```text
humanfig/
├── README.md / README.id.md
├── docs/STYLE_WORKFLOW.md / STYLE_WORKFLOW.id.md
├── skills/<skill-name>/SKILL.md, references/, scripts/
└── prompts/vscode/<skill-name>.prompt.md
```
