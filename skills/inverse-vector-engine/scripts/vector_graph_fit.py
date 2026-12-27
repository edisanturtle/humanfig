#!/usr/bin/env python3
"""Vector Graph & Whole-Shape fitting (inverse-vector-engine v2).

Analisis path SVG: deteksi primitif (circle/ellipse/rect/polygon/line)
dengan toleransi ketat, corner-preserving fairing (RDP pada subpath
poliline), tandai kandidat simetri cermin & repeated shapes.
Tidak menghapus micro-path global; grup terproteksi dilewati.
Hanya stdlib (+numpy bila ada). Input gambar raster: ditolak dengan
pesan jelas (trace dulu via subpixel_vectorize.py).
"""
import argparse, json, math, re, sys, time
import xml.etree.ElementTree as ET

PROTECTED = ("text", "brand_logo", "logo", "ui_icons", "postcard",
             "eyes", "whiskers", "highlights", "editable_text")
NUM = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
CMD = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")

def parse_points(d, samples=24):
    """Sampel titik poligon dari path (kurva disampel kasar)."""
    toks = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", d)
    pts, i, cmd, cur, start = [], 0, None, (0.0, 0.0), (0.0, 0.0)
    def nums(n):
        nonlocal i
        out = [float(toks[i + k]) for k in range(n)]; i += n; return out
    while i < len(toks):
        if CMD.fullmatch(toks[i]):
            cmd = toks[i]; i += 1
            if cmd in "Zz":
                pts.append(start); cur = start; continue
        if cmd is None: break
        rel = cmd.islower(); c = cmd.upper()
        try:
            if c == "M":
                x, y = nums(2); cur = (cur[0]+x, cur[1]+y) if rel else (x, y)
                start = cur; pts.append(cur); cmd = "l" if rel else "L"
            elif c == "L":
                x, y = nums(2); cur = (cur[0]+x, cur[1]+y) if rel else (x, y); pts.append(cur)
            elif c == "H":
                x, = nums(1); cur = (cur[0]+x if rel else x, cur[1]); pts.append(cur)
            elif c == "V":
                y, = nums(1); cur = (cur[0], cur[1]+y if rel else y); pts.append(cur)
            elif c in "CS":
                v = nums(6 if c == "C" else 4)
                p = [(cur[0]+v[j], cur[1]+v[j+1]) if rel else (v[j], v[j+1])
                     for j in range(0, len(v), 2)]
                ctrl = p if c == "C" else [cur] + p
                if c == "C":
                    for s in range(1, samples+1):
                        t = s/samples; mt = 1-t
                        pts.append((mt**3*cur[0]+3*mt*mt*t*ctrl[0][0]+3*mt*t*t*ctrl[1][0]+t**3*ctrl[2][0],
                                    mt**3*cur[1]+3*mt*mt*t*ctrl[0][1]+3*mt*t*t*ctrl[1][1]+t**3*ctrl[2][1]))
                cur = p[-1]; pts.append(cur)
            elif c in "QT":
                v = nums(4 if c == "Q" else 2)
                cur = (cur[0]+v[-2], cur[1]+v[-1]) if rel else (v[-2], v[-1]); pts.append(cur)
            elif c == "A":
                v = nums(7); cur = (cur[0]+v[5], cur[1]+v[6]) if rel else (v[5], v[6]); pts.append(cur)
            else:
                break
        except (IndexError, ValueError):
            break
    return pts

def bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys)

def poly_area(pts):
    return abs(sum(pts[i][0]*pts[(i+1) % len(pts)][1] - pts[(i+1) % len(pts)][0]*pts[i][1]
                   for i in range(len(pts)))) / 2

def rdp(pts, eps):
    if len(pts) < 3: return pts
    a, b = pts[0], pts[-1]
    dx, dy = b[0]-a[0], b[1]-a[1]; norm = math.hypot(dx, dy) or 1e-9
    dists = [abs(dy*p[0]-dx*p[1]+b[0]*a[1]-b[1]*a[0])/norm for p in pts]
    k = max(range(len(pts)), key=lambda i: dists[i])
    if dists[k] > eps:
        return rdp(pts[:k+1], eps)[:-1] + rdp(pts[k:], eps)
    return [a, b]

