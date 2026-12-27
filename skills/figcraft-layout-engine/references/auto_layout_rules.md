# Auto-Layout Rules — figcraft-layout-engine

## Kapan wajib auto-layout

Header, footer, daftar info, pill/badge row, card, form, nav, grup
CTA, tumpukan judul-subjudul-isi. Koordinat manual hanya artwork
bebas/dekorasi komposisional di dalam frame pembungkus.

## Properti inti (node.set / layout.add, verifikasi list_commands)

`layout: vertical|horizontal|grid`, `gap`, `crossGap`,
`padding` (n atau [t,r,b,l]), `mainAlign: min|center|max|
spaceBetween|spaceAround|spaceEvenly`, `crossAlign: min|center|max|
baseline`, `wrap` untuk baris mengalir, `sizingH/sizingV:
hug|fill|fixed`. Anak auto-layout tidak diatur x/y (kecuali
`props.absolute` pengecualian sadar).

## Sizing decision

- Teks isi/kontainer yang harus merespons lebar: `fill` + wrap.
- Badge/button/pill/chip: `hug` (padding menentukan ukuran).
- Artboard/ikon/avatar/media rasio terkunci: `fixed`.
- Set width/height dulu, baru sizing mode; HUG/FILL setelah masuk
  parent auto-layout.

## Ritme spacing

Gap/padding dari skala 4/8/12/16/20/24/32/48/64. Satu frame satu
ritme dominan; jarak antar grup > jarak di dalam grup (proximity).
Padding pill horizontal ≥1.5× vertikal. Margin frame = safe area
preset, bukan angka acak per frame.

## Batch & urutan bangun

Wrapper frame (auto-layout) → anak dengan parent eksplisit, dalam
satu `batch` = satu undo step, rollback bila gagal. Catat ID hasil;
langkah berikutnya memakai ID literal itu. Mutasi dokumen sama
sekuensial, jangan paralel.

## Kegagalan umum

Node teks tanpa parent mendarat sejajar frame; sizing sebelum masuk
parent; teks fixed tanpa wrap overflow; gap acak 13/27px; header
koordinat manual runtuh saat teks berubah; absolute tanpa catatan
menabrak saat reflow. Semua ini temuan visual-critic Major.
