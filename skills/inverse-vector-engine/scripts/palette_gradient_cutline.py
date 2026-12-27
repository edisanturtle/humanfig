#!/usr/bin/env python3
"""Palette lock + gradient reconstruction + die-cut cutline (v2.1).

Non-destructive post-process for an existing traced SVG + its raster source.
- --must-keep-colors: snap near fills to exact hex + lock into <defs> palette;
  auto-detect small high-contrast accent colors missing from SVG fills.
- --reconstruct-gradients: find adjacent same-hue banding colors in raster,
  fit linearGradient stops by PCA regression on original pixels, overlay the
  combined region contour filled with that gradient.
- --cutline: outer silhouette (non-background), morphological close +
  shapely buffer(offset) smoothing -> one closed path in <g id="cutline">.
Protected groups (text/brand_logo/ui_icons/postcard/face detail) are never
deleted; this script only recolors near-duplicate fills and appends layers.
"""
import argparse, colorsys, json, math, re, sys, time
import numpy as np
from PIL import Image

def hex2rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgb2hex(c): return '#%02X%02X%02X' % tuple(int(round(max(0, min(255, v)))) for v in c)
def dist(a, b): return math.sqrt(sum((float(x)-float(y))**2 for x, y in zip(a, b)))
def hsv(c):
    r, g, b = [v/255 for v in c]; return colorsys.rgb_to_hsv(r, g, b)

def raster_palette(img, n=64):
    q = img.convert('RGB').quantize(colors=n, method=Image.MEDIANCUT)
    pal = q.getpalette()[:n*3]; counts = np.bincount(np.asarray(q).ravel(), minlength=n)
    total = counts.sum()
    return [(tuple(pal[i*3:i*3+3]), counts[i]/total) for i in range(n) if counts[i] > 0]

