---
name: color-gradient-precision
description: "Pengenalan warna perseptual super tajam (Oklab/CIELAB + Delta E, core-interior sampling) dan duplikasi gradasi hyper-realistis (multi-stop linear/radial fitting, dekomposisi base-gradient/shadow-blend/specular-rim FigCraft-compatible, QA Delta E error map) sebagai pendamping vector-style-figcraft + inverse-vector-engine untuk ilustrasi vektor rich-gradient, plus human-color-gradient-layer-logic v1.1 (hue shifting, single key light, anti-muddy midtone, layering anatomi)."
version: "1.1.0"
---

# Color Gradient Precision v1.1 — Perceptual Color, Hyper-Real Gradient & Human Logic

Skill pendamping `vector-style-figcraft` (v3) + `inverse-vector-engine`
(v2.3) untuk gaya ilustrasi vektor **hyper-realistis / rich-gradient**
(buah glossy, kulit, logam, kaca, kain lipat). Dipanggil **sebelum**
`organize_layers.py` dan pengiriman ke FigCraft MCP.

## Anti-regresi wajib

- Non-destruktif: jangan hapus/merusak `vector-style-figcraft`,
  `inverse-vector-engine`, `poster-style-transfer`,
  `illustration-style-clone`; backup `*.bak` sebelum menambah referensi.
- Filter outline tetap **HSV** (V rendah AND S rendah) agar shadow
  berwarna tidak masuk Layer Outline.
- Kuantisasi/palet **per objek/per karakter**, bukan global 16–23 warna.
- Dilarang hapus micro-path terproteksi (`text`, `brand_logo`,
  `ui_icons`, `postcard`, detail wajah/highlight).
- `LOGO ≠ TEXT`, Bounding-Box Lock, struktur 8-slot
  `organize_layers.py` (`01-cutline` s/d `08-ui-icons`) tetap berlaku.
- Dilarang mengukur kemiripan warna hanya dengan jarak RGB Euclidean.

## 1. Perceptual Color Recognition (Oklab/CIELAB + Delta E)

- Konversi sampling sRGB → **Oklab** (utama) / **CIELAB**; perhitungkan
  ICC profile bila ada di metadata PNG/JPG (`PIL.ImageCms`).
- **Core-interior sampling**: erosi mask objek 2–3 px dari tepi agar
  sampel bebas kontaminasi anti-aliasing/JPEG ringing.
- Warna dominan per region = **median/mode dalam ruang Lab**, bukan
  rata-rata RGB (mengkeruhkan warna).
- Satukan dua warna hanya bila `Delta E < 1.5–2.5`; mode `hyper-real`
  ambang lebih ketat `<= 1.0–1.5` (script: flat 2.5, illustration 2.0,
  hyper-real 1.25).

## 2. Color Role & Micro-Tone Classification

Setiap warna objek diklasifikasikan ke peran pencahayaan:
`base-albedo` (utama), `core-shadow`/`ambient-occlusion` (L* turun +
hue shift alami warm→cool / cool→warm), `reflected-light` (pantulan
tepi bayangan), `highlight`/`specular` (L* tinggi, saturasi rendah),
`accent-micro` (kontras tinggi kecil: iris, bintik cahaya, rim light —
wajib dikunci must-keep, sambungkan ke `--must-keep-colors` v2.1).

## 3. Multi-Stop Gradient Axis & Curve Fitting

Uji tipe permukaan dengan residual RMSE Delta E dalam ruang Lab:
1. `solid` — variansi Delta E rendah.
2. `linear-multistop` — sumbu PCA/gradien spasial `dL*/dx, dL*/dy`,
   **3–8 stops** di titik infleksi (bukan hanya start-end),
   `<linearGradient>` `objectBoundingBox`/`userSpaceOnUse`.
3. `radial-multistop` — pusat terang/gelap `cx,cy,r` + `fx,fy` bila
   kilap bergeser, **3–8 stops**.
4. `conic-or-freeform` — residual linear & radial masih tinggi
   (RMSE Delta E > ~6) → dekomposisi modul 4 / mesh-patches.

## 4. Hyper-Real Gradient Decomposition (FigCraft-Compatible)

