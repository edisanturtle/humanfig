# Human Craft & QA — gerbang terakhir sebelum FigCraft/klien

Modul `human-craft-and-qa` (vector-style-figcraft v3.1). Dijalankan
**setelah** `organize_layers.py` (8-slot) dan sebelum ekspor ke
FigCraft MCP / dual export. Script: `scripts/human_craft_qa.py`.
Seluruh aturan lama tetap mengikat: outline HSV, kuantisasi per
objek, micro-path terproteksi, LOGO≠TEXT, Bounding-Box Lock,
human-pen-tool-logic, human-color-gradient-layer-logic.

## Pilar 1 — Optical Alignment & Typography Craft

### Optical centering
- Bandingkan pusat massa visual (centroid area terisi) vs pusat
  bounding box. Ikon asimetris (play, pin, panah, hati, bintang)
  digeser 1–3px optik ke arah pusat massa.
- Bentuk/huruf bulat (O, C, S, G) sejajar elemen datar: optical
  overshoot ~1–2% cap-height agar tidak tampak lebih kecil.
- Audit script menandai ikon `08-ui-icons` dengan selisih centroid
  titik path vs bbox center >1px sebagai kandidat geser optik
  (aproksimasi titik kontrol, bukan area piksel — verifikasi visual).

### Typography craft
- Font wajib cocok proporsi/weight referensi: rounded bold
  (Fredoka/Nunito/Poppins/Quicksand) jangan jatuh ke condensed
  sistem. Bila font rounded tidak terpasang lokal, catat substitusi
  jujur di laporan; teks editable tetap menyebut font target.
- Tracking: headline tebal besar -0.01..-0.03em; label/ALL-CAPS
  kecil +0.02..+0.06em.
- Line-height headline 1.05–1.2, subhead/label 1.25–1.4.
- Cegah orphan/widow: 1 kata pendek sendirian di baris terakhir.
- Badge/ticket/pil: padding horizontal ≥1,5× padding vertikal,
  margin aman terkunci (bbox lock).

## Pilar 2 — Line Weight Hierarchy & Clean Boolean

### Stroke grammar 3 tier
- **Primary silhouette:** 2,5–3,5px (~0,25–0,4% lebar objek utama).
- **Secondary/interior:** 40–60% primary (1,0–1,75px) — lipatan,
  kumis, motif, garis dalam.
- **Background/distant:** 0 atau ≤0,75px.
- Open path gaya ramah/chibi: `stroke-linecap/join="round"`;
  geometris tegas: miter/bevel terkontrol.
- Script mengelompokkan semua stroke-width ke tier dan menandai
  outlier (>3,5px di luar primary terencana, <0,25px, atau pecahan
  acak jauh dari skala) untuk ditinjau — bukan dihapus otomatis.

### True negative space (anti lubang palsu)
- Dilarang shape putih/warna latar ditumpuk untuk pura-pura lubang
  (pin, telinga, gagang, counter huruf, keyhole).
- Wajib compound path `fill-rule="evenodd"` atau boolean subtract
  (shapely/FigCraft) agar lubang transparan di latar apa pun.
- Script mendeteksi kandidat: shape kecil putih/latar sepenuhnya
  di dalam bbox shape solid lebih besar tanpa evenodd/mask →
  `kandidat_lubang_palsu` di laporan. Pengecualian sah ditinjau
  manusia: highlight putih, titik mata, lubang pin yang memang
  elemen desain di atas bidang berwarna (tetap lebih baik evenodd
  bila harus transparan saat cetak stiker).

## Pilar 3 — Silhouette/Thumbnail QA & Dual Export

### Silhouette readability
- Render `04-artwork` (atau per `char-XX`) hitam pekat `#111111`
  di atas putih, abaikan warna/detail/gradient →
  `*-qa-silhouette.png`. Pose/proporsi/identitas harus terbaca 1 detik.

### Thumbnail clarity
- Render 64px dan 32px; gabung dengan siluet jadi `*-qa-sheet.png`.
  Detail yang jadi noise di 64px ditandai untuk disederhanakan
  (part-by-part: siluet+ekspresi menang atas noise minor).

### Production hygiene & dual export
- Buang hidden (`display:none`, `opacity:0` tak terpakai), defs
  yatim tak terreferensi, elemen jauh di luar viewBox; validasi
  viewBox + preserveAspectRatio.
- `<nama>-editable.svg`: teks live, ID 8-slot, clip/defs bersih —
  revisi FigCraft.
- `<nama>-outlined.svg`: teks → path (inkscape
  `--export-text-to-path` bila ada; fallback fontTools glyph path
  dengan font lokal terdekat; bila keduanya absen, salinan editable
  + catatan eksplisit di laporan, jangan klaim outlined).
  Bebas dependensi font, siap cetak/klien. Perhatian: outlined
  dengan font substitusi mengubah lebar glyph — kunci textLength/
  bbox agar layout tidak bergeser, dan laporkan font yang dipakai.

## Urutan pipeline akhir
poster-style-transfer / illustration-style-clone →
color-gradient-precision v1.1 → inverse-vector-engine v2.3 →
organize_layers.py (8-slot) → **human_craft_qa.py --export-dual**
→ FigCraft / dual export.
