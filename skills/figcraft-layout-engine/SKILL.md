---
name: figcraft-layout-engine
description: "Layout FigCraft: canvas preset + safe area IG/story/slide/web/mobile/print, auto-layout first anti koordinat manual, sizing hug/fill/fixed, hierarki 60-30-10 Z/F pattern, adaptive multi-format reflow tanpa stretch/crop. Gunakan saat menyusun frame/poster/carousel/UI di FigCraft MCP."
version: "1.0.0"
---

# FigCraft Layout Engine — grid, auto-layout, reflow

Pasangan: `figcraft-design-system` (token/komponen dulu),
`figcraft-visual-critic` (screenshot → kritik → perbaiki maks 3
putaran), skill `figcraft` (MCP/CLI). Command terverifikasi 0.21.0:
`layout.add/remove/removeAll/suggest/setTrack/fixSweep/
detachAbsolutes`, `node.set` (layout/gap/padding/mainAlign/
crossAlign/sizing), `batch` satu undo step. Versi lain: cek
`list_commands` filter `layout` dulu, jangan tebak ID/params.

## 1. Canvas preset & safe area

Detail tabel: `references/canvas_presets.md`. Ringkas wajib:

- IG Feed 4:5 `1080×1350`, margin aman 64–80.
- IG Square 1:1 `1080×1080`, margin 64.
- Story/Reels 9:16 `1080×1920`, safe atas 250, bawah 250–300,
  samping 64 (UI platform menutup tepi).
- Slide/Thumbnail 16:9 `1920×1080`, margin 80–120.
- Web hero `1440×900`, kontainer 1200, 12 kolom, gutter 24.
- Mobile `390×844`, margin samping 16–20, bottom safe 34.
- Print A4/A3 rasio @300dpi, margin aman + bleed 3mm dicatat;
  cutline/CMYK urusan handoff cetak, tandai eksplisit.

Elemen penting (teks, wajah, logo, CTA) tidak masuk safe-area
terlarang. Background/tekstur boleh full-bleed. Safe area digambar
sebagai guide/frame bantu di Drafts, bukan ikut export final.

## 2. Auto-layout first

Detail: `references/auto_layout_rules.md`.

- **Dilarang koordinat x/y manual** untuk UI, daftar info, header,
  footer, pill, card bila bisa auto-layout (`vertical|horizontal|
  grid`, `gap`, `padding`, `mainAlign`, `crossAlign`, `wrap`).
  Koordinat manual hanya untuk artwork bebas/ilustrasi/dekorasi
  yang memang komposisional — dan itu pun di dalam frame pembungkus.
- Wrapper dulu, anak `parent` eksplisit; anak auto-layout diatur
  layout/gap/padding/align/sizing, bukan x/y. `props.absolute`
  hanya pengecualian sadar (badge menimpa sudut), dicatat alasannya.
- `sizingH`/`sizingV`: `fill` teks/kontainer responsif anti-overflow,
  `hug` badge/button/pill, `fixed` artboard/ikon/avatar. Set ukuran
  sebelum sizing mode; HUG/FILL valid setelah masuk parent
  auto-layout.
- Spacing dari skala token (4/8/12/16/20/24/32/48/64), gap konsisten
  satu ritme per frame; padding pill horizontal ≥1.5× vertikal.
- Bangun hierarki Frame → Auto-Layout → Children dalam satu `batch`.
  Mutasi sekuensial; ID hasil dicatat dan diteruskan eksplisit.

## 3. Visual hierarchy & komposisi

- Ruang kosong 60–30–10: area bernapas / konten sekunder / titik
  fokus utama. Frame sesak = gagal walau semua muat.
- Maksimal 3 tingkat hierarki ukuran teks per frame sosial/poster;
  satu CTA primer per layar/frame.
- Alur baca: **Z-Pattern** poster/banner/hero (judul → visual → bukti
  → CTA), **F-Pattern** dashboard/teks padat/dokumen (judul, subjudul
  kiri, poin menurun). Satu pola per frame, jangan campur.
- Optical alignment: ikon asimetris geser 1–3px ke pusat massa,
  overshoot bentuk bulat 1–2% cap-height (human-craft-and-qa).
- Kontras lantai: teks ≥4.5:1, large/UI ≥3:1; target sentuh ≥44pt.

## 4. Adaptive multi-format reflow (tanpa stretch/crop)

Mengubah master (mis. 1080×1350) ke 9:16 / 16:9 / 1:1:

1. **Petakan peran, bukan piksel:** judul, visual utama, bukti/isi,
   CTA, footer/logo — urutan prioritas dipertahankan.
2. **Ubah struktur grid sesuai orientasi:** vertikal bertumpuk
   (4:5, 9:16) ↔ horizontal dua kolom (16:9, web); 1:1 padatkan
   sekunder, jangan kecilkan semua proporsional sampai tak terbaca.
3. **Rasio teks terhadap lebar kanvas dipertahankan:** headline
   master ~7–9% lebar → format lain dihitung dari lebarnya, dibulatkan
   ke skala tipografi; body tidak turun di bawah keterbacaan format.
4. **Safe area format tujuan diterapkan ulang** (story atas/bawah
   250+, thumbnail margin 80–120, dst.).
5. **Aset vektor/foto:** crop sadar focal point, rasio tidak
   terdistorsi; ilustrasi occlusion-first tidak terpotong aneh —
   geser komposisi, bukan stretch.
6. **Komponen instance yang sama** dipakai ulang (variant ukuran
   bila ada); token/mode sama. Format baru = template di
   `02-Templates`, final di `04-Final`.
7. **Screenshot tiap format** → figcraft-visual-critic; overflow/
   hierarki dicek per format, bukan diasumsikan dari master.

## Gerbang selesai layout

Preset + safe area benar → auto-layout (bukan koordinat acak) →
sizing hug/fill/fixed masuk akal → hierarki terbaca 2 detik →
reflow tiap format lolos screenshot critic → final `04-Final`.
