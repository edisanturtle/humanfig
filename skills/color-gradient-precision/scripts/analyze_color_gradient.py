#!/usr/bin/env python3
"""Analisis warna perseptual (Oklab/CIELAB + Delta E) dan fitting gradasi
multi-stop untuk pipeline vector-style-figcraft + inverse-vector-engine.

Hanya butuh numpy + Pillow; cv2/scipy dipakai bila ada (erosi mask),
selain itu fallback numpy murni. Konversi sRGB<->Oklab/CIELAB
diimplementasikan sendiri (tanpa skimage) agar selalu jalan.

Contoh:
  python3 analyze_color_gradient.py --input blueberry.png \
      --output-json spec.json --output-defs defs.svg \
      --mode hyper-real --max-stops 8 --preview-error error.png
"""
import argparse, json, sys, time
import numpy as np
from PIL import Image

# ---------- konversi warna (numpy murni) ----------
def srgb_to_linear(rgb):
    rgb = rgb.astype(np.float64) / 255.0
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)

def linear_to_srgb255(lin):
    lin = np.clip(lin, 0.0, 1.0)
    srgb = np.where(lin <= 0.0031308, lin * 12.92,
                    1.055 * np.power(lin, 1 / 2.4) - 0.055)
    return np.clip(np.round(srgb * 255), 0, 255).astype(np.uint8)

_M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                [0.2119034982, 0.6806995451, 0.1073969566],
                [0.0883024619, 0.2817188376, 0.6299787005]])
_M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                [1.9779984951, -2.4285922050, 0.4505937099],
                [0.0259040371, 0.7827717662, -0.8086757660]])
_M1i, _M2i = np.linalg.inv(_M1), np.linalg.inv(_M2)

def rgb_to_oklab(rgb):
    lin = srgb_to_linear(rgb)
    lms = np.cbrt(lin @ _M1.T)
    return lms @ _M2.T

def oklab_to_rgb255(lab):
    lms = (lab @ _M2i.T) ** 3
    return linear_to_srgb255(lms @ _M1i.T)

_XYZ = np.array([[0.4124564, 0.3575761, 0.1804375],
                 [0.2126729, 0.7151522, 0.0721750],
                 [0.0193339, 0.1191920, 0.9503041]])
_WHITE = np.array([0.95047, 1.0, 1.08883])

def rgb_to_cielab(rgb):
    xyz = (srgb_to_linear(rgb) @ _XYZ.T) / _WHITE
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16,
                     500 * (f[..., 0] - f[..., 1]),
                     200 * (f[..., 1] - f[..., 2])], axis=-1)

def delta_e_oklab(a, b):
    """Delta E pendekatan: jarak Oklab x100 (skala mirip CIE76)."""
    return np.linalg.norm((a - b) * 100.0, axis=-1)

def hex_of(rgb255):
    return "#%02X%02X%02X" % tuple(int(v) for v in rgb255[:3])

# ---------- mask & core-interior sampling ----------
def erode(mask, px=3):
    try:
        import cv2
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
        return cv2.erode(mask.astype(np.uint8), k) > 0
    except Exception:
        try:
            from scipy.ndimage import binary_erosion
            return binary_erosion(mask, iterations=px)
        except Exception:
            m = mask.copy()
            for _ in range(px):
                m[1:-1, 1:-1] &= (m[:-2, 1:-1] & m[2:, 1:-1] &
                                  m[1:-1, :-2] & m[1:-1, 2:])
            return m

