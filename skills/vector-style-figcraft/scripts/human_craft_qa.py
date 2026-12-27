#!/usr/bin/env python3
"""human_craft_qa.py — gerbang QA akhir vector-style-figcraft v3.1.

Audit optical/typography, stroke grammar 3 tier, lubang palsu,
silhouette+thumbnail QA sheet, hygiene, dual export editable/outlined.
Stdlib wajib; cairosvg/Pillow untuk render, fontTools untuk outlined
fallback bila inkscape absen. Semua kegagalan dilaporkan jujur.
"""
import argparse, copy, json, math, os, re, shutil, subprocess, sys
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("inkscape", "http://www.inkscape.org/namespaces/inkscape")
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
NUM = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?")

def tag(e): return e.tag.rsplit("}", 1)[-1]
def style(e):
    d = {}
    for part in (e.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1); d[k.strip()] = v.strip()
    return d
def attr(e, k):
    return e.get(k) or style(e).get(k)
def nums(s): return [float(x) for x in NUM.findall(s or "")]
def bbox(e):
    t = tag(e)
    try:
        if t == "circle":
            cx, cy, r = float(e.get("cx", 0)), float(e.get("cy", 0)), float(e.get("r", 0))
            return (cx-r, cy-r, cx+r, cy+r)
        if t == "ellipse":
            cx, cy = float(e.get("cx", 0)), float(e.get("cy", 0))
            rx, ry = float(e.get("rx", 0)), float(e.get("ry", 0))
            return (cx-rx, cy-ry, cx+rx, cy+ry)
        if t in ("rect", "image"):
            x, y = float(e.get("x", 0)), float(e.get("y", 0))
            return (x, y, x+float(e.get("width", 0)), y+float(e.get("height", 0)))
        if t == "line":
            xs = [float(e.get("x1", 0)), float(e.get("x2", 0))]
            ys = [float(e.get("y1", 0)), float(e.get("y2", 0))]
            return (min(xs), min(ys), max(xs), max(ys))
        if t in ("path", "polygon", "polyline"):
            v = nums(e.get("d") or e.get("points") or "")
            if len(v) < 4: return None
            xs, ys = v[0::2], v[1::2]
            return (min(xs), min(ys), max(xs), max(ys))
    except ValueError:
        return None
    return None

def walk(root):
    for e in root.iter():
        yield e

def audit_text(root):
    out = []
    for e in walk(root):
        if tag(e) != "text": continue
        txt = "".join(e.itertext()).strip()
        fam = attr(e, "font-family") or ""
        warns = []
        if re.search(r"condensed|narrow", fam, re.I):
            warns.append("font condensed/narrow — cek proporsi vs referensi rounded")
        ls = attr(e, "letter-spacing")
        fs = float(nums(attr(e, "font-size") or "16")[0] or 16)
        if fs >= 40 and ls and not ls.startswith("-"):
            warns.append("headline besar: tracking ideal -0.01..-0.03em")
        if txt.isupper() and len(txt) > 3 and fs <= 20 and not ls:
            warns.append("label ALL-CAPS kecil: tracking ideal +0.02..+0.06em")
        lines = [t.text.strip() for t in e if tag(t) == "tspan" and t.text]
        if len(lines) > 1 and len(lines[-1].split()) == 1 and len(lines[-1]) <= 4:
            warns.append(f"indikasi orphan/widow: baris terakhir '{lines[-1]}'")
        out.append({"id": e.get("id"), "text": txt[:60], "font_family": fam,
                    "font_size": fs, "font_weight": attr(e, "font-weight"),
                    "letter_spacing": ls, "line_height": attr(e, "line-height"),
                    "warnings": warns})
    return out

def audit_icons(root):
    out = []
    for g in walk(root):
        if tag(g) == "g" and "08-ui-icons" in (g.get("id") or ""):
            for e in g.iter():
                if tag(e) not in ("path", "circle", "ellipse", "rect", "polygon"): continue
                b = bbox(e)
                if not b: continue
                cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
                v = nums(e.get("d") or e.get("points") or "")
                if len(v) >= 4:
                    px, py = sum(v[0::2])/len(v[0::2]), sum(v[1::2])/len(v[1::2])
                else:
                    px, py = cx, cy
                d = math.hypot(px-cx, py-cy)
                out.append({"id": e.get("id"), "bbox_center": [round(cx,1), round(cy,1)],
                            "point_centroid": [round(px,1), round(py,1)],
                            "offset_px": round(d, 2),
                            "optical_shift_candidate": d > 1.0})
    return out

