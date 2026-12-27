# Vector QA Checklist v3 — gerbang wajib sebelum klaim selesai

1. Render side-by-side ASLI vs HASIL + overlay transparan 50% + diff.
   Periksa posisi teks/badge tidak bergeser dari bbox Stage A.
2. Crop zoom 400% PNG (bukan JPEG) minimal 2 area kritis: wajah/mata/
   kumis, headband/sepatu, atau teks kecil/ikon. Tepi harus tajam solid
   tanpa noise raster, outline rata.
3. Audit grup terproteksi: tidak ada path mikro hilang di `text`, `logo`,
   `ui_icons` (lubang putih pin lokasi), `postcard`, `stamp`, detail wajah
   (eyes, whiskers, highlights); huruf `I` dan `'` pada teks kecil utuh.
4. Warna antar objek tidak menular: rambut kuning tetap kuning, jaket
   zaitun tetap hijau, awan merah utuh. Kuantisasi hanya per objek/karakter.
5. Tidak ada artefak potongan kotak/titik di tepi frame/badge; frame
   scalloped satu path parametrik bersih di zoom tepi.
6. Logo identik bentuk hurufnya (path, bukan font); headline weight/lebar
   cocok bbox asli.
7. Tidak ada celah putih outline–isi; latar transparan terverifikasi bila
   diminta (alpha sudut 0), halo stiker utuh bila bagian dari desain.
8. Laporkan jumlah `<path>`, `<text>`, warna fill, ukuran file KB
   sebelum vs sesudah optimasi; deviasi parameter dicatat jujur.
9. Perbaiki hanya layer yang meleset, render ulang, ulangi overlay.
   Fidelitas dinilai jujur; bagian hilang disebut, tidak ditutup klaim.
10. Character sheet 2-layer: zoom karakter shadow berwarna (armor merah,
    syal biru/rambut cokelat, mantel biru) — tidak ada bercak outline
    `#222230` di area shadow; outline hasil filter HSV `V<85` + `S<100`
    (pengecualian hue navy tercatat), bukan grayscale threshold.
