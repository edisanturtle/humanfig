# HumanFig — End-to-End Style Workflow

**English** · [Bahasa Indonesia](STYLE_WORKFLOW.id.md)

## Architecture

```text
Brand & design foundation : brand-kit-figcraft + figcraft-design-system
Layout & composition      : figcraft-layout-engine
Style extraction          : poster-style-transfer / illustration-style-clone
Color & gradient          : color-gradient-precision (v1.1)
Vector engine             : inverse-vector-engine (v2.3)
Vector pipeline + QA gate : vector-style-figcraft (v3.1, human-craft-and-qa)
Diagramming               : figcraft-diagram-board (mermaid_to_board)
Quality gate              : figcraft-visual-critic (screenshot loop, max 3)
Production & handoff      : figcraft-export-handoff
```

## Workflow

1. **Brand first.** Load the explicit `brand_spec.json`
   (`brand-kit-figcraft`), validate it, never mix brands in one document.
2. **Foundation.** Audit existing FigCraft documents
   (`design_documents`, `inspect_document`, `component_mappings`) and
   reuse tokens/components before creating new ones
   (`figcraft-design-system`).
3. **Layout.** Pick a canvas preset and safe area, build with auto-layout
   first (`hug`/`fill`/`fixed`), keep 60–30–10 hierarchy
   (`figcraft-layout-engine`).
4. **Style.** Extract poster/illustration grammar from references without
   copying protected logos, characters, or copy.
5. **Color.** Sample in Oklab/CIELAB with core-interior erosion, classify
   color roles, fit multi-stop gradients, check Delta E
   (`color-gradient-precision`).
6. **Vectorize.** Classify the input, separate outline by strict HSV,
   quantize per object, fit primitives/shared boundaries, reconstruct
   gradients, add cutline when printing (`inverse-vector-engine`).
7. **Organize.** Run `organize_layers.py` into the 8-slot hierarchy with
   unique semantic IDs; verify the artwork diff is ~0%.
8. **Craft QA.** Run `human_craft_qa.py --export-dual`: optical alignment,
   typography, stroke tiers, false-hole detection, silhouette and
   64/32px thumbnail sheet, editable + outlined export.
9. **Critique.** Screenshot, critique in 6 dimensions with exact fixes,
   re-verify; stop after 3 rounds and report trade-offs
   (`figcraft-visual-critic`).
10. **Export.** Social PNG @2x, web SVG/PNG, print editable vs outlined
    with bleed/cutline, dev handoff tokens, motion/game layers
    (`figcraft-export-handoff`). Diagrams go through
    `figcraft-diagram-board` flowchart rules.

## Core rules

HSV outline separation · per-object quantization · protected micro-paths ·
LOGO ≠ TEXT · bounding-box lock · 8-slot layers (+ optional
`09-global-lighting`) · verify MCP command IDs via `list_commands` ·
CPU/Apple Silicon fallbacks, CUDA optional.
