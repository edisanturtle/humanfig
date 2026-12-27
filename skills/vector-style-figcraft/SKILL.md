---
name: vector-style-figcraft
description: "Ekstrak gaya visual referensi menjadi vector_style_spec.json, lalu rekonstruksi ilustrasi vektor asli yang bersih dan editable untuk SVG atau FigCraft. Gunakan untuk extract-vector-spec, solid-character-sheet, solid-poster-hybrid, figcraft-build, dan ai-vectorize (CUDA>=12GB); dilarang raster base64 dan menjiplak subjek/logo/copy referensi."
version: "3.1.0"
---

# Vector Style FigCraft — gaya referensi menjadi vektor editable

## Tujuan

Mengekstrak **grammar gaya visual** dari gambar/folder referensi apa pun,
lalu merekonstruksinya sebagai **ilustrasi vektor asli** yang siap
diimpor dan diedit di FigCraft. Yang dipinjam adalah sistemnya:
stroke, fill, palet per peran, bahasa bentuk, shading, grid, dan
finishing. Subjek, karakter, logo, simbol khas, komposisi persis, dan
copy referensi wajib diganti dengan milik brand/tema target.

Skill ini pasangan `poster-style-transfer` (grammar poster: arketipe,
grid, tipografi, hero, relasi warna, bahasa grafis, finishing),
`svg-spot-illustration` (kontrak gaya, metafora, render-kritik), dan
`figcraft` (node vector, design-recreate, illustration, evolution-log).
Aturan keselarasan dari project IGNITE: ilustrasi harus berbahasa sama
dengan frame/sistem desainnya; uji berdampingan ilustrasi vs frame
sebelum produksi. Ilustrasi bagus yang bahasanya asing tetap gagal.


## v3 — Multi-Stage Solid Vector Pipeline (mengikat)

Detail: `references/pipeline_v3.md` (Stage A–F), gerbang QA:
`references/vector_qa_checklist.md`. Keduanya wajib dibaca sebelum
vektorisasi/duplikasi ilustrasi apa pun.

### Prinsip anti-regresi wajib
1. Dilarang menggambar ulang karakter organik secara buta (blind coding
   `<path>` primitif menebak bentuk).
2. Dilarang hard color quantization global (16–23 warna satu sheet/poster);
   kuantisasi wajib per objek/per karakter.
3. Dilarang menghapus `<path>` mikro global; lindungi `text`, `logo`,
   `ui_icons` (lubang putih pin), `postcard`, `stamp`, detail wajah
   (eyes/whiskers/highlights).
4. LOGO ≠ TEXT: wordmark/logo wajib path trace resolusi tinggi, dilarang
   diganti font sistem.
5. Bounding-Box Lock: rebuild teks/badge/shape dikunci tengah bbox asli
   (x,y,width,height), font-weight rounded-bold (Fredoka/Nunito/Poppins)
   bila aslinya tebal, lebar/tracking dicocokkan.
6. Non-destruktif: backup `*.bak` sebelum menimpa konfigurasi/file lama.

### Stage A–F ringkas
A Classification & BBox Lock (brand_logo/editable_text/geometric_ui/
organic_art) → B Text Removal & Inpainting (LaMa/IOPaint, fallback
cv2.inpaint) → C Per-Object Segmentation padding 30–40px (SAM 2/rembg/
grid) → D Per-Object 4× Upscale (realesrgan-x4plus-anime/waifu2x, fallback
Lanczos+sharpen) → E Dual-Engine: character sheet 2-layer (outline Potrace
solid di atas fills VTracer per karakter 8–12 warna) / poster hybrid
(OpenCV primitive rebuild + VTracer organic + svgo ringan + text bbox) →
F AI Vector Refiner opsional khusus CUDA ≥12GB (DiffVG/StarVector/OmniSVG),
non-CUDA lewati tanpa error. Jangan paksa download model berat.

