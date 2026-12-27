---
name: poster-style-transfer
description: "Ekstrak grammar gaya poster/referensi menjadi Style Spec hard/soft/must-replace, lalu bangun desain orisinal satu sistem dan skor fidelity berbobot."
version: "1.0.0"
---

# Poster Style Transfer — ekstrak grammar gaya, bukan kontennya

Adaptasi prompt-only dari **jiemianduan/poster-style-transfer**
(https://github.com/jiemianduan/poster-style-transfer, **79 star** saat
dicek 27 Des 2026, lisensi **MIT**). Sintesis kata sendiri; repo upstream
hanya berisi dokumen skill (SKILL.md + 3 referensi + adapter), tidak ada
script yang dijalankan. Diterjemahkan ke workflow FigCraft/brand system:
grammar diekstrak dari referensi, lalu dibangun ulang sebagai node
editable — bukan generate gambar raster, bukan menjiplak komposisi.

## Prinsip inti

Ambil **sistem desainnya**, ganti **isinya**. Poster baru harus terasa
satu keluarga sistem dengan referensi, tapi subjek, copy, logo, simbol,
dan narasinya orisinal milik brand target. "Mirip warnanya" bukan
transfer gaya; yang ditransfer adalah skeleton layout, hierarki
tipografi, mekanisme hero, relasi warna, bahasa grafis, dan finishing.

## Tiga mode

1. **Spec saja** — user minta analisis/arsip gaya: keluarkan Poster
   Style Spec terstruktur, jangan generate.
2. **Template variabel** — user minta prompt/resep reusable: variabel
   tema, judul, subjudul, hero, props, palet, rasio, copy pendukung.
3. **Produksi langsung** — ada referensi + tema baru: ekstrak spec,
   bangun desainnya (di FigCraft: node editable), verifikasi
   berdampingan, iterasi satu koreksi terarah per putaran.

Satu gambar = referensi utama. Banyak referensi: tentukan mana yang
mengontrol layout, tipografi, hero, warna — jangan merata-ratakan
kontradiksi diam-diam. Folder arsip besar: ekstrak grammar per kategori
yang relevan (suara brand vs kategori lain bisa berlawanan; pisahkan).

## Ekstraksi Style Spec (urutan tetap)

Ukur relatif (% lebar/tinggi kanvas), deskripsikan perilaku terlihat,
jangan mengarang nama font/artis/engine.

1. **Arketipe + tujuan**: tipografi-led, karakter-led, potret-led,
   produk-led, ilustrasi-led, kolase, 3D/surreal, editorial-grid,
   sinematik, simbol-minimal (primer + sekunder bila menyatu).
2. **Kanvas + layout**: rasio, margin %, keluarga grid, zona utama
   dengan batas relatif, peta ruang negatif, jalur baca, peta densitas.
3. **Tipografi**: kategori huruf, bobot/lebar/case, skala relatif,
   alignment, perilaku line-break, tracking/leading, crop/rotasi/
   outline, perilaku microcopy, tumpang tindih teks-gambar.
4. **Hero**: kategori, medium, skala/crop/sudut pandang, siluet dan
   bahasa bentuk, layering terhadap judul, treatment (cutout, duotone,
   halftone, grain), grounding (bayangan kontak, lantai, melayang).
5. **Warna**: peran latar/dominan/sekunder/aksen + rasio area
   (mis. 65/25/10), saturasi, temperatur, di mana kontras tertinggi.
6. **Bahasa grafis**: border, blok, panah, label, stiker, angka, ikon;
   gaya bentuk; ketebalan stroke; densitas dekorasi.
7. **Permukaan + finishing**: material, arah/keras cahaya, grain/
   halftone/misregistrasi, ketajaman, kesan akhir (editorial, raw,
   polished, retro).

## Kunci: hard / soft / must-replace

Sebelum membangun, tulis tiga daftar:

- **Hard lock (5–8)**: aturan yang kalau hilang, hasil terasa tak
  berhubungan — rasio, keluarga grid, ritme margin, footprint judul,
  rasio hero, perilaku overlap dominan, relasi palet, kategori
  tipografi, treatment gambar utama, peta densitas.
- **Soft lock (3–6)**: boleh beradaptasi — jumlah dekorasi, modul
  sekunder, intensitas tekstur, arah cahaya, rotasi lokal, label kecil.
- **Must replace**: orang/karakter/produk/props/scenery/logo/kata/
  identitas brand/simbol khas referensi. Jangan menjiplak ilustrasi
  unik atau merekonstruksi komposisi piksel demi piksel.

Pertahankan grammar spasial, bukan koordinat persis; grid beradaptasi
dengan panjang judul dan siluet hero baru.

## Terjemahkan tema baru

Ubah tema jadi sistem konten sebelum mendesain: pesan inti, subjek
hero + aksi, setting, 2–5 props pendukung yang bertujuan, metafora
visual, nada emosi, hierarki copy. Elemen harus milik tema baru dan
bisa dirender dengan teknik visual referensi. Jangan mengarang alamat,
harga, jadwal, slogan resmi, atau endorsement; copy karangan dilabeli
konsep. Copy persis dikutip verbatim; copy padat lebih baik ditaruh
sebagai teks vektor deterministik di zona yang disiapkan.

## Verifikasi fidelity (skor berbobot)

Nilai hasil terhadap **sistem** referensi, bukan kontennya:
skeleton layout 25, tipografi 20, mekanisme hero 20, relasi warna 15,
bahasa grafis 10, permukaan/finishing 10. Target ≥85/100; tolak/
revisi bila layout, tipografi, atau hero <70 berapa pun totalnya.
Cek konten terpisah: tema baru terbaca, hero/props milik tema baru,
tidak ada logo/kata/orang/karakter referensi yang selamat, copy persis
benar, tidak ada huruf acak/watermark/info resmi karangan.

Revisi: perbaiki dimensi berbobot tinggi terendah dengan satu koreksi
terarah (zona relatif, footprint judul, skala hero, rasio warna),
lalu skor ulang. Jangan menambal layout lemah dengan tekstur/dekorasi.

## Penerapan FigCraft / IGNITE

- Grammar referensi (mis. Designthinker) diekstrak per kategori suara
  brand; ilustrasi brand target wajib berbahasa sama dengan frame-nya
  (flat shape dua-tone, line editorial, grain menyatu) — tes
  berdampingan ilustrasi vs frame sebelum produksi massal.
- Hasil akhir node vektor/teks editable, token warna per peran,
  render contact sheet dilihat, skor fidelity dicatat di laporan.
- Pasangan skill: `figcraft` (design-recreate, illustration,
  evolution-log), `svg_spot_illustration`, `brand_identity_system`,
  `design_critique_polish`, `ponytail` (jangan tambah elemen yang
  tidak membawa pesan).
