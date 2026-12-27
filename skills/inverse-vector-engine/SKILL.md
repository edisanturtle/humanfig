---
name: inverse-vector-engine
description: "Mesin vektorisasi invers open-source (terinspirasi metodologi Bayesian/Vector Magic, bukan klaim replika proprietary): klasifikasi input, inverse anti-aliasing, sub-pixel boundary fitting, pemisahan outline HSV, shape prior, Bezier node-minimal, dan human-pen-tool-logic (occlusion-first, extrema-only anchor, centerline stroke, clip-mask shading) untuk memperkuat vector-style-figcraft sebelum FigCraft. Mode logo-flat, character-outline, poster-hybrid, micro-detail; diffvg-refine opsional khusus CUDA>=12GB."
version: "2.3.0"
---

# Inverse Vector Engine v2.3 — Vector Graph, Palette Lock, Gradient, Cutline, Semantic Layers & Human Pen Tool

Pendekatan open-source terdekat ke metodologi Bayesian image
vectorization (inverse anti-aliasing, sub-pixel boundary, shape
prior, minimal-node Bezier). **Bukan** replika engine proprietary
Vector Magic dan tidak mengklaim hasil identik; yang diimplementasikan
adalah pipeline yang benar-benar jalan: fallback CPU/macOS selalu
tersedia, mode penuh hanya bila GPU CUDA ≥12GB terdeteksi.

Pasangan `vector-style-figcraft` (pipeline solid/hybrid + FigCraft):
skill ini dipanggil untuk tahap penajaman kurva dan inversi
anti-aliasing sebelum layer dikirim ke FigCraft MCP.

## Anti-regresi wajib

- Dilarang menggambar ulang karakter organik secara buta
  (blind-coding `<path>` primitif menebak bentuk).
- Kuantisasi warna **per objek/per karakter**, dilarang hard
  quantization global 16–23 warna untuk satu poster/sheet penuh
  (menghilangkan bayangan, detail mikro, menggeser hue).
- Dilarang menghapus `<path>` mikro global; lindungi grup `text`,
  `brand_logo`, `ui_icons` (termasuk lubang putih ikon pin),
  `postcard`, detail wajah (`eyes`, `whiskers`, `highlights`).
- `LOGO ≠ TEXT`: wordmark/logo wajib path trace resolusi tinggi,
  dilarang diganti font sistem.
- Bounding-Box Lock: elemen rebuild dikunci tepat tengah
  `(x, y, width, height)` asli, font-weight dicocokkan
  (rounded-bold Fredoka/Nunito/Poppins bila aslinya tebal).
- Non-destruktif: backup `*.bak` sebelum menimpa file lama.

## 5 prinsip inti

### 1. Input Classification Gate

Klasifikasikan dulu, baru proses:

- `logo-flat` — warna datar tegas, sudut tajam, 2–8 warna.
- `character-outline` — chibi/kartun ber-outline + cel-shading.
- `poster-hybrid` — karakter + background + badge UI + teks.
- `micro-detail` — kartu pos/prangko/emblem kecil; trace terpisah
  resolusi tinggi, jangan dilebur ke trace global.

### 2. Inverse Anti-Aliasing & Sub-Pixel Edge Fitting

- Kurangi piksel transisi halo antara dua wilayah solid dengan
  color unmixing / median-bilateral edge-preserving sebelum tracing
  (jangan denoise agresif: detail kecil ikut hilang).
- Ekstrak batas sub-pixel: upscale 4× + interpolasi halus, atau
  marching-squares (`skimage.measure.find_contours` bila tersedia).
- Garis lurus → segmen/sudut tajam; lengkungan → Cubic Bezier
  node-minimal (Ramer–Douglas–Peucker + curve fitting, atau
  `potrace` opttolerance terukur; vtracer spline corner_threshold).
- Speckle diskala kuadrat upscale (speckle 1 native = 16 di 4×)
  agar path tidak meledak noise JPEG.

### 3. Smart HSV Outline & Shadow Separation

Mode `character-outline`: Layer Outline hanya piksel
`(V rendah) AND (S rendah)` — terukur `V<85` dan `S<100`, dengan
pengecualian hue navy 190–250 `S<130` bila outline asli navy
(sampel dulu, jangan tebak). Shadow berwarna tua (merah/biru/
cokelat) tetap 100% di Layer Fills. Morphological close ~1px
native, hapus dark solid blob lebar bukan garis, `turdsize`
potrace 8–15 (setara speckle binary di skala upscale).

### 4. Shape Prior & Minimal-Node Bezier Optimizer

Sudut runcing tetap runcing; garis hampir lurus dikunci lurus
(angle snapping); bentuk hampir bulat/elips/rounded-rect boleh
jadi primitif SVG/FigCraft bersih. Laporkan node+path sebelum vs
sesudah simplifikasi (svgo ringan saja; plugin berisiko seperti
mergePaths/collapseGroups dimatikan bila merusak grup terproteksi).