### Mode v3
1. `extract-vector-spec` — vector_style_spec.json lengkap.
2. `solid-character-sheet` — Stage C→D→E 2-layer per karakter.
3. `solid-poster-hybrid` — Stage A→B→C→D→E poster/UI.
4. `figcraft-build` — layer bersih ke FigCraft MCP (fallback .svg).
5. `ai-vectorize` — Stage F CUDA ≥12GB saja.
Output `./output/vector/<nama-aset>.svg` grup FigCraft-ready
(`bg`, `char-N/fills`, `char-N/outline`, `organic_art`, `geometric_ui`,
`brand_logo`, `editable_text`). QA gate overlay+zoom 400% PNG wajib.

## Mode lama (alias, tetap berlaku bila relevan)

1. **`extract-vector-spec`** — analisis referensi, keluarkan
   `vector_style_spec.json` terstruktur. Jangan menggambar dulu bila
   user hanya minta spec/arsip gaya.
2. **`svg-generate`** — buat ilustrasi vektor baru sebagai file `.svg`
   bersih yang mengikuti `vector_style_spec.json`.
3. **`figcraft-build`** — bangun/susun layer vektor langsung di
   FigCraft melalui MCP bila aktif; fallback file `.svg` +
   `vector_style_spec.json` bila MCP tidak aktif/tidak terverifikasi.

Satu referensi utama menentukan gaya. Banyak referensi: tetapkan mana
yang mengontrol stroke, fill, palet, bentuk, dan finishing; jangan
merata-ratakan kontradiksi diam-diam. Folder arsip besar dipisah per
kategori/era yang relevan sebelum diekstrak.

## Parameter wajib `vector_style_spec.json`

Spec adalah kontrak terukur, bukan moodboard kata sifat. Ukur relatif
terhadap kanvas/viewBox; jangan mengarang nama font, artis, atau engine.

```json
{
  "meta": {
    "name": "nama-gaya",
    "source_scope": "referensi/kategori yang dianalisis",
    "target_brand": "brand target",
    "confidence": "observed|inference per bagian bila perlu"
  },
  "stroke_system": {
    "primary_width": 8,
    "secondary_width": 4,
    "detail_width": 2,
    "stroke_linecap": "round|square|butt",
    "stroke_linejoin": "round|bevel|miter",
    "width_behavior": "monoline|variable-width|tapered",
    "outline_rule": "semua bentuk besar ber-outline|tanpa outline|outline selektif"
  },
  "fill_system": {
    "type": "flat|linear-gradient|radial-gradient|duotone|halftone|pattern",
    "gradient_stops": [],
    "pattern": null,
    "texture": "none|grain|dot-grid|grid|halftone",
    "texture_opacity": 0.08
  },
  "color_palette": {
    "background": "#000000",
    "primary": "#000000",
    "secondary": "#000000",
    "accent": "#000000",
    "outline": "#000000",
    "shadow": "#000000",
    "highlight": "#FFFFFF",
    "area_ratio": {"background": 0.65, "primary": 0.2, "secondary": 0.1, "accent": 0.05}
  },
  "shape_language": {
    "corner_radius": 24,
    "geometry": "geometris|organik|campuran terkontrol",
    "proportion": "rasio subjek terhadap kanvas dan proporsi karakter/objek",
    "silhouette": "aturan siluet dan crop",
    "detail_density": "sparse|medium|dense"
  },
  "shading_layering": {
    "type": "none|hard-shadow|offset-drop-shadow|layered-clipping-mask|cel-2-tone|cel-3-tone",
    "shadow_offset": [12, 12],
    "light_direction": "kiri-atas|kanan-atas|frontal|none",
    "grounding": "bayangan kontak|garis tanah|melayang disengaja"
  },
  "viewbox_grid": {
    "view_box": "0 0 1080 1080",
    "canvas": [1080, 1080],
    "padding": 72,
    "safe_margin": 64,
    "grid": "keluarga grid dan ritme margin"
  },
  "hard_locks": [
    "aturan gaya yang wajib konsisten antar aset"
  ],
  "soft_locks": [
    "aturan yang boleh beradaptasi"
  ],
  "must_replace": [
    "subjek/logo/copy/simbol khas referensi yang tidak boleh ikut"
  ]
}
```

