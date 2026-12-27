# Vector Graph & Whole-Shape Methodology (v2)

Pendekatan geometri terbuka terinspirasi konsep Vectorizer.AI /
Vector Magic. Bukan replika proprietary; semua langkah bisa
dieksekusi CPU (numpy/scipy/cv2/skimage/shapely/svgpathtools/
potrace/vtracer/svgo), DiffVG/LIVE opsional CUDA ≥12GB.

## 1. Shared-Boundary Vector Graph

Dua bidang warna bertetangga berbagi satu sisi batas. Fit batas itu
**satu kali**, pakai ulang terbalik oleh region sebelahnya:
bebas celah putih (sliver) dan overlap kotor.

- Bangun region adjacency graph dari label map hasil kuantisasi
  per objek (`skimage.measure.label` + kontur marching-squares
  `find_contours` sub-pixel; `shapely` untuk validasi poligon,
  snap, dan union/intersection batas bersama).
- Junction (titik temu ≥3 region) dipertahankan sebagai node
  graph; edge antar-junction di-fit satu kurva Bezier.
- Fallback CPU ringan bila topologi terlalu kompleks:
  vtracer `hierarchical="stacked"` + underfill terkontrol fills
  sedikit melebar di bawah Layer Outline. Ini yang terbukti di
  pipeline 2-layer; jangan memaksakan graph penuh bila QA overlay
  menunjukkan sliver lebih buruk dari fallback.

## 2. Whole Shape & Primitive Fitting

Sebelum region disimpan sebagai path Bezier bebas, uji primitif
dengan toleransi ketat (IoU ≥0.96 / Hausdorff rendah):

| Bentuk | Uji | Output |
|---|---|---|
| Lingkaran | rasio area/bbox ≈ π/4, varians jari-jari <8%, w≈h | `<circle>` |
| Elips | sama, w≠h | `<ellipse>` |
| Persegi/rounded | area/bbox >0,965 (atau >0,90 + sudut ≤8) | `<rect rx>` |
| Poligon | RDP menyisakan 3–8 sudut | `<polygon>` |
| Garis | dimensi tipis ≤1,5px, panjang ≥4px | `<line>` |
| Busur elips | segmen kontur cocok busur jelas | perintah `A` |

Catat primitif terdeteksi di laporan agar FigCraft MCP membangun
native shape, bukan path. Konversi hanya bila skor ≥0,96;
di bawah itu path asli dipertahankan (anti-regresi siluet).

## 3. Curve Fairing & Explicit Corner Modeling

- Pisahkan corner (belokan sudut tajam, ambang ~35° dari lurus)
  vs smooth joint berdasarkan kelengkungan lokal.
- Di antara dua corner: fairing tangent-continuity G1/C1,
  anchor seminimal mungkin (RDP epsilon relatif ukuran bentuk,
  potrace `opttolerance`, vtracer `corner_threshold` terukur).
- Sudut runcing tidak boleh jadi tumpul; garis hampir lurus
  dikunci lurus (angle snapping).

## 4. Symmetry & Repeated Shapes Canonicalization

- Simetri cermin: skor IoU bentuk vs hasil flip (grid okupansi);
  kandidat ≥0,92 ditandai. Hanya ratakan/cerminkan bila ambang
  tinggi dan elemen memang ikon/logo/UI — karakter organik
  asimetris jangan dipaksa simetris.
- Repeated shapes: kelompokkan w/h/area serupa (kancing, mata,
  scallop tiket, ikon). Fit satu canonical, pakai ulang `<use>`
  atau salinan transformasi agar konsisten 100%.

## 5. Smart Noise vs Micro-Detail Gate

- Noise JPEG: acak, kontras rendah, terisolasi di bidang datar
  → boleh dibuang (speckle/turdsize terukur, diskala kuadrat
  upscale).
- Micro-detail: kontras tinggi terhadap sekitar (titik mata,
  kumis, apostrof, huruf i/I, lubang putih pin) → **wajib
  dipertahankan**. Dilarang hapus micro-path global; grup
  `text/brand_logo/ui_icons/postcard/eyes/whiskers/highlights`
  terproteksi di semua script.

## Aturan warisan (tidak berubah di v2)

Outline HSV `V` rendah AND `S` rendah (shadow berwarna tetap di
fills); kuantisasi per objek/per karakter, bukan global 16–23;
`LOGO ≠ TEXT`; Bounding-Box Lock; backup `.bak`; QA side-by-side
+ overlay 50% + zoom 400% PNG + laporan path/text/KB.
