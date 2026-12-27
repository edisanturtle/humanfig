---
name: figcraft-export-handoff
description: "Export + handoff FigCraft: preset social/web/print-sticker (editable vs outlined, bleed 3mm, cutline), penamaan file anti-bingung, dev handoff design_context+component_mappings token CSS/Tailwind reuse vs unmapped, motion/game layer prep transparan. Gunakan saat mengekspor aset final atau menyerahkan desain ke dev/editor/game."
version: "1.0.0"
---

# FigCraft Export & Handoff — final yang bisa dipakai orang lain

Pasangan: `brand-kit-figcraft`, `figcraft-design-system`,
`figcraft-visual-critic` (QA sebelum ekspor),
`vector-style-figcraft` human-craft dual export.
Preset: `references/export_presets.md`; dev/motion:
`references/dev_and_motion_handoff.md`.

## Aturan keras

1. **Command ID dicek, bukan ditebak.** Terverifikasi figcraft-cli
   0.21.0 via `list_commands`: `file.export` (png/jpg/svg/pdf/
   webp/xml, `scale`/`size`, `path`, PDF `bleed`),
   `file.exportLayers`, `file.exportSvg`, `file.exportFramesPdf`,
   `export.add/update/remove` (preset per layer),
   `motion.export`, `variable.export`. Versi lain: cek ulang
   `list_commands` filter `export` sebelum `run_command`.
   Tool MCP `export` juga tersedia (png/jpg/svg/webp/pdf).
2. **QA dulu:** visual-critic screenshot + human-craft QA lolos
   sebelum ekspor final. Ekspor bukan pengganti verifikasi.
3. **Penamaan:** `<YYYY-MM-DD>_<brand>_<asset>_<rasio>_<vN>.<ext>`
   mis. `2026-12-28_ignite_teaser-poster_4x5_v1.png`.
   Dilarang `export1`, `final_final`, `frame_copy`.
4. **Editable vs outlined** untuk print/sticker/logo: keduanya
   disimpan, outlined bebas font untuk cetak/klien, editable
   live text untuk revisi. Jangan kirim outlined sebagai satu-
   satunya arsip.
5. **Dev handoff dari bukti:** `design_context` +
   `component_mappings` dulu, baru tulis token/mapping.
   Komponen terpetakan = reuse, jangan rebuild; `unmapped` dan
   `unsupported/missing` dilaporkan apa adanya.
6. **Motion/game:** layer dipisah transparan ukuran artboard
   konsisten, penomoran urut z-order, posisi terkunci saat impor.