`hard_locks` berisi 5–8 aturan yang bila hilang membuat aset terasa
tak berhubungan: keluarga stroke, relasi palet, bahasa bentuk,
treatment fill, shading/grounding, rasio subjek, densitas detail, dan
finishing. Warna selalu HEX dan mengisi peran; warna di luar spec
adalah gagal lint kecuali spec diperbarui lebih dulu.

## Aturan keluaran SVG (wajib)

- SVG bersih dan mudah diedit. **Dilarang** menyematkan gambar raster
  base64 dan dilarang elemen `<image>` untuk subjek/ilustrasi.
- Pisahkan elemen ke grup semantik `<g id="...">`, minimal bila relevan:
  `bg`, `midground`, `subject_base`, `subject_detail`, `highlights`,
  `outline`. ID unik, nama layer menjelaskan bagian, bukan `path123`.
- Path rapi dan minim node berlebih: siluet terbaca tanpa warna/detail,
  anchor kubik seperlunya, tidak ada path duplikat/nyaris sama, tidak
  ada bentuk tersembunyi yang tidak membawa pesan.
- Seluruh warna memakai HEX persis dari `vector_style_spec.json`;
  gradient/duotone/halftone hanya bila spec memilihnya.
- Stroke mengikuti `stroke_system`: lebar bertingkat siluet > bagian >
  detail, linecap/linejoin konsisten, satu aturan tepi.
- `viewBox`, padding, dan safe margin konsisten satu seri. Uji ukuran
  pakai nyata dan thumbnail kecil; detail yang hilang di ukuran kecil
  dibuang, bukan diperkecil.
- Teks penting jangan diubah jadi outline tanpa alasan; bila teks masuk
  ilustrasi, jaga sebagai teks editable di FigCraft/SVG dan copy persis.

## Aturan FigCraft

- Cek status FigCraft MCP secara baca-saja sebelum memilih jalur.
  Jangan mengubah konfigurasi MCP tanpa izin user.
- Bila MCP aktif dan terverifikasi, bangun layer bertahap dalam satu
  sesi: `bg` → siluet utama → detail → bayangan → `outline`/highlight.
  Beri nama layer semantik, kelompokkan per bagian, render/screenshot
  untuk verifikasi visual, dan **minta konfirmasi user sebelum ekspor**
  final.
- Node vektor FigCraft terbukti dapat ditulis/dibangun sebagai path
  kubik editable; polygon lurus memakai tangent nol, bentuk tertutup
  memakai region non-zero, stroke mendukung cap/join/dash. Jangan
  mengklaim editable bila hasil akhirnya gambar raster.
- Bila MCP tidak aktif, simpan ke `./output/vector/<nama-aset>.svg`
  beserta `vector_style_spec.json` di folder output yang sama agar bisa
  langsung dibuka/diimpor ke FigCraft.
- Impor SVG bukan akhir pekerjaan: periksa layer hasil impor, nama,
  grup, warna, stroke, dan render berdampingan dengan frame target.

## Alur kerja

1. **Ekstrak**: baca referensi per kategori, ukur spec, tulis
   hard/soft/must-replace.
2. **Terjemahkan tema**: subjek/metafora orisinal, satu prop pahlawan,
   peran ilustrasi satu kalimat. Ilustrasi tanpa tugas adalah dekorasi.
3. **Siluet dulu**: bentuk hitam/primitif + path kubik sedikit anchor;
   harus terbaca tanpa detail.
4. **Warna + shading**: isi peran palet, shading sesuai spec, grounding
   jelas, tekstur satu lapis menyatu dengan frame.
5. **Render-kritik**: render ukuran penuh + thumbnail, lihat gambarnya,
   kritik terhadap spec dan keselarasan frame, perbaiki satu koreksi
   terarah, render ulang.