def audit_strokes(root):
    widths = {}
    for e in walk(root):
        w = attr(e, "stroke-width")
        if w and attr(e, "stroke") not in (None, "none"):
            try: widths[float(nums(w)[0])] = widths.get(float(nums(w)[0]), 0) + 1
            except Exception: pass
    tiers = {"primary": {}, "secondary": {}, "background": {}, "outlier": {}}
    for w, c in sorted(widths.items()):
        if w > 3.5 or w < 0.25: tiers["outlier"][str(w)] = c
        elif w >= 2.0: tiers["primary"][str(w)] = c
        elif w > 0.75: tiers["secondary"][str(w)] = c
        else: tiers["background"][str(w)] = c
    return {"widths": {str(k): v for k, v in sorted(widths.items())}, "tiers": tiers,
            "note": "primary 2.5-3.5, secondary 1.0-1.75, background <=0.75; outlier ditinjau, bukan dihapus"}

def audit_fake_holes(root):
    vb = nums(root.get('viewBox') or '0 0 100 100')
    canvas = vb[2]*vb[3] if len(vb)==4 else 0
    shapes = []
    for e in walk(root):
        if tag(e) in ("path", "circle", "ellipse", "rect", "polygon"):
            b = bbox(e)
            if b: shapes.append((e, b))
    out = []
    for e, b in shapes:
        fill = (attr(e, "fill") or "").lower()
        if fill not in ("#fff", "#ffffff", "white"): continue
        if attr(e, "fill-rule") == "evenodd" or e.get("mask"): continue
        area = (b[2]-b[0]) * (b[3]-b[1])
        for e2, b2 in shapes:
            if e2 is e: continue
            f2 = (attr(e2, "fill") or "").lower()
            if f2 in ("", "none", "#fff", "#ffffff", "white") or f2.startswith("url"): continue
            if canvas and (b2[2]-b2[0])*(b2[3]-b2[1]) > canvas*0.25: continue
            if re.search(r"highlight|detail|eye|whisker", e.get("id") or "", re.I): continue
            if b2[0] <= b[0] and b2[1] <= b[1] and b2[2] >= b[2] and b2[3] >= b[3] \
               and area < (b2[2]-b2[0])*(b2[3]-b2[1]) * 0.02 \
               and (b[2]-b[0]) < (b2[2]-b2[0]) * 0.15 and (b[3]-b[1]) < (b2[3]-b2[1]) * 0.15:
                out.append({"id": e.get("id"), "inside": e2.get("id"),
                            "status": "kandidat_lubang_palsu",
                            "saran": "evenodd/boolean subtract bila harus transparan; highlight sah ditinjau manusia"})
                break
    return out

def hygiene(root):
    vb = nums(root.get("viewBox") or "")
    refs = set()
    for e in walk(root):
        for v in e.attrib.values():
            refs.update(re.findall(r"url\(#([^)]+)\)", v))
            if v.startswith("#"): refs.add(v[1:])
    orphan, hidden, outside = [], [], []
    for e in walk(root):
        if tag(e) in ("linearGradient", "radialGradient", "clipPath", "mask", "pattern", "filter"):
            if e.get("id") and e.get("id") not in refs: orphan.append(e.get("id"))
        if attr(e, "display") == "none" or attr(e, "opacity") == "0":
            hidden.append(e.get("id") or tag(e))
        b = bbox(e)
        if b and len(vb) == 4:
            cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
            if not (vb[0]-vb[2] <= cx <= vb[0]+2*vb[2] and vb[1]-vb[3] <= cy <= vb[1]+2*vb[3]):
                outside.append(e.get("id") or tag(e))
    return {"viewBox": root.get("viewBox"), "viewBox_valid": len(vb) == 4 and vb[2] > 0 and vb[3] > 0,
            "preserveAspectRatio": root.get("preserveAspectRatio"),
            "orphan_defs": orphan, "hidden": hidden, "far_outside": outside}

def clean_tree(root):
    root = copy.deepcopy(root)
    refs = set()
    for e in walk(root):
        for v in e.attrib.values():
            refs.update(re.findall(r"url\(#([^)]+)\)", v))
    def rec(parent):
        for ch in list(parent):
            if attr(ch, "display") == "none":
                parent.remove(ch); continue
            if tag(ch) in ("linearGradient", "radialGradient", "clipPath", "mask", "pattern", "filter") \
               and ch.get("id") and ch.get("id") not in refs:
                parent.remove(ch); continue
            rec(ch)
    rec(root)
    return root

def render(svg_bytes, path, w=None, h=None):
    import cairosvg
    cairosvg.svg2png(bytestring=svg_bytes, write_to=path,
                     output_width=w, output_height=h, background_color="white")

