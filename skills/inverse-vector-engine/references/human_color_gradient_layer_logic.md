# Human Color, Gradient & Layer Logic

Modul intuisi desainer manusia untuk `color-gradient-precision` v1.1,
ditautkan ke layering `inverse-vector-engine` v2.3. Aturan teknis
tetap berlaku: Oklab/CIELAB + Delta E, outline HSV, kuantisasi per
objek, clip-mask shading, `LOGO ≠ TEXT`, Bounding-Box Lock, dan
hierarki 8-slot `01-cutline` s/d `08-ui-icons` (+ opsional
`09-global-lighting`). Modul ini mengatur *keputusan* di atas
perhitungan: warna terasa hidup satu scene, gradasi mengikuti satu
cahaya, layer terbaca seperti file desainer.

## 1. Pemilihan Warna Manusiawi (Human Color Selection & Cohesion)

### Hue shifting alami, bukan sekadar gelap–terang

Shadow/highlight jangan hanya menggeser Lightness (`L*`) lurus ke
hitam/putih — hasilnya mati/kotor. Geser hue mengikuti temperatur
cahaya scene, ukur tetap di Oklab/CIELAB:

- **Cahaya hangat** (matahari sore, lampu pijar, kulit hangat):
  shadow bergeser sedikit ke dingin (biru/ungu/teal), highlight ke
  kuning/krem hangat.
- **Cahaya dingin** (langit mendung, neon biru, rim sian): shadow
  bergeser sedikit ke hangat (plum/cokelat hangat/indigo),
  highlight ke biru muda/sian pucat.

Pergeseran kecil dan konsisten per scene; hue shift acak per objek
membuat tempelan. Peran warna tetap: `base-albedo`, `core-shadow`,
`ambient-occlusion`, `reflected-light`, `highlight/specular`,
`accent-micro` (must-keep).

### Hindari hitam & putih murni mentah

Kecuali diminta eksplisit (logo hitam-putih, cutline `#FF00AA`/
`#FFFFFF`, teks legal): ganti `#000000` dengan tinted dark sesuai
scene (mis. `#1E1B29`, `#222230` untuk outline) dan `#FFFFFF`
dengan off-white halus mengikuti temperatur cahaya (krem hangat
atau putih kebiruan). Specular kilap boleh nyaris putih, tetap
beri sedikit tint scene.

### Hierarki 60–30–10 & harmoni latar

±60% warna dominan tenang (background/bidang besar), ±30% warna
pendukung, ±10% aksen fokus. Background dan shadow saturasinya
lebih tenang daripada titik fokus (wajah, mata, karakter utama,
CTA/judul) agar mata mendarat di tempat yang benar. Aksen kecil
kontras tinggi dikunci (`--must-keep-colors`), bukan dibiarkan
terserap kuantisasi.

### Shared ambient tint

Beri sedikit pengaruh warna lingkungan yang seragam ke palet semua
objek satu scene (mis. wash ungu malam, krem siang, teal neon):
campur tint ambient yang sama dalam porsi kecil ke base/shadow/
highlight tiap objek, lalu verifikasi Delta E terhadap referensi
tidak meleset jauh. Semua elemen terasa hidup di ruang yang sama,
bukan tempelan dari gambar berbeda.

## 2. Gradasi Manusiawi (Human Gradient Intuition)

### Konsistensi arah cahaya global (single key light)

Sebelum memasang `<linearGradient>`/`<radialGradient>` per objek,
kunci **satu vektor arah cahaya utama** untuk seluruh ilustrasi
(mis. kiri-atas → kanan-bawah) dan catat di spec. Seluruh base
gradient, cast shadow, dan rim light mengikuti arah itu; gradient
per objek yang melawan key light hanya bila ada sumber cahaya
kedua yang disengaja dan didokumentasikan.

### Anti-muddy midtone

Dua warna jauh di roda warna (mis. ungu → oranye) titik tengah
interpolasinya cenderung abu-abu keruh. Sisipkan **satu midtone
stop di ruang Oklab** dengan chroma sedikit dinaikkan agar gradasi
tetap segar seperti sapuan airbrush. Interpolasi stop selalu di
Oklab/CIELAB, bukan RGB; verifikasi dengan Delta E error map
(Mean/P95) dan banding check.