6. **Lint**: tidak ada `<image>`/base64, tidak ada warna luar spec, ID
   unik, grup semantik, viewBox konsisten, tidak ada logo/copy/subjek
   referensi yang selamat.
7. **Skor fidelity gaya**: stroke/bentuk 25, fill/palet 25,
   shading/layering 20, komposisi/grid 15, finishing/keselarasan frame
   15. Target ≥85/100; tolak bila bahasa bentuk atau palet <70.

## Contoh perintah uji

> Pakai `vector-style-figcraft` mode `extract-vector-spec` dari folder
> referensi ini, lalu mode `figcraft-build`: buat ilustrasi vektor
> orisinal bertema “tunas tumbuh dari retakan” yang selaras dengan
> frame IGNITE, bangun layer bertahap di FigCraft, render untuk saya
> lihat, dan jangan ekspor sebelum saya konfirmasi.

## Disiplin one-line dan SVG prosedural

- **Namespace ID unik**: beri prefix aset pada semua `id` grup, path,
  mask, gradient, dan pattern (mis. `tunas-ink`, `tunas-patch-sage`).
  Patch dan garis tidak boleh berbagi nama; suffix patch dengan peran
  warnanya. ID duplikat adalah gagal lint.
- **Palette lock ketat**: hanya HEX dalam `vector_style_spec.json`.
  Warna mask hitam/putih hanya di dalam `<mask>` dan tidak tampil.
  Gradient, opacity, abu, atau warna kedua hanya bila spec memilihnya.
- **Curve math**: bangun rute dari titik kontrol dan kurva kubik halus;
  sudut sendi memakai ketegangan lebih rendah daripada kurva bebas.
  Anggota tubuh adalah tube meruncing dari pangkal ke ujung, bukan dua
  garis sejajar kaku. Tangan punya lobus ibu jari/jari, bukan oval.
- **Knock-out masks**: bila garis melewati belakang lengan, prop, atau
  objek lain, sembunyikan bagian tersembunyi dengan mask siluet objek
  depan plus celah stroke secukupnya. Persilangan tak sengaja gagal QC.
- **Patch off-register** hanya untuk preset yang memilihnya: patch
  warna di bawah garis, offset kecil konsisten, tepi wobble terkendali,
  satu patch per bagian, seed berbeda tiap patch.
- **Grounding objek**: ukur titik terendah subjek; kaki/objek yang
  menapak duduk pada garis tanah/bayangan kontak, bukan melayang.
  Melayang hanya bila pose/metafora jelas airborne.
- Render-kritik berputaran: ukuran penuh, sheet berdampingan satu
  keluarga, zoom tangan/kepala/kaki/sambungan/persilangan, lalu lint
  ID + palet sebelum final.

## Preset bawaan

Preset adalah titik awal spec, bukan identitas yang disalin. Token
brand target tetap mengisi peran warna.

1. **`one-line-spot`** — satu garis kontinu seragam menggambar figur/
   subjek, patch flat offset di bawah garis, prop penama subjek,
   grounding squiggle/garis tanah, densitas sparse. Cocok spot
   editorial playful; jangan dipaksakan ke frame yang bahasanya flat
   geometris tanpa uji keselarasan.
2. **`linear-duotone-tech`** — latar near-black, node pill/rounded-rect
   stroke tipis fill opacity rendah, dua aksen duotone semantik,
   label mono uppercase, satu hero/glow maksimum, panah tipis dan
   dashed untuk feedback. Cocok diagram teknis, bukan ilustrasi naratif.
3. **`flat-brand-icon`** — grid ikon konsisten, siluet geometris
   bersih, stroke/fill satu keluarga, token brand per peran, uji
   16/24/48 dan satu warna. Cocok ikon/logo turunan dan spot minimal.
4. **`custom-from-reference`** — spec diekstrak penuh dari referensi
   terpilih; preset lain hanya pembanding, hard lock berasal dari
   pengukuran referensi dan token brand target.

