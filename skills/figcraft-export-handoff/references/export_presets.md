# Export Presets FigCraft

Command terverifikasi 0.21.0 (`list_commands` filter export):
`file.export {ids?, format png|jpg|svg|pdf|webp|xml, scale?|size?,
path?, bleed? (PDF)}`, `file.exportLayers`, `file.exportSvg`,
`file.exportFramesPdf`, `export.add/update/remove`,
`motion.export`, `variable.export`. Tool MCP `export` setara
untuk layer terpilih. Cek ulang bila versi berubah.

## Social / digital marketing
- PNG @2x (scale 2) untuk ketajaman teks; JPG kualitas tinggi
  hanya bila ukuran file jadi masalah.
- Rasio + safe area dari figcraft-layout-engine; cek thumbnail
  64/32px (human-craft QA) sebelum kirim.

## Web / UI assets
- SVG ringkas teroptimasi svgo ringan (jangan hapus micro-path
  terproteksi/logo), ikon transparan `fill-rule="evenodd"`
  untuk lubang sejati, stroke grammar konsisten.
- PNG @2x/@3x untuk ilustrasi bitmap-berat/gradient kompleks.
- Token warna/spacing/radius diekspor menyertai aset
  (variable.export bila dipakai) — lihat dev handoff.

## Print / sticker / merch
- `*-editable.svg` live text + `*-outlined.svg` text-to-path
  (human_craft_qa.py --export-dual / inkscape / fontTools).
- Bleed 3mm dicatat/disiapkan, margin aman, `01-cutline`
  terpisah untuk die-cut (inverse-vector-engine --cutline).
- PDF siap cetak via file.export format pdf + bleed, atau PNG
  setara 300dpi pada ukuran cetak.
- Warna: catat profil; jangan klaim CMYK bila ekspor RGB.

## Penamaan
`<YYYY-MM-DD>_<brand>_<asset>_<rasio>_<vN>.<ext>`; versi naik
setiap revisi terkirim, file lama tidak ditimpa diam-diam
bila sudah dibagikan ke klien/dev.