def svg_fills(svg):
    return sorted(set(m.upper() for m in re.findall(r'fill="(#[0-9A-Fa-f]{6})"', svg)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raster', required=True); ap.add_argument('--svg', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--must-keep-colors', default='')
    ap.add_argument('--reconstruct-gradients', action='store_true')
    ap.add_argument('--cutline', action='store_true')
    ap.add_argument('--cutline-offset', type=float, default=24)
    ap.add_argument('--cutline-color', default='#FF00AA')
    ap.add_argument('--report', default='')
    a = ap.parse_args(); t0 = time.time()
    img = Image.open(a.raster).convert('RGB'); W, H = img.size
    arr = np.asarray(img).astype(np.float32)
    svg = open(a.svg, encoding='utf-8').read()
    vb = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([\d.]+) ([\d.]+)"', svg)
    vx, vy, vw, vh = [float(x) for x in vb.groups()] if vb else (0, 0, W, H)
    sx, sy = vw / W, vh / H
    def X(px): return vx + px * sx
    def Y(py): return vy + py * sy
    report = {'must_keep': [], 'auto_accents': [], 'gradients': [], 'cutline': None}
    fills = svg_fills(svg); fill_rgb = [hex2rgb(f) for f in fills]

    # 1) Palette lock / missing color injection
    keep = [c.strip().upper() for c in a.must_keep_colors.split(',') if c.strip()]
    pal = raster_palette(img)
    if not keep:  # auto: small area, high saturation, missing from svg fills
        for c, frac in pal:
            h, s, v = hsv(c)
            if 0.0005 <= frac <= 0.02 and s > 0.55 and v > 0.35:
                if fill_rgb and min(dist(c, f) for f in fill_rgb) > 28:
                    keep.append(rgb2hex(c)); report['auto_accents'].append(rgb2hex(c))
            if len(keep) >= 6: break
    for hexcol in keep:
        if not hexcol.startswith('#'): hexcol = '#' + hexcol
        target = hex2rgb(hexcol); snapped = 0
        for f in fills:
            if 0 < dist(hex2rgb(f), target) <= 12:
                svg = svg.replace(f'fill="{f}"', f'fill="{hexcol}"')
                svg = svg.replace(f'fill="{f.lower()}"', f'fill="{hexcol}"'); snapped += 1
        report['must_keep'].append({'color': hexcol, 'snapped_fills': snapped,
                                     'was_missing': min([dist(target, f) for f in fill_rgb], default=999) > 28})

    defs_extra, layers = [], []
    if keep:
        sw = ''.join(f'<stop offset="{i/max(1,len(keep)-1):.2f}" stop-color="{c}"/>' for i, c in enumerate(keep))
        defs_extra.append(f'<linearGradient id="palette-lock" x1="0" y1="0" x2="1" y2="0">{sw}</linearGradient>')

    # 2) Gradient reconstruction from banding in original raster
    if a.reconstruct_gradients:
        try:
            import cv2
        except ImportError:
            cv2 = None
        # candidate hue families among palette colors (exclude dominant bg)
        pal_sorted = sorted(pal, key=lambda x: -x[1]); bg = pal_sorted[0][0]
        families = {}
        for c, frac in pal:
            if dist(c, bg) < 25 or frac < 0.003: continue
            h, s, v = hsv(c)
            if s < 0.25: continue
            families.setdefault(round(h * 12) % 12, []).append((c, frac))
        cands = []
        for key, members in families.items():
            if len(members) < 3: continue
            vs = [(max(c)+min(c))/510 for c, _ in members]  # lightness: yellow banding varies in min channel
            if max(vs) - min(vs) < 0.06: continue
            cands.append((sum(f for _, f in members), key, members))
        cands=[c for c in cands if c[0] < 0.16]
        cands.sort(reverse=True)
        for gi, (area, key, members) in enumerate(cands[:2]):
            cols = np.array([c for c, _ in members], dtype=np.float32)
            # mask pixels near any member color
            d = np.min(np.stack([np.sum((arr - c) ** 2, axis=2) for c in cols]), axis=0)
            mask = (d < 30 ** 2).astype(np.uint8)
            if mask.sum() < 0.003 * W * H: continue
            ys, xs = np.nonzero(mask)
            pts = np.stack([xs, ys], axis=1).astype(np.float64)
            mean = pts.mean(0); cov = np.cov((pts - mean).T)
            evals, evecs = np.linalg.eigh(cov); axis = evecs[:, -1]
            proj = (pts - mean) @ axis
            p5, p95 = np.percentile(proj, [5, 95])
            stops = []
            for pct in (5, 50, 95):
                lo, hi = np.percentile(proj, [pct - 5, pct + 5])
                sel = (proj >= lo) & (proj <= hi)
                col = arr[ys[sel], xs[sel]].mean(0) if sel.any() else cols.mean(0)
                stops.append(rgb2hex(col))
            x1, y1 = mean + axis * p5; x2, y2 = mean + axis * p95
            gid = f'recon-gradient-{gi+1}'
            defs_extra.append(
                f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" '
                f'x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}">'
                + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .5, 1), stops))
                + '</linearGradient>')
            # region contour overlay (largest contours only, simplified)
            paths = []
            if cv2 is not None:
                m = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
                cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                for cnt in sorted(cnts, key=cv2.contourArea, reverse=True)[:3]:
                    if cv2.contourArea(cnt) < 0.001 * W * H: continue
                    approx = cv2.approxPolyDP(cnt, 2.0, True).reshape(-1, 2)
                    if len(approx) < 3: continue
                    paths.append('M' + 'L'.join(f'{X(px):.1f},{Y(py):.1f}' for px, py in approx) + 'Z')
            if paths:
                layers.append(f'<g id="gradient-reconstruction-{gi+1}" opacity="0.18">'
                              + ''.join(f'<path d="{p}" fill="url(#{gid})"/>' for p in paths) + '</g>')
                report['gradients'].append({'id': gid, 'type': 'linear', 'stops': stops,
                                             'area_frac': round(float(area), 4), 'paths': len(paths)})

    # 3) Die-cut cutline from outer silhouette
    if a.cutline:
        corners = np.concatenate([arr[:8, :8].reshape(-1, 3), arr[:8, -8:].reshape(-1, 3),
                                  arr[-8:, :8].reshape(-1, 3), arr[-8:, -8:].reshape(-1, 3)])
        bgc = np.median(corners, axis=0)
        mask = (np.sqrt(np.sum((arr - bgc) ** 2, axis=2)) > 28).astype(np.uint8)
        try:
            import cv2
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
            cnts, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cnt = max(cnts, key=cv2.contourArea).reshape(-1, 2)
        except Exception:
            ys, xs = np.nonzero(mask); cnt = np.array([[xs.min(), ys.min()], [xs.max(), ys.min()],
                                                      [xs.max(), ys.max()], [xs.min(), ys.max()]])
        from shapely.geometry import Polygon
        poly = Polygon([(X(px), Y(py)) for px, py in cnt]).buffer(0)
        if poly.geom_type == 'MultiPolygon': poly = max(poly.geoms, key=lambda g: g.area)
        cut = poly.buffer(a.cutline_offset, join_style=1).simplify(2.0, preserve_topology=True)
        if cut.geom_type == 'MultiPolygon': cut = max(cut.geoms, key=lambda g: g.area)
        coords = list(cut.exterior.coords)
        d = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in coords) + 'Z'
        filled = a.cutline_color.upper() == '#FFFFFF'
        layers.insert(0, f'<g id="cutline"><path d="{d}" fill="{"#FFFFFF" if filled else "none"}" '
                         f'stroke="{a.cutline_color}" stroke-width="2" stroke-linejoin="round"/></g>')
        report['cutline'] = {'offset': a.cutline_offset, 'color': a.cutline_color,
                             'points': len(coords), 'filled_white': filled}

    if defs_extra:
        block = '<defs>' + ''.join(defs_extra) + '</defs>'
        svg = re.sub(r'(<svg[^>]*>)', r'\1' + block, svg, count=1)
    if layers:
        svg = svg.replace('</svg>', ''.join(layers) + '</svg>')
    open(a.output, 'w', encoding='utf-8').write(svg)
    report.update({'paths': svg.count('<path'), 'kb': round(len(svg.encode())/1024, 1),
                   'seconds': round(time.time()-t0, 2), 'output': a.output})
    print(json.dumps(report, indent=1, ensure_ascii=False))
    if a.report: open(a.report, 'w').write(json.dumps(report, indent=1, ensure_ascii=False))
    return 0

if __name__ == '__main__':
    sys.exit(main())