## Animasi opsional

Animasi SMIL/CSS hanya bila user memintanya. Animasikan transform/
opacity grup semantik yang sudah ada, jaga ID unik, sediakan keadaan
statis yang tetap terbaca, hormati `prefers-reduced-motion` untuk CSS,
dan jangan mengorbankan editability/lint demi gerakan. Di FigCraft,
animasi dibangun sebagai motion/prototipe layer, bukan raster bergerak.

## Kurikulum training teknik vektor (evolusi 27 Des 2026, duplikasi JoyCat/Pinterest)

Training bertahap wajib sebelum duplikasi ilustrasi kompleks; tiap
tahap menghasilkan sheet visual + latihan SVG/FigCraft yang dilihat
dan diiterasi. Bukti: `~/workspace/ignite-branding/training-vektor/`
(6 sheet `tahap-N.jpg`, dokumen FigCraft 6 halaman, catatan per tahap).

1. **Bentuk dasar & konstruksi** — primitif lingkaran/kotak/segitiga/
   kapsul; boolean mental (potongan = bentuk sewarna latar di atasnya:
   bulan/donat/arch tanpa operasi boolean); proporsi diukur lingkaran
   panduan (kepala maskot 1 unit, badan ±1,3 unit); siluet hitam-dulu
   dan uji thumbnail 100/50/25/12% sebelum warna/detail.
2. **Pen tool & kurva** — tangent = arah + kecepatan kurva; handle
   panjang = perut gemuk, pendek = ujung runcing; tangent segaris =
   halus, patah = sudut disengaja; minim node (hati 10 anchor kubik
   mengalahkan 28 titik sampling); anggota tubuh/ekor = stroke tebal
   round-cap mengikuti kurva (tube), bukan dua garis sejajar.
3. **Warna & shading flat** — palet per peran, warna luar spec gagal
   lint; cel 2-tone = crescent bayangan mengikuti siluet; cel 3-tone
   objek = muka/sisi/bawah tiga nilai; hard shadow elips = grounding
   wajib; offset shadow = salinan siluet digeser ±26px pada kanvas
   1080; duotone dua keluarga hue + satu titik aksen.
4. **Karakter & maskot** — konstruksi panduan dulu (mata di garis
   tengah kepala, mulut 1/4 di bawahnya); pupil menempel tepi arah
   pandang, kelopak = garis; pose condong sumbu badan ~10°, kepala
   menoleh, satu kaki terangkat, paw menempel objek; paw = ujung tube
   + satu garis jari; kumis 3 garis tak simetris kaku; outline biner
   sesuai spec (poster flat anak: tanpa outline).
5. **Objek & scene** — objek 3D flat = muka + sisi offset + detail,
   tiga bidang nilai; kartu/prop miring adalah satu grup transform
   (isi ikut miring); skyline mini = rect bervariasi + jendela grid,
   detail berhenti di siluet terbaca; banner perangko = perforasi
   lingkaran sewarna latar berjarak tetap.
6. **Gaya & finishing** — grain satu lapis menimpa semua; satu pattern
   per desain; palette lock HEX spec; layer semantik
   bg→midground→subject_base→subject_detail→highlights→outline;
   lint (warna luar spec 0, ID duplikat 0, tanpa raster tempelan,
   viewBox konsisten, thumbnail terbaca) + fidelity rubric ≥85.

Aturan hasil training: duplikasi dimulai dari konstruksi primitif
subjek (bukan trace kontur), proporsi diukur relatif kanvas referensi,
sheet berdampingan asli vs hasil diiterasi minimal 2 putaran, dan
cacat visual sheet (overlap catatan, bayangan tanah tak sejajar kaki,
sudut panel runcing dari path blob) diperbaiki sebelum dinyatakan
selesai — sheet training sendiri tunduk pada gerbang anti-berantakan.

