# Pipeline v3 — Multi-Stage Solid Vector (Stage A–F)

Detail operasional skill `vector-style-figcraft` v3. Aturan anti-regresi di
SKILL.md mengikat semua stage. Prinsip: trace presisi per objek, rebuild
hanya elemen tajam, QA overlay wajib, non-destruktif (backup `*.bak`).

## Stage A — Classification & Bounding-Box Lock
Klasifikasikan tiap elemen input ke 4 kategori dan catat tabel bbox
`(x, y, width, height)` terukur piksel sebelum mengubah apa pun:
1. `brand_logo` — wordmark/logo; dikunci sebagai path vektor trace resolusi
   tinggi. Dilarang diganti `<text>` font generik (LOGO ≠ TEXT).
2. `editable_text` — headline/subtitle/tanggal/kode; catat koordinat, ukuran
   visual, font-weight, tracking, warna; teks via OCR bila tersedia
   (pytesseract/easyocr) atau baca manual dari gambar.
3. `geometric_ui` — badge, pill, frame tiket scalloped, divider, ikon simpel.
4. `organic_art` — karakter, hewan, pakaian, properti, ilustrasi mikro.

## Stage B — Text Removal & Inpainting
Hapus `editable_text` (bukan `brand_logo`) dari kanvas sementara sebelum
tracing agar latar di belakang teks bersih: prioritas LaMa/IOPaint bila
terpasang & hardware memadai; fallback ringan `cv2.inpaint`
(Telea/Navier-Stokes) dengan mask teks dari bbox Stage A; bila cv2 tidak
ada, patch warna latar dominan terukur dari piksel sekitar teks.
Jangan mengarang isi di belakang teks selain warna/tekstur latar setempat.

## Stage C — Per-Object Segmentation
Pisahkan tiap `organic_art` jadi PNG transparan sendiri, padding 30–40px,
agar tidak ada artefak tepi/warna menular. Prioritas SAM 2 bila terpasang &
hardware memadai; fallback `rembg`; fallback ringan connected-components /
grid otomatis (character sheet 4×2: potong per sel + padding 30px).
Mask mengikuti halo/siluet subjek, bukan persegi ketat yang memotong telinga/
ekor/outline.

## Stage D — Per-Object 4× Upscale
Perbesar tiap potongan 4× agar garis 1–2px tajam sebelum trace. Prioritas
realesrgan-x4plus-anime (realesrgan-ncnn-vulkan) / waifu2x; fallback
Lanczos + edge-preserving sharpen ringan (unsharp mask). Jangan denoise/
bilateral agresif: terbukti menghapus highlight, blush, dan detail mikro.
Parameter speckle vtracer diskala kuadrat faktor upscale (speckle 1 native
= 16 di 4×) agar path tidak meledak noise.

## Stage E — Dual-Engine Vectorization & Primitive Rebuild
### Gaya ber-outline / character sheet — 2-Layer Trace
- Layer atas `outline`: filter HSV ketat, BUKAN grayscale threshold
  (grayscale menarik shadow berwarna tua jadi bercak `#222230` kasar —
  bug syal biru/rambut cokelat/armor merah/mantel biru, 27 Des 2026).
  Piksel outline hanya bila `V<70–85` DAN `S<80–100`; sesuaikan dari
  sampel outline asli — outline navy bisa `S=105–116` (mata `#181E2C`,
  headband `#2A3549`), maka izinkan pengecualian hue navy `190<H<250,
  S<130` sambil tetap `V<85`. Shadow merah/biru/cokelat tua (`V>85`
  atau `S` tinggi non-navy) wajib 100% tinggal di fills. Lalu
  morphological close ringan ~1px native (dilasi→erosi) menyambung
  garis putus, hapus komponen lebar padat bukan garis (di 4×: area
  >3000, sisi bbox terkecil >48, rasio isi >0,30), trace binary
  (Potrace `turdsize` 8–15 bila ada, else vtracer binary speckle
  setara) 1 warna solid seragam (mis. `#222230`), kurva Bezier mulus.
  Jangan gabung outline jadi satu path raksasa bila merusak urutan lukis.
- Karakter rambut kuning/terang: kuantisasi per karakter dinaikkan
  (mis. 36 warna) + `layer_difference` rapat (8) agar highlight kuning
  tidak tergabung bg krem/putih; `color_precision` vtracer jangan >8
  (10 terbukti meruntuhkan clustering jadi 6 path).
