---
name: brand-kit-figcraft
description: "Brand kit FigCraft multi-brand terisolasi: brand_spec.json per brand (identity, logo rules LOGO≠TEXT, palet 60-30-10, typography, visual style), anti-kontaminasi antar brand, campaign template kit, sinkron design language doc 00-Foundations, validator brand_spec. Gunakan sebelum mendesain aset brand apa pun di FigCraft."
version: "1.0.0"
---

# Brand Kit FigCraft — spec dulu, desain kemudian

Pasangan: `figcraft-design-system` (token/komponen),
`figcraft-layout-engine` (preset/template), `figcraft-visual-critic`
(QA), `figcraft-export-handoff` (ekspor). Skema:
`references/brand_spec_schema.md`; template:
`references/campaign_templates.md`; validasi:
`scripts/validate_brand_kit.py`.

## Protokol wajib

1. **Muat spec eksplisit:** sebelum mendesain, baca
   `brands/<slug-brand>/brand_spec.json` brand yang diminta user.
   Tidak ada spec → buat dari fakta terverifikasi user/project,
   field tak diketahui dikosongkan/dilabeli `PERLU KONFIRMASI`,
   jangan karang kontak/jadwal/klaim.
2. **Anti-kontaminasi:** dilarang mencampur warna, font, logo,
   voice/tone antar brand dalam 1 dokumen. Satu dokumen = satu
   brand; multi-brand = file/halaman terpisah berlabel slug.
3. **Validasi:** jalankan `validate_brand_kit.py` (HEX, pasangan
   font, logo rules, kontras teks vs permukaan utama). Error =
   perbaiki spec dulu, bukan abaikan.
4. **Sinkron design doc:** ringkasan spec → layer Markdown
   Design-Language Document di `00-Foundations` agar terbaca
   `design_documents` semua agen. Spec JSON tetap sumber
   kebenaran; doc adalah cermin, perbarui keduanya bersama.
5. **Logo:** master SVG utuh (horizontal/icon, dark/light),
   clear space ≥1× tinggi ikon, ukuran minimum dicatat,
   dilarang stretch/recolor/font sistem (`LOGO ≠ TEXT`),
   tanpa border/chip kecuali spec menyatakan.
6. **Palet 60-30-10:** 60 permukaan/netral tenang, 30 warna
   brand pendukung, 10 aksen fokus. Teks di atas permukaan
   utama wajib lolos kontras WCAG (cek validator /
   `figcraft-visual-critic` contrast_check).
7. **Template dari kit**, bukan dari nol: pola di
   `campaign_templates.md` di halaman `02-Templates`, nama
   `Template/<Jenis>/<Rasio>`, auto-layout + safe area dari
   `figcraft-layout-engine`.
