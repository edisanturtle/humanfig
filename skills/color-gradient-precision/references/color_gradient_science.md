# Color & Gradient Science — referensi color-gradient-precision

## Ruang warna
- **Oklab** (Björn Ottosson): L perseptual 0–1, a/b opponent; jarak
  Euclidean ×100 dipakai sebagai Delta E pendekatan berskala mirip
  CIE76. Lebih seragam dari CIELAB untuk ungu/biru jenuh (kasus
  blueberry glossy: CIELAB menggeser hue ungu ke biru saat L berubah).
- **CIELAB** tetap disediakan untuk kompatibilitas laporan ΔE klasik.
- Konversi di script murni numpy (sRGB→linear→LMS cbrt→Oklab);
  tidak butuh skimage. ICC: bila PNG/JPG membawa profile non-sRGB,
  konversi dulu via `PIL.ImageCms` sebelum sampling.

## Sampling yang benar
- Erosi mask 2–3 px (core-interior): piksel tepi adalah campuran
  anti-aliasing dua warna — memasukkannya menggeser palet ke warna
  yang tidak pernah ada di ilustrasi asli.
- Median Lab per bin/region, bukan mean RGB: mean dua warna jenuh
  berlawanan menghasilkan abu keruh; median mempertahankan hue.
- Ambang merge: flat ΔE<2.5, illustration <2.0, hyper-real ≤1.25.
  Di bawah ~1.0 perbedaan praktis tak terlihat; memecah lebih halus
  hanya menambah path banding.

## Peran warna (lighting roles)
| Peran | Ciri Lab | Perlakuan |
|---|---|---|
| base-albedo | share terbesar | warna isi/gradient tengah |
| core-shadow/AO | L turun ≥0.08 dari base, hue shift | stop gelap / shadow-blend |
| reflected-light | L naik di tepi shadow, saturasi turun | stop terang sisi bayangan |
| highlight/specular | L>0.92, chroma rendah | layer specular-rim terpisah |
| accent-micro | share<1%, ΔE>25 dari base | must-keep, jangan terserap |

Warm light → cool shadow dan sebaliknya: periksa arah hue shift
stop gelap vs terang; bila berlawanan dari fisika cahaya scene,
sampling kemungkinan terkontaminasi background.

## Fitting gradasi
- Linear: sumbu = eigenvector terbesar kovarians koordinat berbobot
  |L−mean L| (arah perubahan terang-gelap dominan). Stops = median
  Lab per bin kuantil proyeksi t, pruned ΔE<1.0.
- Radial: pusat = centroid piksel L>kuantil 97% (kilap) bila cukup;
  stops per bin jarak ternormalisasi. fx/fy = pusat kilap.
- Pemilihan model: RMSE ΔE + penalti kompleksitas kecil
  (solid 0, linear 0.15, radial 0.2) agar model sederhana menang
  bila setara. RMSE >6 → conic/freeform: dekomposisi berlapis
  (base-gradient + shadow-blend + specular-rim) atau mesh-patches,
  bukan menambah stops tanpa batas.

## QA Delta E
- Mean ΔE menilai keseluruhan; P95 menangkap detail/specular yang
  gagal direkonstruksi gradient tunggal — itu sinyal pisah layer,
  bukan sinyal gradient salah.
- Error map: hijau ΔE rendah → merah ΔE≥15. Area merah berbentuk
  detail (mata, kilap, motif) = wajar; area merah bidang lebar =
  banding/stop kurang/sumbu salah.
- Banding terlihat bila stops berjarak ΔE besar di bidang mulus;
  tambah stop di infleksi, bukan meratakan ke solid.

## Bukti uji (28 Des 2026)
Crop blueberry glossy poster pollymay_art: palet ungu perseptual
(#552D9F base, #7331B5/#7E49BC reflected, #FDFDFD specular),
radial-multistop terpilih (RMSE 11.89 < linear 12.30 < solid 13.13),
8 stops #8346BD→#5D2FA4, Mean ΔE 7.11 / P95 25.04 — residual tinggi
karena satu gradient menelan specular putih + lekuk mahkota;
sesuai modul 4/5, produksi final wajib dekomposisi
base-gradient + shadow-blend + specular-rim.
