#!/usr/bin/env python3
"""Validasi brand_spec.json: struktur, HEX, font, logo, kontras WCAG."""
import argparse, json, re, sys

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")

def lum(hexc):
    rgb = [int(hexc[i:i+2], 16)/255 for i in (1, 3, 5)]
    rgb = [c/12.92 if c <= 0.03928 else ((c+0.055)/1.055)**2.4 for c in rgb]
    return 0.2126*rgb[0] + 0.7152*rgb[1] + 0.0722*rgb[2]

def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    args = ap.parse_args()
    spec = json.load(open(args.spec))
    errors, warnings = [], []
    for key in ("slug", "identity", "logo_rules", "color_palette",
                "typography", "visual_style"):
        if key not in spec:
            errors.append(f"field hilang: {key}")
    ident = spec.get("identity", {})
    if not ident.get("name"):
        errors.append("identity.name kosong")
    for f in ("url", "contact"):
        if not ident.get(f):
            warnings.append(f"identity.{f} kosong (jangan karang)")
    logo = spec.get("logo_rules", {})
    if not (logo.get("master_horizontal") or logo.get("master_icon")):
        errors.append("logo master tidak dinyatakan")
    if not logo.get("forbidden"):
        warnings.append("logo_rules.forbidden kosong")
    if not logo.get("clear_space"):
        warnings.append("logo clear_space tidak dinyatakan")
    pal = spec.get("color_palette", {})
    all_hex = []
    for group, colors in pal.items():
        if isinstance(colors, list):
            for c in colors:
                if not HEX.match(str(c)):
                    errors.append(f"HEX tidak valid {group}: {c}")
                else:
                    all_hex.append(c)
    if not pal.get("primary"):
        errors.append("color_palette.primary kosong")
    typo = spec.get("typography", {})
    for role in ("display", "heading", "body", "label"):
        t = typo.get(role, {})
        if not t.get("family"):
            warnings.append(f"typography.{role}.family kosong")
        elif not t.get("fallback"):
            warnings.append(f"typography.{role} tanpa fallback lokal")
    pairs = []
    for surf in pal.get("neutral_surface", []):
        for txt in pal.get("neutral_text", []):
            if HEX.match(surf) and HEX.match(txt):
                r = contrast(txt, surf)
                pairs.append((txt, surf, round(r, 2)))
                if r < 4.5:
                    errors.append(f"kontras teks {txt} di {surf} "
                                  f"{r:.2f}:1 < 4.5:1")
    print(f"brand: {spec.get('slug','?')} | warna valid: {len(all_hex)}")
    for txt, surf, r in pairs:
        print(f"  kontras {txt} di {surf}: {r}:1 "
              f"{'PASS' if r >= 4.5 else 'FAIL'}")
    for w in warnings:
        print(f"  PERINGATAN: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    print("HASIL:", "GAGAL" if errors else "LOLOS",
          f"({len(errors)} error, {len(warnings)} peringatan)")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
