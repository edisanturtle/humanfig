---
name: illustration-style-clone
description: "Ekstrak gaya ilustrasi/poster referensi menjadi style_spec.json dan JSON prompt terstruktur multi-reference untuk menghasilkan karya orisinal satu sistem. Mode style-spec, variable-template, dan generate-ready; cek brand/design project sebelum meminta palet."
version: "1.0.0"
---

# Illustration Style Clone — grammar gaya, isi orisinal

Gabungan sintesis kata sendiri dari metode `poster-style-transfer`
(grammar poster, hard/soft/must-replace, fidelity rubric),
image-generation terstruktur multi-reference ala deer-flow (JSON prompt,
referensi berperan, negative prompt, aspect ratio), dan design
brand/token/icon/logo ala ui-ux-pro-max (token per peran, konsistensi
brand, routing deliverable). Upstream hanya dibaca sebagai referensi;
script/provider upstream tidak dijalankan oleh skill ini.

Yang dikloning adalah **sistem gaya**, bukan subjek, karakter, logo,
simbol khas, komposisi persis, atau copy referensi. Hasil harus terasa
satu keluarga sistem dengan referensi, tetapi isinya milik tema/brand
target.

## Cek brand dulu

Sebelum meminta palet atau token ke user, cek berurutan bila ada:
`.agents/brand.md`, `.agents/design.md`, `brand.md`, `design.md`,
`docs/brand-guidelines.md`, `assets/design-tokens.json`, dan
`assets/design-tokens.css`. Token brand yang ditemukan mengisi peran
palet; palet referensi hanya mengisi peran yang belum ditentukan.
Catat sumber tiap token. Jangan mengarang warna brand, logo, jadwal,
harga, slogan resmi, atau endorsement.

## Tiga mode

1. **`style-spec`** — analisis referensi menjadi `style_spec.json`.
   Jangan generate bila user hanya minta spec/arsip.
2. **`variable-template`** — keluarkan template reusable dengan variabel
   `{{subject}}`, `{{pose}}`, `{{mood}}`, `{{background}}`, dan
   `{{aspect_ratio}}`, plus variabel tambahan hanya bila perlu.
3. **`generate-ready`** — keluarkan JSON prompt terstruktur siap pakai
   untuk generator gambar yang user pilih, lengkap dengan peran tiap
   referensi, negative prompt, dan aspect ratio. Skill ini tidak
   memanggil provider/script berbayar sendiri; eksekusi generasi hanya
   melalui kemampuan yang user setujui di harness tersebut.

## `style_spec.json` wajib

```json
{
  "meta": {
    "name": "nama-gaya",
    "source_scope": "referensi/kategori/era yang dianalisis",
    "target_brand": "brand target",
    "token_sources": []
  },
  "line_work": {
    "type": "none|monoline|variable-width|brush|technical-thin",
    "primary_width": "relatif terhadap kanvas",
    "cap_join": "round|square|bevel|miter",
    "behavior": "kontinu, putus, crop, overlap, atau outline selektif"
  },
  "shading_model": {
    "type": "flat|cel-2-tone|cel-3-tone|gradient|duotone|halftone|painterly",
    "shadow_shape": "hard|soft|offset|none",
    "highlight": "peran dan lokasi highlight"
  },
  "color_palette": {
    "background": "#000000",
    "primary": "#000000",
    "secondary": "#000000",
    "accent": "#000000",
    "outline": "#000000",
    "shadow": "#000000",
    "highlight": "#FFFFFF",
    "area_ratio": {"background": 0.65, "primary": 0.2, "secondary": 0.1, "accent": 0.05}
  },
  "lighting": {
    "direction": "kiri-atas|kanan-atas|frontal|backlight|none",
    "quality": "keras|lembut|datar|dramatis",
    "grounding": "bayangan kontak|garis tanah|melayang disengaja"
  },
  "texture_grain": {
    "type": "none|film-grain|riso|halftone|paper|dot-grid|grid",
    "intensity": "rendah|sedang|tinggi",
    "coverage": "seluruh permukaan|subjek saja|latar saja"
  },
  "composition_rules": {
    "archetype": "tipografi-led|karakter-led|ilustrasi-led|editorial-grid|simbol-minimal",
    "grid": "keluarga grid, margin, zona utama relatif",
    "hero": "skala, crop, sudut pandang, layering",
    "negative_space": "peta ruang kosong dan jalur baca",
    "typography": "kategori, skala relatif, alignment, perilaku line-break",
    "density": "sparse|medium|dense"
  },
  "hard_locks": ["aturan yang wajib konsisten antar karya"],
  "soft_locks": ["aturan yang boleh beradaptasi"],
  "replace_content": ["subjek/logo/copy/simbol referensi yang wajib diganti"]
}
```

Ukur relatif terhadap kanvas. Banyak referensi: tentukan mana yang
mengontrol layout, line work, hero, warna, dan finishing; jangan
merata-ratakan kontradiksi diam-diam. Folder besar dipisah per
kategori/era yang relevan.

## JSON prompt terstruktur + multi-reference

Mode `generate-ready` mengeluarkan JSON, bukan paragraf prompt bebas:

```json
{
  "subject": "{{subject}}",
  "pose": "{{pose}}",
  "mood": "{{mood}}",
  "background": "{{background}}",
  "aspect_ratio": "{{aspect_ratio}}",
  "style": "ringkasan grammar dari style_spec.json",
  "composition": "grid, hero, ruang negatif, jalur baca",
  "lighting": "arah dan kualitas cahaya dari spec",
  "color_palette": "HEX per peran + rasio area",
  "texture_grain": "jenis, intensitas, cakupan",
  "references": [
    {"id": "Image 1", "role": "style|composition|subject|palette", "use": "yang dipinjam", "do_not_copy": "yang wajib diganti"}
  ],
  "negative_prompt": "logo referensi, karakter referensi, copy referensi, watermark, huruf acak, warna di luar palet, anatomi rusak",
  "technical": {"aspect_ratio": "{{aspect_ratio}}", "detail_level": "sesuai spec"}
}
```

Tiap referensi punya satu peran utama. Referensi gaya tidak boleh
menyelundupkan identitasnya; referensi subjek tidak boleh mengubah
grammar gaya. Copy persis lebih aman dirender sebagai teks deterministik
di FigCraft/editor daripada diserahkan ke generator raster.

## Brand, token, ikon, logo

- Token warna/tipografi/radius/spacing berasal dari brand target;
  referensi memberi relasi dan rasio, bukan identitas.
- Ikon/logo turunan mengikuti grid, stroke, dan palet yang sama;
  uji ukuran kecil dan satu warna sebelum final.
- Deliverable dibedakan: poster, ilustrasi spot, ikon, logo, banner,
  atau social photo; jangan memakai satu resep untuk semua ukuran.

## Verifikasi

Skor fidelity terhadap sistem referensi: komposisi 25, line/shading
20, hero/mekanisme visual 20, relasi warna 15, tipografi/bahasa grafis
10, tekstur/finishing 10. Target ≥85/100; tolak bila komposisi,
line/shading, atau hero <70. Cek terpisah: isi orisinal, tidak ada
logo/karakter/copy referensi, palet sesuai token, dan hasil selaras
dengan frame/sistem desain target bila dipakai dalam seri.
