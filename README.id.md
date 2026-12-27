# HumanFig

[English](README.md) · **Bahasa Indonesia**

HumanFig adalah ekosistem skill agen modular untuk ilustrasi vektor
presisi, logika desainer manusia, dan pekerjaan desain FigCraft
end-to-end. Isinya menggabungkan inverse vectorization, ilmu warna dan
gradasi perseptual, layer semantik, design system, layout, kritik visual,
brand kit, export/handoff, dan diagram board.

> Realistis sejak awal: semua skrip jalan di CPU / Apple Silicon dengan
> fallback. Refinement CUDA ≥ 12 GB (DiffVG/LIVE) bersifat opsional,
> bukan keharusan. Tidak ada klaim mereplikasi engine proprietary.

## Daftar Skill

| Skill | Versi | Fungsi |
|---|---|---|
| `inverse-vector-engine` | 2.3.0 | Vector Graph, primitive fitting, palette lock, gradient reconstruction, cutline, layer semantik 8 slot, human pen-tool |
| `color-gradient-precision` | 1.1.0 | Oklab/CIELAB + Delta E, peran warna, gradasi multi-stop, logika warna/gradasi/layer manusiawi |
| `vector-style-figcraft` | 3.1.0 | Pipeline solid vector multi-stage + gerbang human craft & QA |
| `figcraft-design-system` | 1.0.0 | Token 3-tier, modes, typography/effect styles, komponen/varian |
| `figcraft-layout-engine` | 1.0.0 | Preset kanvas, safe area, auto-layout first, reflow multi-format |
| `figcraft-visual-critic` | 1.0.0 | Screenshot → kritik 6 dimensi → perbaikan eksak → verifikasi (maks 3 putaran) |
| `brand-kit-figcraft` | 1.0.0 | Brand spec multi-brand terisolasi, anti-kontaminasi, template kampanye |
| `figcraft-export-handoff` | 1.0.0 | Preset social/web/print, dev handoff, motion/game layer prep |
| `figcraft-diagram-board` | 1.0.0 | Flowchart FigCraft Board via `mermaid_to_board` |
| `poster-style-transfer` | 1.0.0 | Ekstraksi dan transfer grammar gaya poster |
| `illustration-style-clone` | 1.0.0 | Ekstraksi style spec ilustrasi |

## Aturan inti (anti-regresi)

1. Pemisahan outline wajib filter **HSV** ketat (Value rendah **dan**
   Saturation rendah) agar shadow berwarna tidak masuk layer outline.
2. Kuantisasi warna **per objek / per karakter**, bukan perataan global
   16–23 warna untuk satu poster/sheet penuh.
3. Dilarang menghapus micro-path secara global; grup terproteksi: `text`,
   `brand_logo`, `ui_icons`, `postcard`, detail wajah.
4. **LOGO ≠ TEXT** — logo adalah path trace resolusi tinggi; teks editable
   tetap teks hidup, terkunci bounding box.
5. Layer SVG akhir mengikuti **hierarki 8 slot**:
   `01-cutline` → `02-background` → `03-ground-shadows` → `04-artwork` →
   `05-geometric-ui` → `06-brand-logo` → `07-editable-text` →
   `08-ui-icons` (+ opsional `09-global-lighting`).
6. Verifikasi command ID FigCraft MCP lewat `list_commands` sebelum
   menjalankan command mutasi. Jangan menebak command ID.

## Alur end-to-end

```text
brand-kit-figcraft + figcraft-design-system
  → figcraft-layout-engine
  → poster-style-transfer / illustration-style-clone
  → color-gradient-precision → inverse-vector-engine → vector-style-figcraft
  → figcraft-diagram-board (bila butuh board)
  → figcraft-visual-critic (screenshot → kritik → perbaiki → verifikasi)
  → figcraft-export-handoff (social / web / print / dev / motion)
```

Panduan lengkap: [docs/STYLE_WORKFLOW.id.md](docs/STYLE_WORKFLOW.id.md).

## Instalasi

Salin folder skill ke direktori skill agenmu, misalnya:

```bash
cp -R skills/inverse-vector-engine ~/.claude/skills/
cp -R skills/inverse-vector-engine ~/.codex/skills/
cp -R skills/inverse-vector-engine .agents/skills/   # Antigravity / canonical
```

Prompt VS Code ada di [`prompts/vscode/`](prompts/vscode/).

## Skrip

| Skrip | Skill | Fungsi |
|---|---|---|
| `subpixel_vectorize.py` | inverse-vector-engine | Inverse anti-aliasing, outline HSV, tracing sub-pixel |
| `vector_graph_fit.py` | inverse-vector-engine | Primitive fitting, curve fairing, deteksi simetri/repeat |
| `palette_gradient_cutline.py` | inverse-vector-engine | Must-keep colors, gradient reconstruction, die-cut cutline |
| `organize_layers.py` | inverse-vector-engine | Organizer layer semantik 8 slot + cek diff |
| `human_pen_tool_check.py` | inverse-vector-engine | Audit open-stroke / clipPath / kepadatan anchor |
| `analyze_color_gradient.py` | color-gradient-precision | Palet Oklab, peran warna, fitting gradasi, Delta E map |
| `human_craft_qa.py` | vector-style-figcraft | QA optical/tipografi/stroke/lubang palsu, sheet siluet + thumbnail, dual export |
| `contrast_check.py` | figcraft-visual-critic | Rasio kontras WCAG 2.1 + saran warna lolos |
| `validate_brand_kit.py` | brand-kit-figcraft | Validasi brand spec (HEX, font, aturan logo, kontras) |

## Kebutuhan

- Python 3.10+; skrip mengutamakan `numpy` + `Pillow` dan memakai
  `scipy` / `opencv-python` / `scikit-image` / `shapely` /
  `svgpathtools` / `cairosvg` / `fontTools` bila tersedia, dengan
  fallback aman bila tidak.
- CLI opsional: `potrace`, `vtracer`, `svgo`, `tesseract`.
- FigCraft MCP untuk skill design-system, layout, critic, export, board.

## Struktur repo

```text
humanfig/
├── README.md / README.id.md
├── docs/STYLE_WORKFLOW.md / STYLE_WORKFLOW.id.md
├── skills/<nama-skill>/SKILL.md, references/, scripts/
└── prompts/vscode/<nama-skill>.prompt.md
```
