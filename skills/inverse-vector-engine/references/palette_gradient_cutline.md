# Palette Lock, Gradient Reconstruction & Print Cutline (v2.1)

Script: `scripts/palette_gradient_cutline.py --raster <asli> --svg <trace> --output <final>`
Flag: `--must-keep-colors "#hex,#hex"`, `--reconstruct-gradients`,
`--cutline --cutline-offset 24 --cutline-color "#FF00AA"|"#FFFFFF"`, `--report json`.

## 1. Missing Color Injection
- Warna aksen kecil kontras tinggi (highlight rambut, titik mata, rona pipi,
  putih bersih, emblem) mudah terserap background saat kuantisasi per objek.
- `--must-keep-colors` memaksa warna masuk palet: fill SVG berjarak warna
  <=12 di-snap ke hex persis (ambang kecil agar krem background tidak ikut
  jadi putih — pelajaran uji JoyCat), palet dikunci di `<defs>`.
- Tanpa daftar manual: deteksi otomatis warna raster area 0,05–2%,
  saturasi >0,55, hilang dari fill SVG (jarak >28), maks 6 warna.
- Kuantisasi tetap per objek/per karakter; dilarang global 16–23 warna.

## 2. Gradient Reconstruction
- Keluarga hue sama (>=3 warna banding, rentang lightness >=0,06 — kuning
  banding bervariasi di kanal min, bukan Value) area <16% kanvas agar
  banner/teks dominan tidak tertangkap.
- Mask piksel raster asli dekat warna keluarga; sumbu gradasi dari PCA
  posisi piksel; stop-color regresi persentil 5/50/95 sepanjang sumbu.
- Hasil `<linearGradient gradientUnits="userSpaceOnUse">` di `<defs>` +
  kontur region gabungan terisi gradasi opacity 0,18 (overlay halus di
  atas banding, tidak menutup label/detail). Laporkan type + stop HEX.
- Radial: pakai bila banding melingkar terdeteksi jelas; default linear.

## 3. Auto Die-Cut Cutline
- Siluet luar = piksel beda dari warna background sudut; morphological
  close 15px; kontur terbesar; `shapely buffer(offset, join_style=round)`
  + simplify 2px -> satu path tertutup mulus di `<g id="cutline">`.
- Offset 16–32px; stroke 2px warna cutline, atau `--cutline-color
  "#FFFFFF"` untuk filled white border stiker.
- Grup terproteksi tidak pernah dihapus script ini; hanya recolor snap
  dekat + layer tambahan (palette/gradient/cutline).
