---
name: figcraft-design-system
description: "Fondasi design system di FigCraft: audit reuse, token/variable 3-tier primitive-semantic-component + modes, typography/effect styles, component/variant auto-layout, design language doc, organisasi halaman 00-04. Gunakan sebelum membangun UI/poster/carousel/brand di FigCraft MCP."
version: "1.0.0"
---

# FigCraft Design System — fondasi sebelum layout

Pasangan: `figcraft-layout-engine` (grid/auto-layout/reflow),
`figcraft-visual-critic` (screenshot self-review), skill `figcraft`
(MCP/CLI, prinsip inspeksi-dulu), aset vektor dari
`vector-style-figcraft` + `inverse-vector-engine` +
`color-gradient-precision`.

## Aturan command (anti-tebak)

Command ID di bawah terverifikasi FigCraft 0.21.0 via `list_commands`
(28 Des 2026): `variable.*` 24, `style.*` 10, `component.*` 25,
`layout.*` 7, `design.*` 5, `page.*` 9. Versi lain bisa berubah:
**wajib cek `list_commands` filter `variable|style|component|layout`
sebelum `run_command`/`batch` pertama**, baca params-nya, jangan
mengarang ID/parameter. Tool MCP: `list_commands`, `run_command`,
`batch`, `create_node`, `set_properties`, `inspect_document`,
`get_node`, `design_context`, `design_documents`,
`component_mappings`, `screenshot`, `save_file`.

## 1. Audit file sebelum membangun (reuse, bukan duplikasi)

Sebelum membuat token/style/komponen apa pun di dokumen existing:

1. `design_documents` — design-language doc + guideline library yang
   sudah dipakai file.
2. `inspect_document` (`depth`/`fields` terbatas) — halaman, komponen,
   variabel/style, konvensi penamaan existing. Ikuti konvensi itu.
3. `component_mappings` — komponen design ↔ kode yang sudah terpetakan.
4. `design_context` bila perlu paket lengkap variabel/style/komponen/
   font/aset + `missing`.

Variabel lokal kosong ≠ tidak ada design system. **Dilarang membuat
komponen/style kembar** dengan nama/nilai sama; pakai ulang, atau
perluas variant/property yang ada. Catat ID hasil audit; state tidak
persisten antar invokasi — teruskan ID eksplisit, jangan menebak ID.

## 2. Token & variable architecture (3-tier)

Detail skala + penamaan: `references/tokens_and_naming.md`.

- **Tier 1 Primitives** (nilai mentah, satu sumber): skala warna
  `brand/*`, `neutral/*`, `semantic/*`; spacing
  `4, 8, 12, 16, 20, 24, 32, 48, 64`; radius `0, 4, 8, 12, 16, 24, 9999`.
- **Tier 2 Semantic roles** (alias ke primitive, jangan duplikasi
  nilai mentah): `bg/canvas`, `bg/surface`, `bg/elevated`,
  `text/primary`, `text/secondary`, `text/inverse`, `border/subtle`,
  `action/primary`, `action/hover`,
  `status/success|warning|error`.
- **Tier 3 Component tokens** hanya bila komponen benar-benar butuh
  menyimpang dari semantic (mis. `button/primary/bg` alias
  `action/primary`).
- **Modes:** minimal `Light`/`Dark` atau `Brand-Default`/`Brand-Alt`.
  Semantic role yang sama, nilai primitive berbeda per mode — layout
  tidak berubah saat mode berganti.
- Command terverifikasi: `variable.createCollection`,
  `variable.addMode`, `variable.create`, `variable.set`,
  `variable.bind`, `variable.setMode`, `variable.list`,
  `variable.update`, `variable.renameMode`. Bind node ke variabel
  (`fill: {$var: id-atau-nama}` di `node.set`/`set_properties`),
  jangan hardcode hex bila token ada. Token sebelum hex, selalu.
