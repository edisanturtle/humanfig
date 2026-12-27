#!/usr/bin/env python3
"""Inverse vectorization ringan: inverse anti-aliasing + sub-pixel
boundary fitting + HSV outline separation + Bezier node-minimal.

Hanya memakai library yang tersedia; fitur absen dilewati dengan
catatan. Bukan replika engine proprietary Vector Magic.

Contoh:
  python3 subpixel_vectorize.py --input char.png --output char.svg \
      --mode character-outline --preview compare.png
"""
import argparse, colorsys, os, re, shutil, subprocess, sys, tempfile, time

def log(*a): print("[inverse-vector]", *a, flush=True)

def load_libs():
    libs = {}
    for name in ("numpy", "PIL", "cv2", "vtracer", "cairosvg"):
        try:
            libs[name] = __import__(name)
        except Exception:
            libs[name] = None
    return libs

def edge_preserving_smooth(img, libs):
    """Bilateral ringan (cv2) atau median ringan (PIL). Jangan agresif:
    denoise berat menghapus highlight/detail kecil."""
    if libs["cv2"] is not None and libs["numpy"] is not None:
        import numpy as np
        arr = np.array(img)
        arr = libs["cv2"].bilateralFilter(arr, d=5, sigmaColor=28, sigmaSpace=5)
        return libs["PIL"].Image.fromarray(arr)
    from PIL import ImageFilter
    return img.filter(ImageFilter.MedianFilter(3))

def quantize_per_object(img, colors):
    """Kuantisasi palet untuk SATU objek/karakter (bukan global sheet)."""
    return img.quantize(colors=colors, method=2).convert("RGB")

def hsv_outline_mask(img, vmax=85, smax=100):
    """Outline = V rendah AND S rendah (+pengecualian hue navy terukur).
    Shadow berwarna tua tetap di fills."""
    from PIL import Image
    w, h = img.size
    px = img.load()
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y][:3]
            hh, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            S, V, H = s * 255, v * 255, hh * 360
            if V < vmax and (S < smax or (190 < H < 250 and S < 130)):
                mp[x, y] = 255
    return mask

def trace_vtracer(img, libs, speckle, color_precision=8, binary=False):
    vtracer = libs["vtracer"]
    if vtracer is None:
        raise RuntimeError("vtracer tidak tersedia di python ini; "
                           "pakai venv yang punya vtracer")
    with tempfile.TemporaryDirectory() as td:
        png, svg = os.path.join(td, "in.png"), os.path.join(td, "out.svg")
        img.save(png)
        kw = dict(hierarchical="stacked", mode="spline",
                  filter_speckle=speckle, corner_threshold=45,
                  length_threshold=3.0, splice_threshold=45,
                  path_precision=2)
        if binary:
            cfg = vtracer.Config(clustering="binary", **kw)
        else:
            cfg = vtracer.Config(color_precision=color_precision,
                                 layer_difference=16, **kw)
        vtracer.convert_file(png, svg, cfg)
        return open(svg).read()

def trace_potrace(mask, turdsize=12):
    """Outline binary via potrace bila binary tersedia; None bila tidak."""
    exe = shutil.which("potrace")
    if not exe:
        return None
    with tempfile.TemporaryDirectory() as td:
        pbm, svg = os.path.join(td, "m.pbm"), os.path.join(td, "m.svg")
        # potrace: hitam = foreground; mask kita putih=outline -> invert
        mask.point(lambda p: 0 if p else 255).convert("1").save(pbm)
        subprocess.run([exe, pbm, "-s", "-t", str(turdsize),
                        "--opttolerance", "0.2", "-o", svg],
                       check=True, capture_output=True)
        return open(svg).read()

def extract_paths(svg_text):
    out = []
    for tag in re.findall(r"<path\b[^>]*/>", svg_text):
        d = re.search(r'\bd="([^"]+)"', tag)
        f = re.search(r'\bfill="([^"]*)"', tag)
        if d:
            out.append((d.group(1), f.group(1) if f else ""))
    return out