def auto_mask(rgb):
    """Non-background: beda dari warna sudut dominan (Delta E > 6)."""
    corners = np.concatenate([rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3),
                              rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    bg = np.median(rgb_to_oklab(corners), axis=0)
    return delta_e_oklab(rgb_to_oklab(rgb), bg) > 6.0

# ---------- palet perseptual + peran ----------
def extract_palette(oklab, mask, thresh, max_colors=24):
    pts = oklab[mask]
    if len(pts) > 60000:
        pts = pts[np.random.default_rng(7).choice(len(pts), 60000, replace=False)]
    # bin kasar dulu agar greedy merge cepat
    keys = np.round(pts / 0.01).astype(int)
    _, idx, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    centers = np.zeros((len(counts), 3))
    for i in range(3):
        centers[:, i] = np.bincount(idx, weights=pts[:, i]) / counts
    order = np.argsort(-counts)
    centers, counts = centers[order], counts[order]
    merged = []  # [center, count]
    for c, n in zip(centers, counts):
        hit = None
        for m in merged:
            if delta_e_oklab(c, m[0]) < thresh:
                hit = m; break
        if hit is None:
            merged.append([c.copy(), int(n)])
        else:
            hit[0] = (hit[0] * hit[1] + c * n) / (hit[1] + n); hit[1] += int(n)
    merged.sort(key=lambda m: -m[1])
    total = sum(m[1] for m in merged)
    out = []
    base_c = merged[0][0]
    for i, (c, n) in enumerate(merged[:max_colors]):
        rgb = oklab_to_rgb255(c[None])[0]
        L, a, b = c
        chroma = float(np.hypot(a, b)); share = n / total
        if L > 0.92 and chroma < 0.05: role = "highlight/specular"
        elif share < 0.01 and delta_e_oklab(c, base_c) > 25: role = "accent-micro (must-keep)"
        elif i == 0: role = "base-albedo"
        elif L < base_c[0] - 0.08: role = "core-shadow/ambient-occlusion"
        elif L > 0.80: role = "highlight/specular"
        elif L > base_c[0] + 0.08: role = "reflected-light"
        else: role = "midtone"
        out.append({"hex": hex_of(rgb), "oklab": [round(float(v), 4) for v in c],
                    "share": round(float(share), 4), "role": role})
    return out

# ---------- fitting gradasi ----------
def stops_from_bins(t, oklab_pts, max_stops):
    edges = np.quantile(t, np.linspace(0, 1, max_stops + 1))
    edges[0], edges[-1] = -1e-9, 1 + 1e-9
    stops = []
    for i in range(max_stops):
        sel = (t >= edges[i]) & (t < edges[i + 1])
        if sel.sum() < 5: continue
        med = np.median(oklab_pts[sel], axis=0)  # median Lab, bukan mean RGB
        stops.append((float(np.median(t[sel])), med))
    # buang stop nyaris identik (Delta E < 1.0)
    pruned = []
    for off, c in stops:
        if pruned and delta_e_oklab(c, pruned[-1][1]) < 1.0: continue
        pruned.append((off, c))
    return pruned

def predict_from_stops(t, stops):
    offs = np.array([s[0] for s in stops]); cols = np.array([s[1] for s in stops])
    tc = np.clip(t, offs[0], offs[-1])
    return np.stack([np.interp(tc, offs, cols[:, i]) for i in range(3)], axis=-1)

def fit_gradients(rgb, mask, max_stops):
    h, w = mask.shape
    ys, xs = np.nonzero(mask)
    pts = rgb_to_oklab(rgb[mask])
    coords = np.stack([xs / max(w - 1, 1), ys / max(h - 1, 1)], axis=1)
    if len(pts) > 80000:
        sel = np.random.default_rng(7).choice(len(pts), 80000, replace=False)
        pts_s, coords_s = pts[sel], coords[sel]
    else:
        pts_s, coords_s = pts, coords
    results = {}
    # solid
    med = np.median(pts_s, axis=0)
    results["solid"] = {"rmse_de": float(np.sqrt(np.mean(delta_e_oklab(pts_s, med) ** 2))),
                        "stops": [(0.0, med), (1.0, med)], "geometry": {}}
    # linear: sumbu PCA berbobot variansi L
    cen = coords_s.mean(0)
    cov = np.cov((coords_s - cen).T, aweights=np.abs(pts_s[:, 0] - pts_s[:, 0].mean()) + 0.01)
    evals, evecs = np.linalg.eigh(cov)
    axis = evecs[:, -1]
    t = (coords_s - cen) @ axis
    t = (t - t.min()) / max(float(np.ptp(t)), 1e-9)
    stops = stops_from_bins(t, pts_s, max_stops)
    pred = predict_from_stops(t, stops)
    p0, p1 = cen + axis * ((coords_s - cen) @ axis).min(), cen + axis * ((coords_s - cen) @ axis).max()
    results["linear-multistop"] = {
        "rmse_de": float(np.sqrt(np.mean(delta_e_oklab(pts_s, pred) ** 2))),
        "stops": stops,
        "geometry": {"x1": round(float(p0[0]), 4), "y1": round(float(p0[1]), 4),
                     "x2": round(float(p1[0]), 4), "y2": round(float(p1[1]), 4)}}
    # radial: pusat = centroid piksel paling terang (kilap) bila kontras cukup
    bright = pts_s[:, 0] > np.quantile(pts_s[:, 0], 0.97)
    center = coords_s[bright].mean(0) if bright.sum() > 20 else cen
    d = np.linalg.norm(coords_s - center, axis=1)
    tr = d / max(d.max(), 1e-9)
    stops_r = stops_from_bins(tr, pts_s, max_stops)
    pred_r = predict_from_stops(tr, stops_r)
    results["radial-multistop"] = {
        "rmse_de": float(np.sqrt(np.mean(delta_e_oklab(pts_s, pred_r) ** 2))),
        "stops": stops_r,
        "geometry": {"cx": round(float(center[0]), 4), "cy": round(float(center[1]), 4),
                     "fx": round(float(center[0]), 4), "fy": round(float(center[1]), 4),
                     "r": round(float(d.max()), 4)}}
    # pilih: penalti kompleksitas kecil agar solid menang bila setara
    penalty = {"solid": 0.0, "linear-multistop": 0.15, "radial-multistop": 0.2}
    best = min(results, key=lambda k: results[k]["rmse_de"] + penalty[k])
    if results[best]["rmse_de"] > 6.0:
        best_note = "residual tinggi -> conic-or-freeform / mesh-patches disarankan"
    else:
        best_note = "residual dapat diterima"
    return results, best, best_note, (pts, coords)

def reconstruct(rgb, mask, kind, fit):
    h, w = mask.shape
    ys, xs = np.nonzero(mask)
    coords = np.stack([xs / max(w - 1, 1), ys / max(h - 1, 1)], axis=1)
    g = fit["geometry"]
    if kind == "solid":
        t = np.zeros(len(coords))
    elif kind == "linear-multistop":
        p0 = np.array([g["x1"], g["y1"]]); axis = np.array([g["x2"], g["y2"]]) - p0
        t = (coords - p0) @ axis / max(axis @ axis, 1e-9)
    else:
        t = np.linalg.norm(coords - [g["cx"], g["cy"]], axis=1) / max(g["r"], 1e-9)
    pred_ok = predict_from_stops(np.clip(t, 0, 1), fit["stops"])
    recon = rgb.copy()
    recon[mask] = oklab_to_rgb255(pred_ok)
    de = np.zeros(mask.shape)
    de[mask] = delta_e_oklab(rgb_to_oklab(rgb[mask]), pred_ok)
    return recon, de

def defs_snippet(kind, fit, gid="grad-object-base"):
    stops = "\n".join(
        f'      <stop offset="{off:.3f}" stop-color="{hex_of(oklab_to_rgb255(c[None])[0])}"/>'
        for off, c in fit["stops"])
    g = fit["geometry"]
    if kind == "radial-multistop":
        body = (f'    <radialGradient id="{gid}" cx="{g["cx"]}" cy="{g["cy"]}" '
                f'fx="{g["fx"]}" fy="{g["fy"]}" r="{g["r"]}" gradientUnits="objectBoundingBox">\n'
                f'{stops}\n    </radialGradient>')
    elif kind == "linear-multistop":
        body = (f'    <linearGradient id="{gid}" x1="{g["x1"]}" y1="{g["y1"]}" '
                f'x2="{g["x2"]}" y2="{g["y2"]}" gradientUnits="objectBoundingBox">\n'
                f'{stops}\n    </linearGradient>')
    else:
        body = f'    <!-- solid: {hex_of(oklab_to_rgb255(fit["stops"][0][1][None])[0])} -->'
    return f'<svg xmlns="http://www.w3.org/2000/svg">\n  <defs>\n{body}\n  </defs>\n</svg>\n'

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--mask")
    ap.add_argument("--output-json", required=True)
    ap.add_argument("--output-defs")
    ap.add_argument("--mode", choices=["flat", "illustration", "hyper-real"], default="hyper-real")
    ap.add_argument("--max-stops", type=int, default=8)
    ap.add_argument("--preview-error")
    args = ap.parse_args()
    t0 = time.time()
    img = Image.open(args.input).convert("RGB")
    rgb = np.asarray(img)
    if args.mask:
        mask = np.asarray(Image.open(args.mask).convert("L").resize(img.size)) > 127
    else:
        mask = auto_mask(rgb)
    core = erode(mask, 3)
    if core.sum() < 200:
        core = mask
    thresh = {"flat": 2.5, "illustration": 2.0, "hyper-real": 1.25}[args.mode]
    palette = extract_palette(rgb_to_oklab(rgb), core, thresh)
    results, best, note, _ = fit_gradients(rgb, core, args.max_stops)
    fit = results[best]
    recon, de = reconstruct(rgb, mask, best, fit)
    de_in = de[mask]
    spec = {
        "input": args.input, "mode": args.mode, "size": list(img.size),
        "mask_pixels": int(mask.sum()), "core_pixels": int(core.sum()),
        "delta_e_merge_threshold": thresh,
        "palette": palette,
        "gradient": {
            "type": best, "note": note, "geometry": fit["geometry"],
            "stops": [{"offset": round(float(o), 4),
                       "stop-color": hex_of(oklab_to_rgb255(c[None])[0]),
                       "stop-opacity": 1.0} for o, c in fit["stops"]],
            "candidates_rmse_de": {k: round(v["rmse_de"], 3) for k, v in results.items()},
        },
        "qa": {"mean_delta_e": round(float(de_in.mean()), 3),
               "p95_delta_e": round(float(np.quantile(de_in, 0.95)), 3),
               "max_delta_e": round(float(de_in.max()), 3)},
        "seconds": round(time.time() - t0, 2),
    }
    with open(args.output_json, "w") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
    if args.output_defs:
        with open(args.output_defs, "w") as f:
            f.write(defs_snippet(best, fit))
    if args.preview_error:
        heat = np.zeros((*mask.shape, 3), np.uint8)
        v = np.clip(de / 15.0, 0, 1)
        heat[..., 0] = (v * 255).astype(np.uint8)
        heat[..., 1] = ((1 - v) * 180).astype(np.uint8)
        heat[~mask] = 40
        sheet = Image.new("RGB", (img.width * 3, img.height), "white")
        sheet.paste(img, (0, 0)); sheet.paste(Image.fromarray(recon), (img.width, 0))
        sheet.paste(Image.fromarray(heat), (img.width * 2, 0))
        sheet.save(args.preview_error)
    print(f"palet akurat: {len(palette)} warna (ambang DeltaE {thresh})")
    for p in palette[:10]:
        print(f"  {p['hex']}  share={p['share']:.3f}  {p['role']}")
    print(f"gradasi terpilih: {best} ({note})")
    print("  kandidat RMSE DeltaE:", spec["gradient"]["candidates_rmse_de"])
    for s in spec["gradient"]["stops"]:
        print(f"  stop {s['offset']:.3f} {s['stop-color']}")
    print(f"QA Mean DeltaE={spec['qa']['mean_delta_e']}  P95={spec['qa']['p95_delta_e']}  "
          f"({spec['seconds']} dtk)")

if __name__ == "__main__":
    main()
