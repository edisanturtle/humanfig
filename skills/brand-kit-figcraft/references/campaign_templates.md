# Campaign Template Kit (halaman 02-Templates)

Semua template: auto-layout, safe area `figcraft-layout-engine`,
token dari `figcraft-design-system`, logo+palet dari brand_spec
aktif. Nama `Template/<Jenis>/<Rasio>`, varian state secukupnya.

| Template | Ukuran | Struktur |
|---|---|---|
| Announcement Poster | 1080×1350 + 1080×1920 | logo kecil, headline raksasa, 1 aksen, footer info, CTA maks 1 |
| Educational Carousel | 1080×1350 | Cover (hook) → Content Slide → Comparison/Stats → CTA Slide; nomor slide + progress |
| Pitch Deck | 1920×1080 | Title → Problem/Solution → Feature Grid → Metrics → Closing |
| Social Banner/Thumbnail | 1920×1080 | subjek 1 fokus, teks ≤6 kata besar, kontras thumbnail 32px lolos |
| Sticker/Merch Sheet | bebas + cutline | artwork + `01-cutline` inverse-vector-engine, outlined untuk cetak |

Aturan:
- Reflow antar rasio mengikuti protokol layout-engine (ubah grid,
  bukan stretch/crop), safe area platform dihormati.
- Headline unik per aset; jangan template copy generik berulang.
- Foto/ilustrasi sesuai visual_style spec; aset vektor lewat
  vector-style-figcraft/inverse-vector-engine/color-gradient.
- Sebelum final: figcraft-visual-critic screenshot 6 dimensi.
- Ekspor + penamaan: figcraft-export-handoff.