- Layer bawah `fills`: kuantisasi warna PER KARAKTER mandiri (8–12 warna
  solid target; naikkan bila detail khas hilang, catat), vtracer
  `colormode=color, hierarchical=stacked, mode=spline, filter_speckle=1`
  (diskala upscale), `color_precision=8`. Fills sedikit melebar (underfill
  terbalik: warna isi menjangkau bawah outline) agar tidak ada celah putih.
- Tumpuk outline tepat di atas fills, susun grid posisi asli,
  grup `char-N/fills` + `char-N/outline`.
### Gaya flat / poster — Hybrid Rebuild
- `geometric_ui`: deteksi primitif (OpenCV bila ada, else ukur bbox manual)
  → rebuild `<rect rx>`, `<circle>`, `<line>`, frame scalloped satu
  `<path>`/`<mask>` parametrik tunggal tanpa titik artefak; kunci tengah
  bbox Stage A. Langsung ke FigCraft MCP bila aktif dan diminta.
- `organic_art`: vtracer + svgo ringan saja; tanpa kuantisasi global,
  tanpa hapus micro-path global. Detail mikro (kartu pos, prangko) trace
  terpisah resolusi tinggi bila melebur.
- `editable_text`: pasang ulang `<text>` asli tepat tengah bbox, weight
  rounded-bold (Fredoka/Nunito/Poppins) bila aslinya tebal, lebar dikunci
  (scaleX bila textLength diabaikan renderer).
- `brand_logo`: path trace resolusi tinggi, tidak pernah teks.

## Stage F — Optional AI Vector Refiner [CUDA ≥12GB]
Hanya bila GPU NVIDIA CUDA ≥12GB terdeteksi DAN diminta eksplisit:
DiffVG (optimasi Bezier dari SVG awal) / StarVector / OmniSVG.
Apple Silicon/non-CUDA: lewati otomatis ke Stage E tanpa error.
Jangan download model berat bila hardware tidak mendukung.

## Susunan layer FigCraft-ready
Output `./output/vector/<nama-aset>.svg`, grup rapi: `bg`, `char-1/fills`,
`char-1/outline`, …, `organic_art`, `geometric_ui`, `brand_logo`,
`editable_text`. Urutan lukis stacked dipertahankan; transform scale untuk
skala, jangan skala angka path relatif (akumulasi pembulatan merusak fill);
delta path relatif wajib ≥2 desimal.

## Mode
- `extract-vector-spec`: Stage A → vector_style_spec.json.
- `solid-character-sheet`: Stage C→D→E 2-layer per karakter.
- `solid-poster-hybrid`: Stage A→B→C→D→E hybrid.
- `figcraft-build`: layer bersih + primitive ke FigCraft MCP (fallback .svg).
- `ai-vectorize`: Stage F opsional CUDA ≥12GB.
Alias lama `svg-generate` = organic_art Stage E saja.

## Status tools VM (terverifikasi 28 Des 2026)
Venv: `~/workspace/ignite-branding/.venv-vector/` (torch 2.7.1+cpu — jangan naik ke 2.16, `torch.jit.script` hilang dan SAM2/IOPaint rusak). Binary: `~/workspace/tools/`.
- Potrace 1.16 (apt) — outline binary turdsize 8–15, smoke SVG ok.
- OpenCV headless 5.1.0 — cv2.inpaint Telea ok.
- rembg 2.0.98 + onnxruntime 1.32, model u2netp 4,4MB terunduh, alpha ok. isnet-anime 168MB belum lengkap (download lambat) — unduh saat perlu.
- OCR tesseract 5.3.4 + pytesseract 0.3.13 — baca JoyCat ok.
- Real-ESRGAN ncnn-vulkan v0.2.5.0 + model realesrgan-x4plus-anime di ~/workspace/tools/realesrgan-ncnn-vulkan; tanpa GPU pakai Mesa llvmpipe: WAJIB `-g 0 -t 64`, 200→800px ±65 dtk. Tile default macet.
- SAM 2 sam2 1.1.0 + checkpoint sam2.1_hiera_tiny.pt 149MB di ~/workspace/tools/sam2; CPU predict 206×280 ±16 dtk.
- LaMa/IOPaint 1.6.0 + big-lama.pt 197MB; `iopaint run --model lama --device cpu` 368×460 ±16 dtk. Gradio tidak dipasang (UI saja), Pillow pin diabaikan.
- Catatan install: pip butuh TMPDIR+PIP_CACHE_DIR di workspace (/tmp hanya 512MB); sam2/iopaint install --no-deps --no-build-isolation (SAM2_BUILD_CUDA=0) agar tidak menarik wheel CUDA GB-an.