`<meshgradient>` SVG 2 belum universal → tumpukan layer FigCraft:
1. `<g id="<obj>__base-gradient">` gradasi dasar multi-stop.
2. `<g id="<obj>__shadow-blend">` radial transparan →
   `stop-opacity="0"` di dalam `<clipPath>` bentuk objek.
3. `<g id="<obj>__specular-rim">` highlight/rim tajam, opacity terukur.
4. Opsional `--mesh-patches`: Voronoi/Delaunay gradient patches atau
   soft clipped radial ellipses blur minimal.
ID defs semantik unik: `grad-skin-base`, `grad-metal-rim-01`, dst.

## 5. Gradient QA & Delta E Error Map

Render ulang SVG→PNG, hitung peta Delta E vs referensi: laporkan
**Mean ΔE**, **P95 ΔE**, area banding/meleset, saran tambah stop atau
pecah layer radial. Target praktis hyper-real: Mean ΔE < 3 pada area
gradasi murni (di luar detail/specular terpisah); bila P95 tinggi
karena specular/detail, pisahkan ke layer specular-rim, jangan
memaksa satu gradient menelan semuanya.

## Script

`scripts/analyze_color_gradient.py` (numpy+Pillow; cv2/scipy bila ada,
fallback numpy murni untuk konversi Oklab/CIELAB):

```bash
python3 scripts/analyze_color_gradient.py --input <gambar> \
  [--mask <mask>] --output-json <spec.json> [--output-defs <defs.svg>] \
  --mode flat|illustration|hyper-real --max-stops 8 \
  [--preview-error <delta_e_map.png>]
```

Output: palet HEX + peran, tipe gradasi terpilih + kandidat RMSE,
stops (offset/stop-color/stop-opacity) + geometri, Mean/P95 ΔE,
snippet `<defs>` siap tempel, preview asli|rekonstruksi|error map.

## Integrasi pipeline

`poster-style-transfer`/`illustration-style-clone` →
**`color-gradient-precision`** (palet perseptual + gradient spec) →
`inverse-vector-engine` v2.3 (graph/primitive/cutline/layer/pen-tool) →
`vector-style-figcraft` v3 → FigCraft. Untuk flat/cel-shading murni,
skill ini opsional; untuk rich-gradient, wajib sebelum tracing final.

## v1.1 — human-color-gradient-layer-logic

Intuisi desainer manusia di atas perhitungan Oklab/Delta E. Detail:
`references/human_color_gradient_layer_logic.md`. Ditautkan ke
layering `inverse-vector-engine` v2.3 (clip-mask, 8-slot,
organize_layers terakhir).

1. **Human color** — shadow/highlight hue-shift mengikuti
   temperatur cahaya (hangat→shadow dingin/highlight krem;
   dingin→shadow hangat/highlight sian pucat), bukan L* lurus ke
   hitam/putih. Hindari `#000000`/`#FFFFFF` mentah kecuali eksplisit
   (logo B/W, cutline): pakai tinted dark (`#1E1B29`, `#222230`) dan
   off-white scene. Hierarki 60–30–10: background/shadow lebih
   tenang dari fokus (wajah/mata/CTA). Shared ambient tint seragam
   ke semua objek satu scene.
2. **Human gradient** — kunci satu key light global sebelum gradient
   per objek; base/cast/rim searah. Anti-muddy midtone: sisipkan
   stop tengah Oklab chroma naik untuk warna jauh di roda warna.
   Form shadow lembut multi-stop, cast/AO hard edge/gradasi pendek.
   Glow/rim/bounce = overlay transparan stop-opacity ±0.35→0
   ter-clip, mudah direvisi di FigCraft.
3. **Human layering** — grup anatomi/makna (`cat/head`,
   `mailbox/body`), bukan warna (`all-blue-shapes`). Sub-layer baku
   bawah→atas: `__base-fill` (occlusion-first, sumber clip) →
   `__base-gradient` → `__shadows` (multiply, ter-clip) →
   `__highlights-rim` (screen/opacity rendah, ter-clip) →
   `__details` (stroke centerline) → `__outline` (HSV teratas).
   Mood atmosferik di `09-global-lighting` terpisah; shadow/highlight
   opacity/blend + defs terstruktur (`grad-<obj>-base`,
   `grad-key-light`) agar recolor base tetap serasi.
