---
mode: agent
description: Mesin vektorisasi invers open-source (terinspirasi metodologi Bayesian/Vector Magic, bukan klaim replika proprietary): klasifikasi input, inverse anti-aliasing, sub-pixel boundary fitting, pemisahan outline HSV, shape prior, Bezier node-minimal, dan human-pen-tool-logic (occlusion-first, extrema-only anchor, centerline stroke, clip-mask shading) untuk memperkuat vector-style-figcraft sebelum FigCraft. Mode logo-flat, character-outline, poster-hybrid, micro-detail; diffvg-refine opsional khusus CUDA>=12GB.
---

# inverse-vector-engine

Use the `inverse-vector-engine` skill in `skills/inverse-vector-engine/SKILL.md`.
Read its references before acting: `references/human_color_gradient_layer_logic.md`, `references/human_pen_tool_logic.md`, `references/layer_architecture.md`, `references/methodology.md`, `references/palette_gradient_cutline.md`, `references/vector_graph_methodology.md`.
Follow the core HumanFig rules: HSV outline separation, per-object
quantization, protected micro-paths, LOGO != TEXT, bounding-box lock,
8-slot semantic layers, and verify FigCraft MCP command IDs with
`list_commands` before any mutating command.