def potrace_transform(svg_text):
    m = re.search(r'<g transform="([^"]+)"', svg_text)
    return m.group(1) if m else None

def count_nodes(svg_text):
    return len(re.findall(r"[MLCQAZmlcqaz]", svg_text))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mode", required=True,
                    choices=["logo-flat", "character-outline", "poster-hybrid"])
    ap.add_argument("--preview", default=None)
    ap.add_argument("--colors", type=int, default=None,
                    help="warna kuantisasi per objek (default per mode)")
    ap.add_argument("--upscale", type=int, default=4)
    args = ap.parse_args()
    t0 = time.time()
    libs = load_libs()
    if libs["PIL"] is None:
        sys.exit("Pillow (PIL) wajib")
    from PIL import Image
    img = Image.open(args.input).convert("RGB")
    W, H = img.size
    log(f"input {W}x{H} mode={args.mode} libs=" +
        ",".join(k for k, v in libs.items() if v))
    img = edge_preserving_smooth(img, libs)
    up = img.resize((W * args.upscale, H * args.upscale), Image.LANCZOS)
    speckle = args.upscale ** 2  # speckle 1 native diskala kuadrat
    colors = args.colors or {"logo-flat": 8, "character-outline": 28,
                              "poster-hybrid": 32}[args.mode]
    groups = []
    if args.mode == "character-outline":
        fills = quantize_per_object(up, colors)
        fills_svg = trace_vtracer(fills, libs, speckle)
        groups.append(("fills", fills_svg))
        mask = hsv_outline_mask(up)
        outline_svg = trace_potrace(mask)
        engine = "potrace"
        if outline_svg is None:
            inv = mask.point(lambda p: 0 if p else 255).convert("RGB")
            outline_svg = trace_vtracer(inv, libs, speckle * 3, binary=True)
            engine = "vtracer-binary (potrace absen)"
        log(f"outline engine: {engine}")
        groups.append(("outline", outline_svg))
    else:
        q = quantize_per_object(up, colors)
        groups.append(("organic_art",
                       trace_vtracer(q, libs, speckle)))
    # Gabung: path fills di bawah, outline di atas; skala balik 1/upscale
    body = []
    for gid, svg_text in groups:
        paths = extract_paths(svg_text)
        inner = "\n".join(
            f'<path d="{d}" fill="{f or "#222230"}"/>' for d, f in paths)
        if gid == "outline":
            inner = re.sub(r'fill="#[0-9A-Fa-f]{6}"', 'fill="#222230"', inner)
            pt = potrace_transform(svg_text)
            if pt:  # potrace: translate/scale(0.1,-0.1) wajib dipertahankan
                inner = f'<g transform="{pt}">\n{inner}\n</g>'
        body.append(f'<g id="{gid}" transform="scale({1/args.upscale})">'
                    f"\n{inner}\n</g>")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" '
           f'height="{H}" viewBox="0 0 {W} {H}">\n' +
           "\n".join(body) + "\n</svg>\n")
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    open(args.output, "w").write(svg)
    n_path = svg.count("<path")
    log(f"path={n_path} node~{count_nodes(svg)} "
        f"ukuran={len(svg)/1024:.1f}KB waktu={time.time()-t0:.1f}s "
        f"-> {args.output}")
    if args.preview:
        if libs["cairosvg"] is None:
            log("preview dilewati: cairosvg absen di python ini")
        else:
            png = args.preview + ".render.png"
            libs["cairosvg"].svg2png(url=args.output, write_to=png,
                                     output_width=W, output_height=H)
            orig = Image.open(args.input).convert("RGB")
            rend = Image.open(png).convert("RGB")
            sheet = Image.new("RGB", (W * 2 + 8, H), "white")
            sheet.paste(orig, (0, 0)); sheet.paste(rend, (W + 8, 0))
            sheet.save(args.preview)
            log(f"preview side-by-side -> {args.preview}")

if __name__ == "__main__":
    main()
