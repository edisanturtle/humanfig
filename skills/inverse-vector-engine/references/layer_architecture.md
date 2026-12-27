# Layer Architecture v2.2 — Semantic Layer Organizer (FigCraft-Ready)

Langkah wajib terakhir pipeline vektor sebelum ekspor SVG / kirim ke
FigCraft MCP: `scripts/organize_layers.py`. Tujuannya layer tree rapi
dan mudah direvisi di panel FigCraft tanpa mengubah tampilan akhir.

## Hierarki 8 slot (bottom → top z-order)

Lewati slot yang kosong; jangan buat grup kosong.

1. `01-cutline` — die-cut/border stiker (flag `--cutline` v2.1).
   Layer panduan non-printing: di render ia berada di bawah
   background; tampilkan/sembunyikan dari panel layer saat perlu.
2. `02-background` — kanvas latar solid/tekstur belakang.
3. `03-ground-shadows` — bayangan lantai/kontak tanah.
4. `04-artwork` — ilustrasi organik per objek/karakter:
   `<g id="char-01">` / `<g id="obj-<nama>">` dengan sub-layer
   `__base-fills`, `__shadows`, `__highlights`, `__details`,
   `__outline` (hanya sub-layer yang memang ada isinya).
5. `05-geometric-ui` — primitif rebuild: rect/circle/line, badge,
   pil, bingkai tiket.
6. `06-brand-logo` — wordmark/logo path trace resolusi tinggi,
   terkunci terpisah dari teks (`LOGO ≠ TEXT`).
7. `07-editable-text` — `<text>` asli, isi/font bisa diubah langsung.
8. `08-ui-icons` — ikon tajam kecil: pin lokasi (termasuk lubang
   putihnya), kalender, garis pemisah.

Jangan pernah mencampur `<text>`, geometric-ui, dan organic artwork
dalam satu grup.

## Penamaan ID

- Kebab-case + `__` untuk sub-layer: `mailbox__base-fills`,
  `cat__outline`, `ticket__frame`, `text__headline`.
- Dilarang ID generik (`path123`, `g1`, `layer-copy`); ID unik 100%
  dalam satu file (diaudit script, gagal bila duplikat/generik).
- `<defs>` semantik: `grad-mailbox-yellow`, `mask-ticket-scallop`,
  `clip-postcard`; referensi `url(#...)` diperbarui otomatis.
- Setiap grup/elemen membawa `data-name` + `inkscape:label` identik
  dengan ID dan `data-layer-role`, agar terbaca sama di FigCraft,
  Inkscape, dan Illustrator.

## Pembersihan DOM

- Hapus grup kosong, single-child wrapper tak berguna, dan
  `transform="translate(0,0)"`/atribut kosong.
- Saat unwrap grup, atribut warisan (opacity, fill, stroke,
  transform, font) **wajib dipropagasi** ke anak — mengabaikannya
  mengubah visual (terbukti: overlay gradient opacity 0,18 dan
  stroke warisan detail pernah hilang, diff naik ke 4,9%).
- Warna identik dalam satu sub-layer berdekatan urutannya; merge
  path hanya bila terbukti tidak mengubah z-order.

## Aturan z-order (anti-regresi visual)

- Urutan paint asli dipertahankan di dalam tiap slot.
- Tone-split `__shadows`/`__highlights` hanya bila sumber sudah
  terpisah layer-nya (mis. fills/outline per karakter). Stacked
  trace (vtracer) tidak dipecah paksa per tone: itu mengacak
  z-order dan mengubah tampilan.
- Grup campuran logo+teks direkursi: logo ke `06-brand-logo`,
  teks tetap `07-editable-text`.
- Verifikasi wajib `--check-diff`: render sebelum vs sesudah.
  Target piksel berubah ≈0% untuk artwork; diff penuh dilaporkan
  terpisah (selisih wajar hanya stroke cutline non-printing di
  slot 01). Hasil uji: sheet chibi 0,000%, JoyCat artwork 0,000%.

## Pemanggilan

```bash
python3 scripts/organize_layers.py --input hasil.svg \
  --output hasil-layered.svg --mode poster|character-sheet|logo \
  --tree --check-diff hasil-layered.png
```

Klasifikasi dari tag `<text>`, ID/data-name eksisting, konteks grup
rebuild/banner, dan rect kanvas penuh sebagai background.
Anti-regresi lain tetap: outline HSV, kuantisasi per objek,
micro-path terproteksi tidak dihapus, Bounding-Box Lock.
