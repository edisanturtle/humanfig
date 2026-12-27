# Human Pen Tool Logic — inverse-vector-engine v2.3

Modul pola pikir desainer manusia saat tracing dengan Pen Tool.
Tujuannya hasil vektor yang terasa *disengaja* dan mudah direvisi di
FigCraft, bukan potongan puzzle piksel hasil auto-trace mentah.
Modul ini melengkapi (tidak menggantikan) Vector Graph, Primitive
Fitting, Curve Fairing, Palette Lock, Gradient Reconstruction,
Cutline, dan 8-Slot Semantic Layer Hierarchy v2–v2.2.

Anti-regresi tetap berlaku penuh: filter outline HSV (V rendah AND
S rendah), kuantisasi per objek/per karakter (bukan global 16–23
warna), larangan hapus micro-path terproteksi (`text`,
`brand_logo`, `ui_icons`, `postcard`, detail wajah), `LOGO ≠ TEXT`,
Bounding-Box Lock, backup `*.bak` sebelum menimpa.

## 1. Occlusion-First (Bentuk Utuh di Balik Objek)

- Bangun objek belakang sebagai **siluet utuh yang tertutup**
  terlebih dahulu, bukan terpotong mengikuti tepi objek depan.
  Contoh: badan utuh di bawah lengan/kerah, mailbox utuh di bawah
  kucing, popsicle utuh di bawah blueberry depan, kartu sketch utuh
  di bawah blueberry yang overlap.
- Objek depan (lengan, aksesori, kerah, tangan, badge) ditumpuk di
  layer atasnya dalam slot `04-artwork` per objek/karakter.
- Alasan revisi: saat objek depan digeser/dihapus di FigCraft,
  tidak muncul lubang/transparan di objek belakang.
- Bagian tersembunyi boleh diaproksimasi mulus mengikuti anatomi/
  geometri objek (bukan ditebak liar): lanjutkan kurva siluet yang
  terlihat dengan tangen konsisten. Tandai di laporan bila aproksimasi
  besar.
- Pengecualian: elemen yang memang knock-out/transparan di sumber
  (lubang pin, celah antar huruf logo) tetap knock-out.

## 2. Extrema-Only Anchor Placement (Prinsip Pen Tool)

- Anchor point hanya di:
  - **titik ekstrem** (puncak atas/bawah/kiri/kanan kurva),
  - **titik belok (inflection)** tempat kelengkungan berganti tanda,
  - **sudut tajam (corner)** yang memang disengaja.
- Dilarang menumpuk node rapat di sepanjang kurva halus; node rapat
  adalah tanda auto-trace piksel, bukan pen tool manusia.
- Garis lurus cukup 2 titik. Lengkungan mulus: handle Bezier
  seimbang, kontinuitas G1/C1 di smooth joint, handle searah tangen
  dan panjang sebanding segmen tetangga.
- Simplifikasi terukur: RDP/curve-fitting dengan toleransi yang
  menjaga siluet (cek overlay + Hausdorff/IoU sebelum-sesudah),
  laporkan node sebelum vs sesudah. Sudut runcing tidak ditumpulkan
  demi mengurangi node.
- Heuristik QA: bila satu kurva halus punya anchor berjarak sangat
  rapat tanpa ekstrem/infleksi/corner di antaranya, fit ulang.

## 3. Semantic Stroke vs Fill (Centerline Tracing)

- Garis tipis konsisten adalah **garis**, bukan bidang: kumis,
  lipatan baju, garis senyum, alis tipis, sketch lines, garis
  hatching, kabel/tali tipis.
- Wajib diubah menjadi **open path dengan `stroke`**:
  `fill="none"`, `stroke-linecap="round"`,
  `stroke-linejoin="round"`, `stroke-width` terukur dari sumber
  (median ketebalan garis), warna stroke dari sampel core garis.
