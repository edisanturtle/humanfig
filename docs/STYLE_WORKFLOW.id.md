# HumanFig — Alur Kerja Gaya End-to-End

[English](STYLE_WORKFLOW.md) · **Bahasa Indonesia**

## Arsitektur

```text
Fondasi brand & desain    : brand-kit-figcraft + figcraft-design-system
Layout & komposisi        : figcraft-layout-engine
Ekstraksi gaya            : poster-style-transfer / illustration-style-clone
Warna & gradasi           : color-gradient-precision (v1.1)
Engine vektor             : inverse-vector-engine (v2.3)
Pipeline vektor + QA      : vector-style-figcraft (v3.1, human-craft-and-qa)
Diagram                   : figcraft-diagram-board (mermaid_to_board)
Gerbang kualitas          : figcraft-visual-critic (loop screenshot, maks 3)
Produksi & handoff        : figcraft-export-handoff
```

## Alur kerja

1. **Brand dulu.** Muat `brand_spec.json` yang diminta secara eksplisit
   (`brand-kit-figcraft`), validasi, jangan campur brand dalam satu dokumen.
2. **Fondasi.** Audit dokumen FigCraft yang ada (`design_documents`,
   `inspect_document`, `component_mappings`) dan pakai ulang
   token/komponen sebelum membuat baru (`figcraft-design-system`).
3. **Layout.** Pilih preset kanvas dan safe area, bangun dengan
   auto-layout first (`hug`/`fill`/`fixed`), jaga hierarki 60–30–10
   (`figcraft-layout-engine`).
4. **Gaya.** Ekstrak grammar poster/ilustrasi dari referensi tanpa menyalin
   logo, karakter, atau copy terproteksi.
5. **Warna.** Sampling di Oklab/CIELAB dengan core-interior erosion,
   klasifikasikan peran warna, fit gradasi multi-stop, cek Delta E
   (`color-gradient-precision`).
6. **Vektorisasi.** Klasifikasikan input, pisahkan outline dengan HSV
   ketat, kuantisasi per objek, fit primitif/shared boundary, rekonstruksi
   gradasi, tambah cutline bila cetak (`inverse-vector-engine`).
7. **Rapikan layer.** Jalankan `organize_layers.py` ke hierarki 8 slot
   dengan ID semantik unik; verifikasi diff artwork ≈0%.
8. **QA craft.** Jalankan `human_craft_qa.py --export-dual`: optical
   alignment, tipografi, tier stroke, deteksi lubang palsu, sheet siluet
   dan thumbnail 64/32px, ekspor editable + outlined.
9. **Kritik visual.** Screenshot, kritik 6 dimensi dengan perbaikan eksak,
   verifikasi ulang; berhenti setelah 3 putaran dan laporkan trade-off
   (`figcraft-visual-critic`).
10. **Ekspor.** Social PNG @2x, web SVG/PNG, print editable vs outlined
    dengan bleed/cutline, token dev handoff, layer motion/game
    (`figcraft-export-handoff`). Diagram mengikuti aturan flowchart
    `figcraft-diagram-board`.

## Aturan inti

Outline HSV · kuantisasi per objek · micro-path terproteksi ·
LOGO ≠ TEXT · bounding-box lock · layer 8 slot (+ opsional
`09-global-lighting`) · verifikasi command ID MCP via `list_commands` ·
fallback CPU/Apple Silicon, CUDA opsional.