def silhouette_svg(root):
    root = copy.deepcopy(root)
    art = None
    for e in walk(root):
        if tag(e) == "g" and (e.get("id") or "").startswith("04-artwork"):
            art = e; break
    if art is not None:
        for ch in list(root):
            if tag(ch) != "defs": root.remove(ch)
        root.append(art)
    vb = nums(root.get("viewBox") or "0 0 100 100")
    canvas = vb[2]*vb[3] if len(vb)==4 else 0
    for e in walk(root):
        b = bbox(e)
        _f = (attr(e, "fill") or "").lower()
        _m = re.fullmatch(r"#([0-9a-f]{6})", _f)
        light = _f in ("#fff","#ffffff","white") or bool(_m and sum(int(_m.group(1)[i:i+2],16) for i in (0,2,4)) > 640)
        if b and canvas and (b[2]-b[0])*(b[3]-b[1]) > canvas*0.08 and (tag(e) in ("rect","image") or light):
            e.set("display", "none"); continue
        if tag(e) in ("text", "tspan"):
            e.set("display", "none")
        if tag(e) in ("path", "circle", "ellipse", "rect", "polygon", "polyline", "line"):
            e.set("fill", "#111111"); e.set("stroke", "none"); e.set("fill-rule", "nonzero")
            e.attrib.pop("style", None); e.attrib.pop("opacity", None)
            e.attrib.pop("fill-opacity", None); e.attrib.pop("clip-path", None)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)

def find_font(family, weight):
    bold = str(weight or "") in ("700", "800", "900", "bold")
    cands = []
    try:
        out = subprocess.run(["fc-list"], capture_output=True, text=True, timeout=20).stdout
        for line in out.splitlines():
            path = line.split(":")[0]
            if path.lower().endswith((".ttf", ".otf")): cands.append((line.lower(), path))
    except Exception:
        pass
    for name in re.split(r",", family or ""):
        name = name.strip().strip("'\"").lower()
        if not name or name in ("sans-serif", "serif"): continue
        hits = [p for l, p in cands if name in l]
        if hits:
            hits.sort(key=lambda p: (("bold" in p.lower()) != bold, len(p)))
            return hits[0], name
    fallback = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    return (fallback if os.path.exists(fallback) else None), "DejaVu Sans (substitusi)"

