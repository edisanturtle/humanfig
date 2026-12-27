# Critic Rubric — figcraft-visual-critic

Skor tiap dimensi Pass / Minor / Major / Blocker dari screenshot
nyata. Satu Blocker = belum final, apa pun skor lainnya.

## 1 Kontras & keterbacaan
Teks normal ≥4.5:1; large (≥24px, atau ≥18.66px bold) & komponen
UI/ikon bermakna ≥3:1. Cek titik terburuk di atas foto/gradasi.
`contrast_check.py` memberi rasio + saran warna lolos terdekat.
Disabled state dikecualikan WCAG tapi tetap harus terbaca manusia.

## 2 Overflow/clipping/tabrak
Teks terpotong frame/parent, isi keluar safe area preset, layer
menimpa teks, orphan 1 kata baris terakhir, badge absolute menabrak
setelah teks berubah. Uji teks terpanjang realistis.

## 3 Alignment & spacing
Margin kiri=kanan (optical, bukan hanya matematis), gap satu ritme
skala 4–64, padding konsisten antar kartu sejenis, baseline sejajar,
ikon asimetris optical center 1–3px, overshoot bulat 1–2%.

## 4 Hierarki & kepadatan
Uji 2 detik: mata mendarat di pesan utama dulu? Maks 3 tingkat teks,
satu CTA primer, 60–30–10, Z-pattern poster / F-pattern padat.
Semua elemen sama keras = tidak ada hierarki = Major.

## 5 Token & tipografi
Warna/radius/spacing dari token semantic, font terpasang tanpa
warning fallback, weight/tracking sesuai skala, LOGO ≠ TEXT,
komponen instance bukan salinan lepas.

## 6 Aset vektor/gambar
Tajam di ukuran tampil, rasio utuh, focal point tidak terpotong,
harmoni warna/key light dengan scene, editable (bukan screenshot
UI utuh sebagai fill), layer 8-slot bila dari pipeline vektor.

## Format laporan putaran
`Putaran N/3 — Blocker: x, Major: y, Minor: z` lalu daftar temuan
`Severity | Layer | Masalah | Perbaikan eksak`, perbaikan yang
dieksekusi, dan hasil screenshot verifikasi. Sisa temuan setelah
putaran 3 = trade-off untuk user, ditulis apa adanya.