### Irama soft edge vs hard edge

- **Form shadow** (permukaan melengkung: pipi, tabung, buah, bola)
  → gradasi lembut radial/linear multi-stop (3–8 stops).
- **Cast shadow / ambient occlusion** (celah ketiak, bawah dagu,
  bawah kerah, kontak lantai) → tepi tegas hard edge atau gradasi
  sangat pendek agar bentuk padat dan bervolume.

Jangan semua bayangan lembut (lembek) atau semua kaku (potongan
kertas) kecuali gaya memang cel-shading datar yang disengaja —
shadow solid satu tone per keluarga warna.

### Translucent atmospheric & rim overlays

Glow, rim light, dan bounce light lantai memakai gradasi
transparan (`stop-opacity` ±0.35 → 0) di dalam clipPath objek,
bukan warna solid dipaksakan. Di FigCraft overlay transparan mudah
dinaik-turunkan opacity-nya saat revisi mood tanpa mengutak-atik
base fill.

## 3. Layering Manusiawi (Semantic & Revision-Friendly)

### Grup berdasarkan makna/anatomi, bukan warna

- Salah: `all-blue-shapes`, `all-yellow-shapes`.
- Benar: `cat/head`, `cat/ears`, `cat/torso`, `cat/tail`,
  `mailbox/body`, `mailbox/stamp`, `mailbox/postcard`
  (ID kebab-case + `__` untuk sub-layer, unik 100%).

Grup anatomi tetap berada di dalam slot 8-slot yang benar
(artwork di `04-artwork`, logo `06-brand-logo`, teks
`07-editable-text`, ikon `08-ui-icons`); jangan campur text/
geometric-ui/organic dalam satu grup, z-order visual tidak berubah.

### Urutan sub-layer konsisten per objek

Di dalam `<g id="<obj>">`, bawah → atas selalu:

1. `<obj>__base-fill` — bentuk utuh occlusion-first, sumber
   `<clipPath id="clip-<obj>">`.
2. `<obj>__base-gradient` — gradasi volume utama, ter-clip.
3. `<obj>__shadows` — bayangan blend `multiply` bila sesuai +
   opacity terkontrol, ter-clip, meluber di dalam clip (anti-sliver).
4. `<obj>__highlights-rim` — kilap & rim blend `screen`/opacity
   rendah, ter-clip.
5. `<obj>__details` — fitur mikro, motif, garis dalam `stroke`
   centerline round cap/join.
6. `<obj>__outline` — garis luar solid HSV paling atas.

Shadow/highlight dilarang dipotong sejajar tepi luar objek induk;
selalu clip-mask dari base-shape (human-pen-tool-logic v2.3).

### Global mood layer

Pencahayaan atmosferik dipisah ke grup teratas
`09-global-lighting` (vignette halus, warm tint overlay, ambient
wash) di atas 8 slot, agar suasana seluruh poster diubah dari satu
layer di FigCraft. Overlay mood tidak menelan teks/logo sampai
tidak terbaca; cek kontras setelahnya.

### Kemudahan recolor

Shadow/highlight memakai opacity/blend-mode dan ID defs terstruktur
(`grad-<obj>-base`, `grad-key-light`, `clip-<obj>`) sehingga warna
dasar objek diubah di FigCraft pun bayangan/highlight tetap serasi.
Satu gradient bersama untuk key light yang sama lebih baik daripada
duplikat per objek yang bisa drift.

## Checklist sebelum FigCraft

1. Key light satu arah tercatat; semua gradient/shadow/rim searah.
2. Shadow/highlight hue-shift sesuai temperatur, tanpa hitam/putih
   murni mentah kecuali eksplisit.
3. 60–30–10 terbaca, fokus paling jenuh/kontras, ambient tint seragam.
4. Midtone tidak muddy (cek Oklab + error map), soft/hard edge sesuai
   form vs cast/AO.
5. Layer anatomi + sub-layer urutan baku, clip-mask anti-sliver,
   `09-global-lighting` terpisah bila ada, `organize_layers.py`
   langkah terakhir, diff artwork ≈0%.
