# Dev & Motion/Game Handoff

## UI/Dev (Next.js/React/Tailwind/CSS)
1. Jalankan `design_context` (pohon explicit/derived/unsupported
   + variabel/style/komponen/font/aset + missing) dan
   `component_mappings` (import/snippet/unmapped) pada
   frame/komponen terpilih. Tanpa dua ini, jangan tulis spec.
2. Ringkasan handoff wajib memuat:
   - Token siap tempel: CSS variables (`--bg-canvas`, dst.) dan
     pemetaan Tailwind (colors/spacing/borderRadius/fontFamily)
     dari semantic roles design-system, bukan hex acak per layer.
   - Tabel komponen: nama FigCraft → komponen kode (reuse) atau
     `unmapped` (perlu dibangun) + props/variant yang berubah.
   - `unsupported` CSS langsung (blend/filter tertentu) dan
     `missing` di desain (state hover/focus/empty belum ada).
   - Aset ekspor per komponen (SVG ikon, PNG @2x/@3x) + nama file
     pola standar.
3. Jangan mengarang nama komponen kode; unmapped tetap unmapped.

## Motion/Video/Game layer prep
Ekspor layer independen transparan, ukuran artboard sama persis
agar posisi terkunci saat impor CapCut/DaVinci/Unity:
`01_bg.png`, `02_midground.png`, `03_character.png`,
`04_foreground.png`, `05_text_overlay.png`, `06_fx.png`
(PNG @2x bila perlu; SVG untuk elemen vektor tajam).
- Urutan nomor = z-order bawah→atas; nama tanpa spasi.
- Teks terpisah dari artwork agar bisa dianimasikan/diganti.
- Sertakan catatan pivot/anchor karakter + ukuran artboard +
  fps target bila diketahui (jangan karang).
- `motion.export` dicek via list_commands sebelum dipakai;
  tidak ada ekspor Lottie di 0.21.0 — jangan janjikan.