- Teknik: threshold/mask garis → thinning/skeletonize
  (`skimage.morphology.skeletonize` bila ada) → ekstrak polyline
  centerline → simplifikasi extrema-only (aturan 2) → fit Bezier
  halus. Jangan upscale NEAREST sebelum thinning (tangga piksel
  jadi garis raster); blur ringan + upscale Lanczos dulu.
- `fill` tertutup hanya untuk bidang warna solid/mass (base fills,
  shadow bidang, highlight bidang, outline solid hasil HSV/Potrace).
- Garis yang ketebalannya bervariasi kuat (brush taper, outline
  kaligrafi) boleh tetap filled shape bila centerline+stroke
  seragam mengubah karakter garis; catat alasannya.
- Contoh bukti: `output/vector/blueberry-popsicle/centerline-sketch-example.svg`
  (sketch lines blueberry sebagai open stroke path, terpisah dari
  file final) + `scripts/human_pen_tool_check.py` untuk audit.

## 4. Clip-Mask Shading (Anti-Celah Bayangan)

- Dilarang memotong bentuk shadow/highlight secara terpisah sejajar
  tepi luar objek induk — selisih sub-pixel jadi celah putih
  (sliver) atau overlap kotor saat render/skala.
- Pola wajib: duplikasi `base-shape` sebagai
  `<clipPath id="clip-<obj>">`, lalu layer `__shadows`,
  `__base-gradient`/`__shadow-blend` (dari
  `color-gradient-precision`), dan `__highlights`/`__specular-rim`
  dibuat sedikit **meluber** melewati tepi dan di-clip oleh
  clipPath tersebut. Tepi luar rapat 100%.
- Urutan dalam objek: `__base-fills` → grup ter-clip
  (`__shadows`, gradient, `__highlights`) → `__details` →
  `__outline` di paling atas objek.
- ID clip semantik unik (`clip-mailbox`, `clip-char-01-body`),
  referensi `clip-path="url(#clip-<obj>)"` konsisten; organizer
  v2.2 memperbarui referensi defs saat rename.
- Shared-boundary v2 tetap dipakai untuk batas antar dua bidang
  warna bertetangga di dalam objek; clip-mask untuk tepi luar.

## 5. Part-by-Part Prioritization (Fokus Estetika)

- Prioritas akurasi tertinggi: **siluet utama dan ekspresi**
  (mata, alis, mulut, arah pandang, pose tangan). Area ini
  di-fit paling teliti, zoom QA 400% wajib.
- Berikutnya: identitas objek (logo path, motif khas, warna aksen
  must-keep), lalu detail sekunder.
- Lekukan noise minor yang tidak memengaruhi karakter
  disederhanakan agar bersih dan terlihat disengaja — tetapi
  micro-detail terproteksi (titik mata, kumis, apostrof, lubang
  pin, highlight kecil) tidak pernah dibuang atas nama
  penyederhanaan (Noise vs Micro-Detail Gate v2).
- Kerja per bagian: selesaikan satu objek/karakter (siluet utuh →
  fills → clip shading → details → outline → centerline) sebelum
  pindah, agar z-order dan occlusion konsisten.

## QA human-pen-tool

1. Geser/hapus sementara objek depan: objek belakang utuh, tanpa
   lubang (occlusion-first).
2. Audit anchor: tidak ada node rapat tanpa ekstrem/infleksi/corner;
   node sebelum/sesudah dilaporkan.
3. Garis tipis = open stroke path round cap/join; bidang = fill.
4. Zoom 400% tepi shadow/highlight: tanpa sliver putih (clip-mask).
5. Siluet + ekspresi dibandingkan overlay 50% dengan sumber;
   noise minor bersih, micro-detail utuh.
6. Jalankan `scripts/human_pen_tool_check.py --input <svg>` untuk
   audit mekanis (stroke centerline, clipPath, kepadatan anchor),
   lalu `scripts/organize_layers.py` sebagai langkah terakhir.
