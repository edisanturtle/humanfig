# Skema brand_spec.json

Lokasi: `brands/<slug-brand>/brand_spec.json` (+ aset logo di
`brands/<slug-brand>/logo/`). Satu folder per brand, terisolasi.

```json
{
  "slug": "contoh-brand",
  "identity": {
    "name": "", "tagline": "", "voice_tone": "",
    "url": "", "contact": ""
  },
  "logo_rules": {
    "master_horizontal": "logo/horizontal.svg",
    "master_icon": "logo/icon.svg",
    "variants": ["dark", "light"],
    "clear_space": "1x tinggi ikon",
    "min_size_px": 24,
    "forbidden": ["stretch", "recolor sembarangan",
                  "ganti font sistem", "border/chip"]
  },
  "color_palette": {
    "primary": ["#000000"], "secondary": [], "accent": [],
    "neutral_surface": ["#FFFFFF"], "neutral_text": ["#111111"],
    "ratio_60_30_10": "60 permukaan, 30 pendukung, 10 aksen"
  },
  "typography": {
    "display": {"family": "", "weights": [], "fallback": ""},
    "heading": {"family": "", "weights": [], "fallback": ""},
    "body": {"family": "", "weights": [], "fallback": ""},
    "label": {"family": "", "weights": [], "fallback": ""}
  },
  "visual_style": {
    "illustration": "", "photography": "",
    "corner_radius": "", "shadow": "", "stroke_weight": ""
  }
}
```

Aturan isi:
- HEX format `#RRGGBB` (validator menolak selain itu).
- Font hanya yang terpasang/terverifikasi; fallback lokal dicatat,
  pantau `warnings` create_node/set_properties.
- Field fakta tak diketahui: kosong atau `PERLU KONFIRMASI`.
  Dilarang mengarang kontak, jadwal, testimoni, statistik.
- Logo master = file vektor asli; wordmark tidak diketik ulang.
- Pasangan teks/permukaan utama dicek kontras ≥4.5:1 (teks
  normal) oleh validator; gagal = ubah pasangan, bukan turunkan
  standar diam-diam.
