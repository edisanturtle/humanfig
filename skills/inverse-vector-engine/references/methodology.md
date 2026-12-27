# Metodologi Inverse Vector Engine

Inspirasi: Bayesian image vectorization (inverse anti-aliasing,
sub-pixel boundary fitting, shape prior, minimal-node Bezier).
Implementasi open-source terdekat — bukan engine proprietary
Vector Magic, hasil tidak diklaim identik.

## Alur

1. **Classification gate** — `logo-flat` / `character-outline` /
   `poster-hybrid` / `micro-detail`. Salah kelas = salah parameter:
   logo butuh sudut tajam, karakter butuh outline terpisah, poster
   butuh rebuild teks/UI, mikro butuh trace terpisah.
2. **Inverse anti-aliasing** — piksel tepi adalah campuran dua
   warna solid (alpha blending). Unmixing/kuantisasi ke palet per
   objek mengembalikan batas tegas; bilateral edge-preserving
   meratakan bidang tanpa mengaburkan outline. Denoise median/
   bilateral agresif terbukti menghapus highlight dan detail kecil
   — pakai ringan, buktikan di zoom.
3. **Sub-pixel boundary** — upscale 4× Lanczos + unsharp ringan
   (atau Real-ESRGAN anime bila tersedia), lalu trace spline;
   batas kurva mengikuti posisi sub-pixel hasil interpolasi.
   Marching-squares (`skimage.measure.find_contours`) alternatif
   bila scikit-image terpasang.
4. **HSV outline separation** — outline sejati gelap DAN tidak
   jenuh; shadow berwarna gelap tapi jenuh. `V<85 AND S<100`
   (+pengecualian hue navy terukur). Grayscale threshold saja
   menarik shadow jadi bercak `#222230` — bug yang sudah terbukti.
5. **Shape prior** — angle snapping garis hampir lurus, sudut
   runcing dipertahankan (corner_threshold), primitif untuk
   lingkaran/rounded-rect. Node dikurangi via RDP/svgo ringan,
   laporkan sebelum/sesudah; merge path sewarna bisa menyambung
   subpath jadi garis liar — uji render sebelum percaya.
6. **DiffVG/LIVE opsional** — hanya CUDA ≥12GB + pydiffvg +
   permintaan eksplisit. CPU/macOS: Mode Ringan langkah 1–5.

## Parameter terukur dari pengujian sebelumnya

- Speckle diskala kuadrat upscale: 1 native = 16 di 4×; binary
  outline setara turdsize potrace 8–15 → speckle 48 di 4×.
- Kuantisasi global 16 warna menghilangkan bayangan mailbox,
  lubang putih pin, huruf `I` kartu — per objek/per karakter saja.
- Shadow solid: cluster warna fills per karakter ke ±14 warna
  solid (base + 1 shadow tegas per keluarga hue), geometri tidak
  disentuh; 199–360 warna/karakter = shadow pita/bercak.
- Pembulatan delta path relatif wajib 2 desimal; 1 desimal
  terakumulasi membuat fill batal/bolong.
- Fills stacked vtracer: jangan buang lapisan latar/merge
  sembarangan — celah antar-lapisan muncul sebagai pita putih.

## QA

Side-by-side + overlay 50% + diff; zoom 400% PNG 2 area kritis;
audit grup terproteksi; warna tidak menular antar objek; laporan
path/text/KB/waktu. Perbaiki hanya layer yang meleset.