def outlined_svg(root):
    """Teks -> glyph path via fontTools; kembalikan (bytes, catatan)."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    root = copy.deepcopy(root)
    notes, cache = [], {}
    parents = {c: p for p in root.iter() for c in p}
    for e in [x for x in walk(root) if tag(x) == "text"]:
        txt = "".join(e.itertext())
        if not txt.strip(): continue
        fam, weight = attr(e, "font-family") or "", attr(e, "font-weight")
        fpath, used = find_font(fam, weight)
        if not fpath:
            notes.append(f"font tidak ditemukan untuk '{txt[:20]}' — teks dipertahankan")
            continue
        if fpath not in cache: cache[fpath] = TTFont(fpath)
        font = cache[fpath]
        upem = font["head"].unitsPerEm
        cmap = font.getBestCmap()
        hmtx = font["hmtx"]
        gs = font.getGlyphSet()
        fs = float(nums(attr(e, "font-size") or "16")[0] or 16)
        scale = fs / upem
        ls = float(nums(attr(e, "letter-spacing") or "0")[0] or 0)
        glyphs, x = [], 0.0
        for ch in txt:
            gname = cmap.get(ord(ch), ".notdef")
            pen = SVGPathPen(gs)
            gs[gname].draw(pen)
            d = pen.getCommands()
            if d.strip():
                glyphs.append((d, x))
            x += hmtx[gname][0] * scale + ls
        total = x - ls if txt else 0
        tl = e.get("textLength")
        sx = (float(tl) / total) if tl and total else 1.0
        ex, ey = float(e.get("x", 0)), float(e.get("y", 0))
        anchor = e.get("text-anchor") or "start"
        startx = ex - (total * sx / 2 if anchor == "middle" else total * sx if anchor == "end" else 0)
        g = ET.Element(f"{{{NS}}}g")
        for k in ("id", "data-name", "data-layer-role", "transform", "opacity"):
            if e.get(k): g.set(k, e.get(k))
        g.set("data-outlined-from", "text")
        for d, gx in glyphs:
            p = ET.SubElement(g, f"{{{NS}}}path")
            p.set("d", d)
            p.set("transform", f"translate({startx + gx*sx:.2f} {ey:.2f}) scale({scale*sx:.5f} {-scale:.5f})")
            for k in ("fill", "stroke", "stroke-width", "stroke-linejoin", "paint-order"):
                if e.get(k): p.set(k, e.get(k))
        parents[e].remove(e); parents[e].append(g)
        notes.append(f"'{txt[:24]}' -> path font {used} ({os.path.basename(fpath)}), textLength scaleX={sx:.3f}")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True), notes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out-dir", default="./output/vector/qa/")
    ap.add_argument("--mode", default="poster", choices=["poster", "character-sheet", "logo", "icon"])
    ap.add_argument("--export-dual", action="store_true")
    ap.add_argument("--report")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    base = re.sub(r"\.svg$", "", os.path.basename(a.input))
    tree = ET.parse(a.input); root = tree.getroot()
    report = {"input": a.input, "mode": a.mode,
              "typography": audit_text(root), "icons_optical": audit_icons(root),
              "stroke_grammar": audit_strokes(root),
              "fake_holes": audit_fake_holes(root), "hygiene": hygiene(root),
              "renders": {}, "dual_export": {}}
    cleaned = clean_tree(root)
    svg_bytes = ET.tostring(cleaned, encoding="utf-8", xml_declaration=True)
    vb = nums(root.get("viewBox") or "0 0 100 100")
    ratio = vb[3] / vb[2] if len(vb) == 4 and vb[2] else 1
    try:
        sil = os.path.join(a.out_dir, f"{base}-qa-silhouette.png")
        render(silhouette_svg(root), sil, w=512, h=int(512*ratio))
        t64 = os.path.join(a.out_dir, f"{base}-qa-thumb-64.png")
        t32 = os.path.join(a.out_dir, f"{base}-qa-thumb-32.png")
        render(svg_bytes, t64, w=64, h=max(1, int(64*ratio)))
        render(svg_bytes, t32, w=32, h=max(1, int(32*ratio)))
        from PIL import Image, ImageDraw
        ims = [(Image.open(p).convert("RGB"), lbl) for p, lbl in
               [(sil, "SILHOUETTE"), (t64, "64px"), (t32, "32px")]]
        H = max(i.height for i, _ in ims) + 28
        W = sum(i.width for i, _ in ims) + 40
        sheet = Image.new("RGB", (W, H), "white"); dr = ImageDraw.Draw(sheet)
        x = 10
        for im, lbl in ims:
            sheet.paste(im, (x, 24)); dr.text((x, 6), lbl, fill="black")
            x += im.width + 10
        sheet_path = os.path.join(a.out_dir, f"{base}-qa-sheet.png")
        sheet.save(sheet_path)
        report["renders"] = {"renderer": "cairosvg", "silhouette": sil,
                             "thumb64": t64, "thumb32": t32, "qa_sheet": sheet_path}
    except Exception as ex:
        report["renders"] = {"renderer": None, "error": f"{type(ex).__name__}: {ex}",
                             "fallback": "pasang cairosvg/rsvg-convert/inkscape/resvg"}
    if a.export_dual:
        ed = os.path.join(a.out_dir, f"{base}-editable.svg")
        with open(ed, "wb") as f: f.write(svg_bytes)
        ol = os.path.join(a.out_dir, f"{base}-outlined.svg")
        if shutil.which("inkscape"):
            r = subprocess.run(["inkscape", ed, "--export-text-to-path",
                                f"--export-filename={ol}"], capture_output=True, text=True)
            report["dual_export"] = {"editable": ed, "outlined": ol,
                "engine": "inkscape", "ok": r.returncode == 0 and os.path.exists(ol)}
        else:
            try:
                data, notes = outlined_svg(cleaned)
                with open(ol, "wb") as f: f.write(data)
                report["dual_export"] = {"editable": ed, "outlined": ol,
                    "engine": "fontTools glyph path (inkscape absen)", "ok": True, "notes": notes}
            except Exception as ex:
                with open(ol, "wb") as f: f.write(svg_bytes)
                report["dual_export"] = {"editable": ed, "outlined": ol, "ok": False,
                    "engine": None, "fallback": f"salinan editable, teks BELUM outlined: {ex}"}
    rp = a.report or os.path.join(a.out_dir, f"{base}-qa-report.json")
    with open(rp, "w") as f: json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"QA {base} mode={a.mode}")
    print(f" teks={len(report['typography'])} ikon_optik_kandidat="
          f"{sum(1 for i in report['icons_optical'] if i['optical_shift_candidate'])}"
          f" stroke={report['stroke_grammar']['widths']}"
          f" lubang_palsu_kandidat={len(report['fake_holes'])}")
    print(f" hygiene viewBox_valid={report['hygiene']['viewBox_valid']}"
          f" orphan_defs={report['hygiene']['orphan_defs']} hidden={len(report['hygiene']['hidden'])}")
    print(f" renders={report['renders']}")
    if a.export_dual: print(f" dual={report['dual_export']}")
    print(f" report={rp}")

if __name__ == "__main__":
    main()