## Solid Hybrid Vector — 4 aturan wajib (evolusi 27 Des 2026, JoyCat)

Pipeline hybrid = vtracer area organik + rebuild native elemen tajam.
Kelemahan yang melahirkan aturan ini: wordmark `joycat` diganti
`<text>` font generik (identitas huruf hilang), tepi atas tiket
bergerigi menyisakan titik artefak, headline kurang tebal, dan
teks/pil di dalam tiket bergeser dari posisi asli. Ditambah pelajaran
detail hilang: kuantisasi warna / `filter_speckle` / denoise yang
terlalu agresif menghapus detail mikro (highlight poni, garis kedua
celana, skyline kartu pos, whisker) tanpa terlihat di sheet kecil —
audit diff wajib, bukan opsional.

### 1. LOGO ≠ TEXT

- Bedakan **teks biasa** (headline, subtitle, tanggal, kode booth —
  boleh rebuild `<text>` native) dari **logo/wordmark brand**
  (mis. `joycat` di atas poster dan label di mailbox).
- Logo/wordmark **dilarang** diganti elemen `<text>` dengan font
  generik, seberapa pun mirip font-nya. Bentuk huruf logo adalah
  identitas; font generik selalu mengubahnya.
- Wajib dipertahankan sebagai vector `<path>` dari trace resolusi
  tinggi: crop wilayah logo saja, upscale 3–4x, vtracer
  `colormode=color`, `hierarchical=stacked`, speckle kecil, lalu
  tempatkan kembali tepat di bounding box aslinya (aturan 2).
  Warna path dikunci ke warna logo terukur; latar crop dibuang
  (transparan) agar tidak ada kotak tempelan.
- Berlaku juga untuk simbol/ikon khas brand dan lettering
  hand-drawn yang menjadi identitas, bukan hanya wordmark.

### 2. Bounding-Box Lock & Font Matching

- Sebelum mengganti teks/shape/badge apa pun dengan elemen native
  (`<text>`, `<rect>`, `<circle>`, `<path>`), **catat dulu bounding
  box aslinya** (`x, y, width, height`) — diukur dari piksel gambar
  asli (segmentasi warna/teks), bukan ditebak dari render hasil.
- Posisikan elemen pengganti tepat di **tengah bounding box**
  tersebut (pusat horizontal + baseline/vertikal dihitung dari bbox),
  agar tidak melorot, bergeser, atau berubah skala diam-diam.
  `textLength` boleh dipakai mengunci lebar visual ke lebar bbox.
- Cocokkan **ketebalan huruf** (`font-weight` bold/extrabold/black
  bila aslinya tebal; stroke sewarna tipis boleh menambah bobot bila
  font terberat yang tersedia masih kurang tebal), ukuran visual
  (tinggi huruf, bukan hanya `font-size`), dan *tracking*
  sedekat mungkin dengan gambar asli.
- Catat tabel bbox lock (elemen → x,y,w,h → posisi pengganti) di
  script/laporan agar bisa diaudit ulang.

### 3. Clean Parametric Frame & Mask

- Frame tiket/badge bergerigi (*scalloped edge*/perforasi perangko)
  dibangun sebagai **satu `<mask>` atau satu `<path>` terhitung
  rapi**: busur setengah lingkaran parametrik berjarak tetap,
  jari-jari konsisten, arah busur masuk ke dalam frame, sudut
  tertutup bersih.
- **Dilarang** menumpuk lingkaran kecil secara kasar di sepanjang
  tepi (boolean tempelan) — hasilnya titik/celah artefak di tepi,
  terutama tepi atas yang paling terlihat.
- Uji tepi frame di zoom 200–300%: tidak ada titik, takik ganda,
  atau sisa warna latar di sepanjang gerigi sebelum dinyatakan
  selesai.

### 4. Overlay Diff QA Loop

