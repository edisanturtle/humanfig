# Tokens & Naming — figcraft-design-system

## Skala primitive (Tier 1)

Warna: tangga per keluarga, mis. `brand/50…900`, `neutral/50…950`,
`semantic/success|warning|error/info` + tangga secukupnya. Nilai
persis dari brand/referensi terukur (color-gradient-precision:
Oklab/Delta E, core-interior sampling) — jangan mengarang hex brand.
Spacing: `space/1=4, 2=8, 3=12, 4=16, 5=20, 6=24, 8=32, 12=48,
16=64`. Radius: `radius/none=0, sm=4, md=8, lg=12, xl=16, 2xl=24,
full=9999`. Stroke bila perlu: `stroke/hairline=1, base=1.5,
strong=2.5` (selaras stroke grammar human-craft-and-qa).

## Semantic roles (Tier 2, alias primitive)

| Role | Light (contoh peran) | Dark |
|---|---|---|
| `bg/canvas` | neutral terang | neutral gelap bernuansa |
| `bg/surface` | di atas canvas | satu tingkat lebih terang dari canvas |
| `bg/elevated` | kartu/modal | lebih terang lagi + shadow |
| `text/primary` | neutral gelap | neutral terang |
| `text/secondary` | kontras ≥4.5:1 tetap | idem |
| `text/inverse` | di atas action/brand | idem |
| `border/subtle` | garis pemisah tenang | idem |
| `action/primary` | brand utama | brand disesuaikan kontras |
| `action/hover` | satu langkah lebih gelap/terang | idem |
| `status/success|warning|error` | semantic + teks pendamping | idem |

Hindari `#000000`/`#FFFFFF` mentah kecuali eksplisit: tinted dark
(mis. `#1E1B29`, `#222230`) dan off-white sesuai temperatur scene.
Hierarki 60–30–10: bg/shadow saturasi tenang, fokus (wajah/CTA/
judul) paling jenuh. Shared ambient tint satu scene.

## Modes

`Light`/`Dark` atau `Brand-Default`/`Brand-Alt` sebagai mode
collection (`variable.addMode`, `variable.setMode`). Uji kedua mode
dengan screenshot (visual-critic): kontras teks ≥4.5:1, large/UI
≥3:1 di kedua mode — mode gelap bukan sekadar invert.

## Typography scale (pasangan wajib)

| Style | fontSize | lineHeight | weight | letterSpacing |
|---|---|---|---|---|
| display | 48–72 | 1.05–1.1 | 700–800 | -0.02em |
| h1 | 36–48 | 1.1–1.15 | 700 | -0.015em |
| h2 | 28–32 | 1.15–1.2 | 700 | -0.01em |
| h3 | 20–24 | 1.2–1.25 | 600–700 | -0.005em |
| body-lg | 18 | 1.4–1.5 | 400–500 | 0 |
| body | 16 | 1.45–1.6 | 400 | 0 |
| label | 13–14 | 1.3 | 600 | +0.02em |
| caption | 12 | 1.35 | 400–500 | +0.01em |

Skala di atas titik awal UI; poster/sosial diskalakan proporsional
terhadap lebar kanvas (layout-engine), rasio antar tingkat dipertahankan.
ALL-CAPS kecil: tracking +0.02…+0.06em. Headline besar: -0.01…-0.03em.
Cegah orphan/widow. Font hanya yang terpasang; pantau `warnings`.

## Effect styles

`shadow/sm` (y1 blur2, opacity rendah), `shadow/md` (y4 blur12),
`shadow/lg` (y12 blur32), `focus/ring` (stroke 2px action + offset).
Satu arah key light global untuk semua shadow. Effect adalah style
(`style.create`), bukan nilai lepas per node.

## Penamaan

Token: `keluarga/peran` atau `keluarga/tangga`, kebab-case, tanpa
spasi, tanpa nama warna mentah di semantic (`text/primary`, bukan
`text/black`). Style: `Kategori/Nama` (`Text/H1`, `Effect/Shadow-MD`
ikuti konvensi file). Komponen: `Category/Component/Variant`.
Halaman: `00-Foundations` … `04-Final`. ID node tidak ditebak;
nama layer bermakna anatomi/peran, bukan `Frame 123`.