### 5. Differentiable Vector Refinement (opsional CUDA ≥12GB)

Bila `pydiffvg` + GPU CUDA ≥12GB tersedia dan diminta eksplisit:
mode `diffvg-refine` mengoptimasi control point Bezier + warna
solid dari SVG awal terhadap gambar target (loss L2/LPIPS ringan).
Di CPU/macOS Apple Silicon tanpa pydiffvg: otomatis Mode Ringan
(prinsip 1–4) tanpa error. LIVE (layer-wise) diperlakukan sama:
opsional, tidak pernah jadi syarat.

## Script

`scripts/subpixel_vectorize.py --input <gambar> --output <svg>
--mode logo-flat|character-outline|poster-hybrid [--preview <png>]`

Denoise edge-preserving, outline HSV / kuantisasi per objek,
tracing vtracer (potrace binary untuk outline bila tersedia),
simplifikasi, cetak path/node/KB/waktu. Hanya library yang ada;
fitur yang library-nya absen dilewati dengan catatan, bukan error.

## QA wajib

Side-by-side + overlay 50%, zoom 400% PNG minimal 2 area kritis
(wajah/mata/kumis, headband/sepatu, teks kecil/ikon), audit grup
terproteksi (huruf `I`, `'`, lubang putih pin), warna antar objek
tidak menular, laporkan `<path>`/`<text>`/KB. Detail di
`references/methodology.md`.

## v2 — Vector Graph & Whole-Shape Engine (5 pilar)

Upgrade geometri di atas prinsip v1 (anti-regresi tetap penuh).
Detail: `references/vector_graph_methodology.md`.
Script: `scripts/vector_graph_fit.py --input <svg> --output <svg>
--mode logo-flat|character-outline|poster-hybrid [--report <json>]`

1. **Shared-Boundary Vector Graph** — batas bersama dua region
   di-fit satu kali, dipakai ulang terbalik: anti-celah putih,
   anti-overlap. Region adjacency + junction-preserving contour
   (`skimage`+`shapely` bila ada); fallback stacked+underfill
   terkontrol di bawah outline bila topologi terlalu kompleks.
2. **Whole Shape Primitive Fitting** — uji IoU ≥0,96 sebelum path
   bebas: circle/ellipse/rect rx/polygon/line/arc jadi elemen
   primitif/native FigCraft; di bawah ambang path dipertahankan.
3. **Curve Fairing & Corner Modeling** — corner vs smooth joint
   dipisah ambang sudut/kelengkungan; G1/C1 di antara corner,
   anchor minimal, sudut runcing tidak ditumpulkan.
4. **Symmetry & Repeated Shapes** — skor IoU flip ≥0,92 kandidat
   simetri cermin (hanya ikon/logo/UI); bentuk berulang
   dikanonikkan satu fit + `<use>`/salinan transformasi.
5. **Noise vs Micro-Detail Gate** — buang hanya speckle kontras
   rendah terisolasi; micro-detail kontras tinggi (mata, kumis,
   apostrof, i/I, lubang pin) wajib dipertahankan.

Urutan final geometry polish: Vector Graph → Primitive Fitting →
Curve Fairing → Symmetry/Repeat → QA overlay/zoom → FigCraft MCP.

## v2.1 — Palette Lock, Gradient Reconstruction & Print Cutline

Script `scripts/palette_gradient_cutline.py` (detail:
`references/palette_gradient_cutline.md`), flag tambahan:
`--must-keep-colors "#hex,#hex"`, `--reconstruct-gradients`,
`--cutline --cutline-offset 24 --cutline-color "#FF00AA"`.

1. **Missing Color Injection** — warna aksen kecil kontras tinggi yang
   hilang/terserap background dipaksa masuk palet per objek (snap fill
   berjarak <=12 ke hex persis + kunci `<defs>`); tanpa daftar manual,
   deteksi otomatis area 0,05–2% saturasi tinggi yang hilang dari SVG.
2. **Gradient Reconstruction** — region banding hue sama dari raster asli
   digabung, sumbu PCA piksel, stop regresi persentil, jadi
   `<linearGradient>` asli (kasus bayangan kuning mailbox JoyCat);
   overlay opacity rendah agar label/detail tidak tertutup.
3. **Auto Die-Cut Cutline** — siluet luar tanpa background, close +
   shapely buffer offset + simplify, satu path tertutup mulus di
   `<g id="cutline">` siap cetak stiker/FigCraft.

## v2.2 — Semantic Layer Organizer (FigCraft-Ready)

Langkah **wajib terakhir** sebelum ekspor SVG / kirim ke FigCraft MCP:
`scripts/organize_layers.py --input <svg> --output <svg>
--mode poster|character-sheet|logo [--tree] [--check-diff <png>]`
(detail: `references/layer_architecture.md`).