- Setiap selesai merender SVG ke PNG, buat gambar uji **overlay
  50%** antara gambar asli dan hasil hybrid, ditambah
  *side-by-side* dan/atau *diff* (selisih absolut diperkuat).
  Sheet berdampingan saja tidak cukup — pergeseran kecil dan detail
  hilang tidak terlihat di sana.
- Periksa: (a) posisi teks & badge tidak bergeser dari bbox asli,
  (b) tidak ada titik/artefak di pinggir shape/frame, (c) logo
  identik bentuknya (path, bukan teks), (d) teks kecil & ikon tajam
  terbaca, (e) detail mikro tidak hilang oleh
  kuantisasi/speckle/denoise (zoom area detail: kartu pos, prangko,
  whisker, highlight, garis halus).
- **Perbaiki hanya layer yang meleset**, render ulang, overlay lagi.
  Ulangi sampai overlay bersih; baru simpan hasil akhir. Angka
  fidelitas tanpa overlay/diff yang dilihat adalah klaim kosong.

## Integrasi inverse-vector-engine

Untuk tahap peningkatan ketajaman kurva & anti-aliasing inversion
(classification gate, sub-pixel boundary fitting, HSV outline
separation, shape prior node-minimal), skill ini dapat memanggil
`inverse-vector-engine` (`scripts/subpixel_vectorize.py`) sebelum
mengirim layer bersih ke FigCraft MCP. Aturan anti-regresi skill ini
tetap berlaku penuh di sana.

## Final geometry polish — inverse-vector-engine v2

Tahap akhir sebelum FigCraft MCP: panggil `inverse-vector-engine`
v2 (Vector Graph & Whole-Shape) dengan urutan Shared-Boundary
Vector Graph → Whole Shape Primitive Fitting → Curve Fairing &
Corner Modeling → Symmetry/Repeated Shapes → Noise vs
Micro-Detail Gate → QA overlay/zoom → FigCraft. Anti-regresi
tetap: outline HSV, kuantisasi per objek, micro-path terproteksi,
LOGO ≠ TEXT, Bounding-Box Lock.

> `inverse-vector-engine` v2.1 menyediakan flag `--must-keep-colors`, `--reconstruct-gradients`, dan `--cutline` (palette lock, rekonstruksi gradasi anti-banding, die-cut cutline) untuk tahap final sebelum FigCraft.

> **Langkah wajib terakhir** sebelum ekspor `.svg` / pengiriman ke
> FigCraft MCP: jalankan `inverse-vector-engine` v2.2
> `scripts/organize_layers.py` (8-slot Semantic Layer Hierarchy
> `01-cutline` s/d `08-ui-icons`, ID kebab+`__` unik, `--tree
> --check-diff`) agar layer tree siap revisi di FigCraft tanpa
> mengubah z-order visual.

## color-gradient-precision (hyper-real)
Untuk ilustrasi vektor hyper-realistis/rich-gradient, panggil
`color-gradient-precision` (palet Oklab/Delta E + multi-stop gradient
spec + QA error map) sebelum `organize_layers.py` dan pengiriman ke
FigCraft MCP.


## v3.1 — human-craft-and-qa (gerbang QA akhir, mengikat)
Setelah `organize_layers.py` (8-slot) dan sebelum ekspor FigCraft
MCP/klien, wajib jalankan `scripts/human_craft_qa.py --export-dual`.
Detail 3 pilar: `references/human_craft_and_qa.md` — (1) optical
alignment & typography craft (centroid vs bbox, overshoot, tracking,
line-height, orphan, padding pil), (2) stroke grammar 3 tier
primary/secondary/background + true negative space evenodd anti
lubang palsu, (3) silhouette + thumbnail 64/32 QA sheet, hygiene,
dual export `<nama>-editable.svg` (teks live) dan
`<nama>-outlined.svg` (teks jadi path; inkscape bila ada, fallback
fontTools dengan font substitusi dicatat jujur). Lihat qa-sheet
sebelum mengklaim selesai; kandidat lubang palsu/optik ditinjau
manusia, micro-path terproteksi tidak dihapus otomatis.
