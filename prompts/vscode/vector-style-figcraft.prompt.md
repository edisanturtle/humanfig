---
mode: agent
description: Ekstrak gaya visual referensi menjadi vector_style_spec.json, lalu rekonstruksi ilustrasi vektor asli yang bersih dan editable untuk SVG atau FigCraft. Gunakan untuk extract-vector-spec, solid-character-sheet, solid-poster-hybrid, figcraft-build, dan ai-vectorize (CUDA>=12GB); dilarang raster base64 dan menjiplak subjek/logo/copy referensi.
---

# vector-style-figcraft

Use the `vector-style-figcraft` skill in `skills/vector-style-figcraft/SKILL.md`.
Read its references before acting: `references/human_craft_and_qa.md`, `references/pipeline_v3.md`, `references/vector_qa_checklist.md`.
Follow the core HumanFig rules: HSV outline separation, per-object
quantization, protected micro-paths, LOGO != TEXT, bounding-box lock,
8-slot semantic layers, and verify FigCraft MCP command IDs with
`list_commands` before any mutating command.