Hierarki 8 slot bottom→top (lewati yang kosong): `01-cutline`,
`02-background`, `03-ground-shadows`, `04-artwork` (per
`char-01`/`obj-<nama>` dengan sub-layer `__base-fills`,
`__shadows`, `__highlights`, `__details`, `__outline`),
`05-geometric-ui`, `06-brand-logo`, `07-editable-text`,
`08-ui-icons`. Jangan campur text/geometric-ui/organic dalam satu
grup; grup campuran logo+teks direkursi agar teks tetap editable.

- ID kebab-case + `__`, unik 100%, tanpa ID generik
  (`path123`/`g1`/`layer-copy`); `<defs>` semantik
  (`grad-…`, `mask-…`, `clip-…`) + referensi `url(#…)` diperbarui.
- `data-layer-role`, `data-name`, `inkscape:label` identik ID agar
  panel layer FigCraft/Inkscape/Illustrator terbaca sama.
- Hapus grup kosong/wrapper/`transform="translate(0,0)"`; saat
  unwrap, atribut warisan (opacity/fill/stroke/transform/font)
  wajib dipropagasi ke anak.
- **Z-order visual tidak boleh berubah:** urutan paint asli
  dipertahankan di dalam slot; tone-split shadows/highlights hanya
  bila sumber sudah terpisah (stacked trace tidak dipecah paksa).
  Verifikasi `--check-diff` render sebelum/sesudah, target piksel
  artwork berubah ≈0% (cutline slot 01 adalah panduan
  non-printing, diff penuh dilaporkan terpisah).

## color-gradient-precision (hyper-real)
Untuk ilustrasi vektor hyper-realistis/rich-gradient, panggil
`color-gradient-precision` (palet Oklab/Delta E + multi-stop gradient
spec + QA error map) sebelum `organize_layers.py` dan pengiriman ke
FigCraft MCP.

## v2.3 — human-pen-tool-logic

Pola pikir desainer manusia saat tracing Pen Tool, bukan potongan
puzzle piksel. Detail: `references/human_pen_tool_logic.md`.
Audit mekanis: `scripts/human_pen_tool_check.py --input <svg>`.

1. **Occlusion-First** — objek belakang dibangun sebagai siluet
   utuh tertutup, objek depan ditumpuk di atasnya; digeser/dihapus
   di FigCraft tidak muncul lubang.
2. **Extrema-Only Anchor** — anchor hanya di titik ekstrem,
   inflection, dan corner; garis lurus 2 titik, kurva halus handle
   Bezier seimbang G1/C1, node minimal tanpa menumpulkan sudut.
3. **Semantic Stroke vs Fill** — garis tipis konsisten (kumis,
   lipatan, senyum, sketch lines) jadi open path `stroke`
   round cap/join via centerline tracing (skeletonize → polyline →
   simplifikasi extrema); `fill` hanya bidang solid/mass.
4. **Clip-Mask Shading** — dilarang potong shadow/highlight sejajar
   tepi luar; duplikasi base-shape jadi `<clipPath id="clip-<obj>">`,
   shading/gradient/highlight meluber di dalamnya, anti-sliver 100%.
5. **Part-by-Part Prioritization** — akurasi tertinggi siluet utama
   + ekspresi (mata/alis/mulut/arah pandang), noise minor
   disederhanakan, micro-detail terproteksi tetap utuh.

Urutan kerja per objek: siluet utuh (occlusion) → base fills →
clip-mask shading/gradient → details → centerline stroke →
outline HSV → QA zoom 400% → `organize_layers.py` terakhir.

## human-color-gradient-layer-logic (color-gradient-precision v1.1)

Pemilihan warna, gradasi, dan layering mengikuti intuisi desainer,
bukan hanya geometri. Detail:
`references/human_color_gradient_layer_logic.md` (kanonis di
`color-gradient-precision/references/`, salinan di skill ini agar
standalone terbaca di tiap harness).

- **Warna:** hue-shift shadow/highlight sesuai temperatur cahaya,
  hindari hitam/putih murni mentah kecuali eksplisit, hierarki
  60–30–10 (latar/shadow tenang, fokus jenuh), shared ambient tint
  satu scene — tetap diukur Oklab/CIELAB Delta E.
- **Gradasi:** satu key light global untuk base/cast/rim,
  anti-muddy midtone stop Oklab chroma naik, form shadow lembut
  vs cast/AO hard edge, rim/bounce overlay transparan ter-clip.
- **Layering:** grup anatomi (`cat/head`, `mailbox/body`) bukan
  warna; sub-layer baku `__base-fill` → `__base-gradient` →
  `__shadows` → `__highlights-rim` → `__details` → `__outline`
  di dalam 8-slot, mood di `09-global-lighting`, recolor via
  opacity/blend/defs terstruktur. `organize_layers.py` tetap
  langkah wajib terakhir, z-order/diff artwork ≈0%.