- Scope spesifik per peran (warna latar tidak ditawarkan sebagai warna
  teks, dst.) bila engine mendukung; cek params `variable.create`.

## 3. Typography & effect styles

- Skala rapi: `display`, `h1`, `h2`, `h3`, `body-lg`, `body`,
  `label`, `caption` — tiap style pasangan `fontSize`, `lineHeight`,
  `fontWeight`, `letterSpacing` (tabel di tokens_and_naming.md).
  Maksimal 3 tingkat hierarki ukuran teks per frame sosial/poster
  (detail layout-engine).
- **Hanya font yang benar-benar terpasang.** Pantau field `warnings`
  dari `create_node`/`set_properties`; warning fallback font =
  temuan Major di visual-critic, bukan diabaikan. Jangan mengganti
  rounded-bold referensi dengan condensed/narrow sistem.
- Effect styles terkendali: `shadow/sm`, `shadow/md`, `shadow/lg`,
  `focus/ring`. Bayangan mengikuti satu key light global
  (human-color-gradient-layer-logic), bukan arah acak per komponen.
- Command: `style.create`, `style.apply`, `style.update`,
  `style.bind`, `style.list`, `style.detach`.

## 4. Component & variant discipline

Detail pola: `references/component_patterns.md`.

- Penamaan `Category/Component/Variant`:
  `Button/Primary/Default`, `Badge/Status/Success`, `Card/Post/4x5`.
  State/ukuran = variant dalam satu set (`Property=value`), bukan
  komponen terpisah; perbedaan antar-salinan = component property.
- **Auto-Layout wajib di dalam komponen** (`layout.add` /
  `layout: vertical|horizontal|grid`, `gap`, `padding`, `mainAlign`,
  `crossAlign`); `sizingH`/`sizingV` benar: `hug` badge/button/pill,
  `fill` teks/kontainer responsif, `fixed` hanya artboard/ikon/avatar.
  Sizing HUG/FILL hanya valid setelah node masuk parent auto-layout.
- `constraints` tahan resize; uji komponen di lebar sempit + lebar
  sebelum dinyatakan selesai.
- Properti komponen dibatasi yang benar-benar berubah: teks, ikon,
  state, ukuran. Override teks instance lewat properti, bukan edit
  karakter langsung.
- Command: `component.create`, `component.createSet`,
  `component.combineVariants`, `component.addVariant`,
  `component.addProperty`, `component.bindProperty`,
  `component.properties`, `component.list`.

## 5. Design Language Doc (in-file)

Satu layer Markdown di halaman `00-Foundations` (node `document`
dengan `markdown`, atau teks terstruktur): tujuan visual, voice &
tone, palet inti + peran, aturan spacing/radius, skala tipografi,
daftar komponen + kapan memakai tiap komponen, larangan (anti-pattern
brand). Doc ini dibaca agen berikutnya via `design_documents` —
tulis untuk agen, bukan dekorasi. Perbarui doc tiap token/komponen
berubah; doc basi lebih berbahaya daripada tidak ada doc.

## 6. Organisasi halaman standar

- `00-Foundations` — variables, colors, typography, design doc.
- `01-Components` — master components & variants.
- `02-Templates` — layout dasar multi-format.
- `03-Drafts` — eksplorasi (tidak dicampur final).
- `04-Final` — aset siap export/handoff.

Halaman existing dengan konvensi lain: ikuti konvensi file, jangan
rename massal tanpa persetujuan. Command: `page.add`, `page.rename`,
`page.list`.

## Gerbang selesai fondasi

Audit reuse tercatat → token 3-tier + modes ter-bind (bukan hex
lepas) → typography/effect styles tanpa warning font → komponen
auto-layout tahan resize → design doc in-file → halaman 00–04 rapi →
lanjut `figcraft-layout-engine`, tutup `figcraft-visual-critic`.
Mutasi sekuensial satu dokumen, `batch` satu undo step, error dibaca
bukan retry buta.
