---
name: figcraft-visual-critic
description: "Self-review loop FigCraft via screenshot: kritik 6 dimensi kontras WCAG, overflow/clipping, alignment/spacing, hierarki, konsistensi token/tipografi, integrasi aset; perbaikan eksak via set_properties/batch, maks 3 putaran. Gunakan sesudah membuat/mengubah layout/desain FigCraft sebelum final."
version: "1.0.0"
---

# FigCraft Visual Critic — render, kritik, perbaiki, verifikasi

Pasangan: `figcraft-design-system` (token/komponen acuan),
`figcraft-layout-engine` (preset/auto-layout/hierarki), skill
`figcraft` (MCP `screenshot`, `set_properties`, `run_command`,
`batch`, `design.audit`). Rubrik rinci: `references/critic_rubric.md`.
Kontras: `scripts/contrast_check.py`.

## Siklus wajib (maks 3 putaran)

Setiap selesai membuat/memodifikasi layout/desain di FigCraft:

1. **Render:** panggil `screenshot` layer/halaman, `maxSize` cukup
   jelas untuk membaca teks terkecil. Screenshot adalah bukti;
   tanpa melihat render, jangan klaim desain bagus/selesai.
2. **Kritik jujur 6 dimensi** (di bawah), temuan berformat eksak.
3. **Perbaiki langsung** via `set_properties` / `run_command` /
   `batch` (satu undo step per paket perbaikan). Command ID dicek
   `list_commands` dulu — jangan tebak.
4. **Verifikasi ulang:** `screenshot` kedua; Blocker + Major harus
   tuntas terbukti di render baru, bukan diasumsikan.
5. Ulangi maks **3 iterasi** total.

## 6 dimensi rubrik

1. **Kontras & keterbacaan (WCAG):** teks normal ≥4.5:1, large
   text/UI ≥3.0:1. Ragu → `scripts/contrast_check.py --fg #HEX
   --bg #HEX` (saran gelap/terang otomatis bila gagal). Teks di atas
   foto/gradasi dicek di titik terburuk, bukan rata-rata.
2. **Overflow, clipping & tabrakan:** teks terpotong, elemen keluar
   frame/safe area, layer bertumpuk tidak sengaja, orphan/widow.
3. **Alignment & spacing rhythm:** gap/padding konsisten skala
   token, margin kiri-kanan seimbang, optical centering ikon
   asimetris 1–3px, baseline teks sejajar.
4. **Visual hierarchy & kepadatan:** pesan utama terbaca dalam
   2 detik pertama; maks 3 tingkat teks; 60–30–10 ruang bernapas;
   satu CTA primer; alur Z/F jelas.
5. **Konsistensi token & tipografi:** warna/radius/font selaras
   design-system, tidak ada hex lepas, tidak ada warning fallback
   font yang diabaikan, logo asli bukan teks ketikan (LOGO ≠ TEXT).
6. **Integrasi aset vektor & gambar:** ilustrasi dari
   vector-style-figcraft/inverse-vector-engine tajam, rasio tidak
   terdistorsi, warna harmonis dengan background (shared ambient
   tint, satu key light), tidak ada raster pengganti struktur
   editable.

Tambahan bila relevan: `design.audit` via `run_command` (skor +
findings) sebagai cek mekanis pendamping — bukan pengganti melihat
screenshot. Thumbnail 64/32 + siluet dari human-craft-and-qa untuk
poster/ikon.

## Format temuan (konkret & eksekutable)

Tiap temuan satu baris terstruktur:

`Severity (Blocker|Major|Minor) | Layer ID/Nama | Masalah | Perbaikan eksak`

Contoh: `Major | frame/cta | teks CTA kontras 3.1:1 di atas brand |
ganti fill teks ke text/inverse (#FFFFFF→cek 4.6:1) via set_properties`.
Perbaikan eksak menyebut properti + nilai target (padding, fontSize,
color/token, gap, sizing), bukan "rapikan". ID layer dari
inspect/get_node, tidak ditebak.

- **Blocker:** pesan tak terbaca, overflow memotong isi, kontras
  gagal teks utama, elemen penting di safe area terlarang.
- **Major:** hierarki kabur, alignment/spacing inkonsisten nyata,
  fallback font, aset terdistorsi, token dilanggar.
- **Minor:** optical tweak, ritme kecil, polish.

## Hard stop guardrail

Maks 3 iterasi perbaikan otomatis. Setelah 3 putaran masih ada isu
estetika subjektif: berhenti, laporkan trade-off singkat ke user
(pilihan + konsekuensi), jangan loop tanpa batas dan jangan
menyembunyikan temuan tersisa. Temuan high/Blocker tidak dibiarkan
tanpa catatan di laporan akhir.