def corners(pts, ang_thresh=35):
    """Hitung sudut tajam (corner modeling): belokan > ambang derajat."""
    n = len(pts); out = 0
    for i in range(n):
        a, b, c = pts[i-1], pts[i], pts[(i+1) % n]
        v1 = (a[0]-b[0], a[1]-b[1]); v2 = (c[0]-b[0], c[1]-b[1])
        n1, n2 = math.hypot(*v1), math.hypot(*v2)
        if n1 < 1e-6 or n2 < 1e-6: continue
        cosang = max(-1, min(1, (v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
        if math.degrees(math.acos(cosang)) < 180-ang_thresh: out += 1
    return out

def detect_primitive(pts):
    """Kembalikan (jenis, params, skor) atau None. Toleransi ketat."""
    if len(pts) < 4: return None
    x, y, w, h = bbox(pts)
    if w < 2 or h < 2:
        if max(w, h) >= 4 and min(w, h) <= 1.5:
            return ("line", (x, y+h/2, x+w, y+h/2), 0.97)
        return None
    area = poly_area(pts); ratio = area/(w*h)
    cx, cy = x+w/2, y+h/2
    # elips/lingkaran: area ~ pi/4 bbox dan jari-jari ternormalisasi konsisten
    if 0.70 < ratio < 0.86:
        rs = [math.hypot((p[0]-cx)/(w/2), (p[1]-cy)/(h/2)) for p in pts]
        mean = sum(rs)/len(rs)
        var = (sum((r-mean)**2 for r in rs)/len(rs))**0.5
        if mean > 0.9 and var < 0.08:
            score = 1-var
            if abs(w-h)/max(w, h) < 0.04:
                return ("circle", (cx, cy, (w+h)/4), score)
            return ("ellipse", (cx, cy, w/2, h/2), score)
    # rect / rounded rect
    if ratio > 0.965:
        return ("rect", (x, y, w, h, 0), ratio)
    if ratio > 0.90 and corners(rdp(pts, max(w, h)*0.01)) <= 8:
        return ("rect", (x, y, w, h, min(w, h)*0.12), ratio)
    # poligon reguler/sederhana: sedikit sudut setelah RDP
    simp = rdp(pts + [pts[0]], max(w, h)*0.015)
    if 3 <= len(simp)-1 <= 8 and ratio > 0.35:
        return ("polygon", simp[:-1], 0.96)
    return None

def symmetry_score(pts):
    x, y, w, h = bbox(pts)
    if w < 6 or h < 6: return 0.0
    grid = 24; occ = set()
    for px, py in pts:
        occ.add((min(grid-1, int((px-x)/w*grid)), min(grid-1, int((py-y)/h*grid))))
    flip = {(grid-1-a, b) for a, b in occ}
    inter, union = len(occ & flip), len(occ | flip)
    return inter/union if union else 0.0

def node_count(d):
    return len(CMD.findall(d))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mode", default="poster-hybrid",
                    choices=["logo-flat", "character-outline", "poster-hybrid"])
    ap.add_argument("--report")
    a = ap.parse_args(); t0 = time.time()
    if not a.input.lower().endswith(".svg"):
        print("Input raster: trace dulu dengan subpixel_vectorize.py, lalu jalankan vector_graph_fit.py pada SVG-nya.")
        return 2
    tree = ET.parse(a.input); root = tree.getroot()
    ns = {"svg": "http://www.w3.org/2000/svg"}
    def tag(e): return e.tag.split("}")[-1]
    parents = {c: p for p in root.iter() for c in p}
    def protected(e):
        cur = e
        while cur is not None:
            ident = (cur.get("id") or "") + " " + (cur.get("class") or "")
            if any(k in ident for k in PROTECTED): return True
            cur = parents.get(cur)
        return False
    paths = [e for e in root.iter() if tag(e) == "path"]
    stats = {"mode": a.mode, "paths_before": len(paths), "paths_after": 0,
             "nodes_before": 0, "nodes_after": 0,
             "primitives": {"circle": 0, "ellipse": 0, "rect": 0, "line": 0, "polygon": 0},
             "symmetry_candidates": [], "repeated_groups": [],
             "protected_skipped": 0, "shared_boundary": "fallback stacked+underfill (topologi penuh butuh skimage+shapely region graph)"}
    shapes = []
    for e in paths:
        d = e.get("d") or ""; stats["nodes_before"] += node_count(d)
        if protected(e):
            stats["protected_skipped"] += 1; stats["nodes_after"] += node_count(d); continue
        pts = parse_points(d)
        if len(pts) < 4:
            stats["nodes_after"] += node_count(d); continue
        x, y, w, h = bbox(pts)
        shapes.append((round(w, 1), round(h, 1), round(poly_area(pts))))
        if symmetry_score(pts) >= 0.92 and w >= 12:
            stats["symmetry_candidates"].append({"bbox": [round(x,1), round(y,1), round(w,1), round(h,1)],
                                                 "score": round(symmetry_score(pts), 3)})
        prim = detect_primitive(pts)
        if prim and prim[2] >= 0.96:
            kind, prm, _ = prim
            fill = e.get("fill") or "#000"
            attrs = {"fill": fill}
            if e.get("fill-rule"): attrs["fill-rule"] = e.get("fill-rule")
            if kind == "circle":
                el = ET.Element("circle", {**attrs, "cx": f"{prm[0]:.2f}", "cy": f"{prm[1]:.2f}", "r": f"{prm[2]:.2f}"})
            elif kind == "ellipse":
                el = ET.Element("ellipse", {**attrs, "cx": f"{prm[0]:.2f}", "cy": f"{prm[1]:.2f}", "rx": f"{prm[2]:.2f}", "ry": f"{prm[3]:.2f}"})
            elif kind == "rect":
                el = ET.Element("rect", {**attrs, "x": f"{prm[0]:.2f}", "y": f"{prm[1]:.2f}",
                                         "width": f"{prm[2]:.2f}", "height": f"{prm[3]:.2f}", "rx": f"{prm[4]:.2f}"})
            elif kind == "line":
                el = ET.Element("line", {"stroke": fill, "x1": f"{prm[0]:.2f}", "y1": f"{prm[1]:.2f}",
                                         "x2": f"{prm[2]:.2f}", "y2": f"{prm[3]:.2f}"})
            else:
                el = ET.Element("polygon", {**attrs, "points": " ".join(f"{p[0]:.2f},{p[1]:.2f}" for p in prm)})
            parent = parents.get(e)
            if parent is not None:
                idx = list(parent).index(e); parent.remove(e); parent.insert(idx, el)
                stats["primitives"][kind] += 1; stats["nodes_after"] += 1
                continue
        # corner-preserving fairing: hanya subpath poliline murni (M/L/Z)
        if not re.search(r"[CcSsQqTtAa]", d) and len(pts) > 12:
            simp = rdp(pts, max(w, h)*0.004)
            if 3 <= len(simp) < len(pts):
                e.set("d", "M" + " L".join(f"{p[0]:.2f} {p[1]:.2f}" for p in simp) + " Z")
                stats["nodes_after"] += len(simp); continue
        stats["nodes_after"] += node_count(d)
    from collections import Counter
    for key, cnt in Counter(shapes).items():
        if cnt >= 3:
            stats["repeated_groups"].append({"w": key[0], "h": key[1], "area": key[2], "count": cnt})
    stats["paths_after"] = sum(1 for e in root.iter() if tag(e) == "path")
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    tree.write(a.output, encoding="utf-8", xml_declaration=True)
    import os
    stats["kb_before"] = round(os.path.getsize(a.input)/1024, 1)
    stats["kb_after"] = round(os.path.getsize(a.output)/1024, 1)
    stats["seconds"] = round(time.time()-t0, 2)
    if a.report:
        json.dump(stats, open(a.report, "w"), indent=2)
    print(json.dumps(stats, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
