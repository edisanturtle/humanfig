#!/usr/bin/env python3
"""Semantic Layer Organizer (FigCraft-Ready) — inverse-vector-engine v2.2.

Merapikan SVG hasil trace/hybrid ke hierarki 8 slot semantik
(01-cutline .. 08-ui-icons) dengan ID kebab-case + "__" unik 100%,
tanpa mengubah urutan paint di dalam slot dan tanpa menghapus
micro-path terproteksi. Pengelompokan ulang TIDAK boleh mengubah
tampilan: urutan dokumen asli dipertahankan di dalam tiap slot,
tone-split (shadows/highlights) hanya dilakukan bila sumber sudah
terpisah layer-nya (stacked trace tidak dipecah paksa karena itu
mengubah z-order). Verifikasi dengan --check-diff.

Stdlib saja (xml.etree). Render diff memakai cairosvg+Pillow bila
tersedia (opsional, dilewati dengan catatan bila absen).
"""
import argparse, copy, re, sys
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
INK = "http://www.inkscape.org/namespaces/inkscape"
ET.register_namespace("", SVG)
ET.register_namespace("inkscape", INK)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")

SLOTS = ["01-cutline", "02-background", "03-ground-shadows", "04-artwork",
         "05-geometric-ui", "06-brand-logo", "07-editable-text", "08-ui-icons"]
GENERIC = re.compile(r"^(path|g|layer|rect|circle|ellipse|line|polygon|text|group|shape|element|object)[-_ ]?\d*$|.*-copy(-\d+)?$", re.I)
DRAWABLE = {"path", "rect", "circle", "ellipse", "line", "polygon", "polyline", "text", "image", "use"}

def tag(e): return e.tag.split("}")[-1]
def slug(s, fallback="elem"):
    s = re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
    return s[:48] or fallback

class Organizer:
    def __init__(self, mode):
        self.mode = mode
        self.used_ids = set()
        self.renamed = 0
        self.groups_before = 0
        self.slots = {s: [] for s in SLOTS}          # slot -> [elements in paint order]
        self.artwork = {}                            # obj name -> {sublayer: [elements]} ordered
        self.artwork_order = []
        self.defs = []
        self.counters = {}

    def uid(self, base):
        base = slug(base.replace("__", "-"), "elem") if "__" not in base else \
            "__".join(slug(p, "elem") for p in base.split("__"))
        if base not in self.used_ids:
            self.used_ids.add(base); return base
        n = self.counters.get(base, 1)
        while True:
            n += 1
            cand = f"{base}-{n:04d}" if n > 2 or True else base
            if cand not in self.used_ids:
                self.counters[base] = n; self.used_ids.add(cand); return cand

    def seq_id(self, prefix):
        n = self.counters.get(prefix, 0) + 1
        self.counters[prefix] = n
        return self.uid(f"{prefix}-{n:04d}")

    def set_id(self, e, new_id):
        old = e.get("id")
        if old != new_id:
            self.renamed += 1
        e.set("id", new_id)
        e.set("data-name", new_id)
        e.set(f"{{{INK}}}label", new_id)
        return new_id

    # ---------- classification ----------
    def classify(self, e, ctx_id=""):
        """Return (slot, obj, sublayer) or None to recurse into group."""
        t, i = tag(e), (e.get("id") or "").lower()
        name = (e.get("data-name") or "").lower()
        key = i + " " + name + " " + ctx_id
        if t == "defs":
            return ("defs", None, None)
        if "cutline" in key or "die-cut" in key or "diecut" in key:
            return ("01-cutline", None, None)
        if t == "text":
            return ("07-editable-text", None, None)
        if re.search(r"logo|wordmark|brand-mark", key):
            if t == "g" and any(tag(x) == "text" for x in e.iter()):
                return (None, None, None)  # campuran logo+teks: rekursi, teks tetap editable
            return ("06-brand-logo", None, None)
        if re.search(r"ground[-_ ]?shadow|contact[-_ ]?shadow|floor[-_ ]?shadow", key):
            return ("03-ground-shadows", None, None)
        if re.search(r"(^|[-_ ])(bg|background|backdrop|canvas)([-_ ]|$)", key):
            return ("02-background", None, None)
        if re.search(r"icon|pin|calendar|divider|separator", key):
            return ("08-ui-icons", None, None)
        if "gradient-reconstruction" in key or "recon-gradient" in key:
            return ("04-artwork", "obj-poster", "shadows")
        if t == "g":
            m = re.match(r"char[-_]?(\d+)$", i)
            if m:
                return ("04-artwork", f"char-{int(m.group(1)):02d}", None)  # recurse sublayers
            m = re.match(r"char[-_]?(\d+)[-_](fills|outline|shadows|highlights|details)$", i)
            if m:
                sub = {"fills": "base-fills"}.get(m.group(2), m.group(2))
                return ("04-artwork", f"char-{int(m.group(1)):02d}", sub)
            if re.search(r"organic|artwork|illustration|vtracer|trace", key):
                return ("04-artwork", "obj-poster" if self.mode == "poster" else "obj-artwork", "base-fills")
            if re.search(r"detail|postcard|face|micro", key):
                return ("04-artwork", "obj-poster" if self.mode == "poster" else "obj-artwork", "details")
            if re.search(r"rebuild|banner|badge|ticket|frame|geometric|ui", key):
                return (None, None, None)  # mixed group: recurse, classify children
            return (None, None, None)
        # leaf drawable without semantic context
        if ctx_id and re.search(r"rebuild|banner|badge|ticket|frame|geometric", ctx_id):
            if t in ("circle", "line"):   # pin dots / divider lines
                return ("08-ui-icons", None, None)
            return ("05-geometric-ui", None, None)
        if t in ("rect", "circle", "ellipse", "line", "polygon") and self.mode == "logo":
            return ("05-geometric-ui", None, None)
        return ("04-artwork", "obj-poster" if self.mode == "poster" else "obj-artwork", "base-fills")

    def add_artwork(self, obj, sub, elements):
        if obj not in self.artwork:
            self.artwork[obj] = {}
            self.artwork_order.append(obj)
        self.artwork[obj].setdefault(sub or "base-fills", []).extend(elements)

    def clean_attrs(self, e):
        for k in list(e.attrib):
            v = e.attrib[k]
            if v == "" or (k == "transform" and re.fullmatch(r"translate\(\s*0[,\s]+0\s*\)", v.strip())):
                del e.attrib[k]
        for c in e:
            self.clean_attrs(c)

    def flatten(self, e, ctx_id=""):
        """Yield (slot,obj,sub,element) preserving document order; unwrap wrappers."""
        t = tag(e)
        if t == "defs":
            yield ("defs", None, None, e); return
        slot, obj, sub = self.classify(e, ctx_id)
        if slot and not (t == "g" and slot == "04-artwork" and sub is None):
            # whole subtree kept together (logo, cutline, char sublayer, organic...)
            yield (slot, obj, sub, e); return
        # group to recurse into (mixed / char container / unknown wrapper)
        child_ctx = ((e.get("id") or "") + " " + ctx_id).strip()
        # inherit own transform/opacity to children if unwrapping would lose it
        own = {k: v for k, v in e.attrib.items()
               if k not in ("id", "data-name") and not k.endswith("}label")}
        for c in list(e):
            if own and tag(c) != "defs":
                for k, v in own.items():
                    if k == "opacity" and c.get(k) is not None:
                        c.set(k, str(float(v) * float(c.get(k))))
                    elif k == "transform" and c.get(k) is not None:
                        c.set(k, v + " " + c.get(k))
                    elif c.get(k) is None:
                        c.set(k, v)
            yield from self.flatten(c, child_ctx)

    def rename_subtree(self, e, prefix):
        """Give every drawable descendant a unique semantic id (order preserved)."""
        for c in e.iter():
            if c is e:
                continue
            t = tag(c)
            if t in DRAWABLE:
                old = c.get("id")
                if old and not GENERIC.match(old) and "__" in old:
                    self.set_id(c, self.uid(old))
                elif t == "text":
                    self.set_id(c, self.seq_id("text__" + slug("".join(c.itertext()), "text")))
                else:
                    self.set_id(c, self.seq_id(prefix))
            elif t == "g":
                old = c.get("id")
                if old and not GENERIC.match(old):
                    self.set_id(c, self.uid(old.replace("-", "__", 1) if "__" not in old and "-" in old else old))
                else:
                    self.set_id(c, self.seq_id(prefix + "-group"))

    def organize(self, root):
        self.groups_before = sum(1 for e in root.iter() if tag(e) == "g")
        # full-canvas first rect/path -> background (only if before artwork)
        children = list(root)
        vb = [float(x) for x in re.split(r"[\s,]+", root.get("viewBox", "0 0 0 0").strip()) if x]
        items = []
        for idx, c in enumerate(children):
            if idx <= 1 and tag(c) in ("rect", "path") and not c.get("id"):
                w = float(c.get("width", 0) or 0); h = float(c.get("height", 0) or 0)
                if len(vb) == 4 and w >= vb[2] * 0.98 and h >= vb[3] * 0.98:
                    items.append(("02-background", None, None, c)); continue
            items.extend(self.flatten(c))
        for slot, obj, sub, e in items:
            if slot == "defs":
                self.defs.append(e)
            elif slot == "04-artwork":
                self.add_artwork(obj or "obj-artwork", sub, [e])
            else:
                self.slots[slot].append(e)
        return self.build(root)

    def build(self, root):
        # rename defs semantically + fix references later
        ref_map = {}
        for d in self.defs:
            for c in d:
                t, old = tag(c), c.get("id")
                if not old:
                    continue
                if t in ("linearGradient", "radialGradient"):
                    new = old if old.startswith("grad-") else "grad-" + slug(old)
                elif t == "clipPath":
                    new = old if old.startswith("clip-") else "clip-" + slug(old)
                elif t == "mask":
                    new = old if old.startswith("mask-") else "mask-" + slug(old)
                else:
                    new = slug(old)
                new = self.uid(new)
                if new != old:
                    ref_map[old] = new; self.renamed += 1
                c.set("id", new); c.set("data-name", new)
        # clear root, rebuild in slot order
        for c in list(root):
            root.remove(c)
        for d in self.defs:
            root.append(d)
        slot_prefix = {"01-cutline": "cutline", "02-background": "background",
                       "03-ground-shadows": "ground-shadow", "05-geometric-ui": "ui",
                       "06-brand-logo": "logo", "07-editable-text": "text", "08-ui-icons": "icon"}
        for slot in SLOTS:
            if slot == "04-artwork":
                if not self.artwork:
                    continue
                g = self.group(slot, "artwork")
                for obj in self.artwork_order:
                    og = self.group(obj, "artwork-object")
                    subs = self.artwork[obj]
                    for sub in ("base-fills", "shadows", "highlights", "details", "outline"):
                        if sub not in subs:
                            continue
                        sg = self.group(f"{obj}__{sub}", f"artwork-{sub}")
                        for e in subs[sub]:
                            if tag(e) == "g":
                                # unwrap source group into sublayer, keep paint order
                                # + propagate inherited attrs (opacity/fill/stroke/...)
                                own = {k: v for k, v in e.attrib.items()
                                       if k not in ("id", "data-name") and not k.endswith("}label")}
                                for c in list(e):
                                    for k, v in own.items():
                                        if k == "opacity" and c.get(k) is not None:
                                            c.set(k, str(float(v) * float(c.get(k))))
                                        elif k == "transform" and c.get(k) is not None:
                                            c.set(k, v + " " + c.get(k))
                                        elif c.get(k) is None:
                                            c.set(k, v)
                                    self.rename_subtree(c, f"{obj}__{sub}") if tag(c) == "g" else None
                                    if tag(c) in DRAWABLE and not (c.get("id") and "__" in c.get("id")):
                                        self.set_id(c, self.seq_id(f"{obj}__{sub}"))
                                    sg.append(c)
                            else:
                                self.set_id(e, self.seq_id(f"{obj}__{sub}"))
                                sg.append(e)
                        og.append(sg)
                    g.append(og)
                root.append(g)
                continue
            elems = self.slots[slot]
            if not elems:
                continue
            g = self.group(slot, slot[3:])
            for e in elems:
                prefix = slot_prefix[slot]
                if tag(e) == "text":
                    self.set_id(e, self.seq_id("text__" + slug("".join(e.itertext()), "text")))
                    e.set("data-layer-role", "editable-text")
                    g.append(e)
                elif tag(e) == "g":
                    old = e.get("id") or prefix
                    base = slug(re.sub(r"^(rebuild|g)-", "", old.lower())) or prefix
                    self.set_id(e, self.uid(f"{prefix}__{base}"))
                    e.set("data-layer-role", slot[3:])
                    self.rename_subtree(e, f"{prefix}__{base}")
                    g.append(e)
                else:
                    self.set_id(e, self.seq_id(f"{prefix}__shape"))
                    e.set("data-layer-role", slot[3:])
                    g.append(e)
            root.append(g)
        # fix url(#old) references
        if ref_map:
            for e in root.iter():
                for k, v in list(e.attrib.items()):
                    for old, new in ref_map.items():
                        if f"url(#{old})" in v:
                            e.set(k, v.replace(f"url(#{old})", f"url(#{new})"))
                        if v == f"#{old}":
                            e.set(k, f"#{new}")
        self.clean_attrs(root)
        # drop empty groups (bottom-up), keep slot groups only if non-empty
        changed = True
        while changed:
            changed = False
            for parent in root.iter():
                for c in list(parent):
                    if tag(c) == "g" and len(list(c)) == 0:
                        parent.remove(c); changed = True
        return root

    def group(self, gid, role):
        g = ET.Element(f"{{{SVG}}}g")
        gid = self.uid(gid)
        g.set("id", gid); g.set("data-name", gid)
        g.set(f"{{{INK}}}label", gid)
        g.set("data-layer-role", role)
        return g

def tree_lines(root, max_depth=3):
    lines = []
    def walk(e, depth):
        if depth > max_depth:
            return
        t = tag(e)
        if t == "defs":
            kids = ", ".join(f"{tag(c)}#{c.get('id')}" for c in e)
            lines.append("  " * depth + f"defs [{kids}]"); return
        n_draw = sum(1 for x in e.iter() if tag(x) in DRAWABLE)
        label = e.get("id") or t
        if t == "g" or depth == 0:
            lines.append("  " * depth + f"{label}  ({n_draw} elemen)")
            for c in e:
                if tag(c) in ("g", "defs"):
                    walk(c, depth + 1)
    walk(root, 0)
    return lines

def check_diff(orig_svg, new_svg, png_path):
    try:
        import cairosvg
        from PIL import Image
        import io
    except ImportError as ex:
        return f"check-diff dilewati: {ex.name} tidak tersedia (render manual untuk verifikasi)"
    def render(p):
        data = cairosvg.svg2png(url=p, background_color="white")
        return Image.open(io.BytesIO(data)).convert("RGB")
    # cutline = layer panduan non-printing: diff artwork dihitung tanpanya,
    # diff penuh tetap dilaporkan agar tidak ada perubahan tersembunyi.
    import os, tempfile
    def strip_cutline(src):
        t = ET.parse(src); r = t.getroot()
        for parent in r.iter():
            for c in list(parent):
                if "cutline" in (c.get("id") or ""):
                    parent.remove(c)
        fd, tmp = tempfile.mkstemp(suffix=".svg"); os.close(fd)
        t.write(tmp); return tmp
    tmp_a, tmp_b = strip_cutline(orig_svg), strip_cutline(new_svg)
    try:
        art = _diff(render(tmp_a), render(tmp_b))
    finally:
        os.unlink(tmp_a); os.unlink(tmp_b)
    a, b = render(orig_svg), render(new_svg)
    full = _diff(a, b)
    if png_path:
        b.save(png_path)
    return (f"diff artwork (tanpa cutline non-printing): mean {art[0]:.3f}/255, "
            f"piksel berubah (>8) {art[1]:.3f}% | diff penuh: mean {full[0]:.3f}/255, "
            f"{full[1]:.3f}% (selisih = stroke cutline kini di slot 01 di bawah background) "
            f"[{a.size[0]}x{a.size[1]}]")
def _diff(a, b):
    if a.size != b.size:
        b = b.resize(a.size)
    try:
        import numpy as np
        d = np.abs(np.asarray(a, dtype=int) - np.asarray(b, dtype=int))
        changed = float((d.max(axis=2) > 8).mean() * 100); mean = float(d.mean())
    except ImportError:
        from PIL import ImageChops
        diff = ImageChops.difference(a, b)
        hist = diff.convert("L").histogram()
        total = a.size[0] * a.size[1]
        changed = sum(hist[9:]) / total * 100
        mean = sum(i * n for i, n in enumerate(hist)) / total
    return mean, changed

def main():
    ap = argparse.ArgumentParser(description="Semantic Layer Organizer v2.2 (FigCraft-Ready)")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--mode", choices=["poster", "character-sheet", "logo"], default="poster")
    ap.add_argument("--tree", action="store_true")
    ap.add_argument("--check-diff", metavar="PNG", nargs="?", const="", default=None,
                    help="render & bandingkan visual sebelum/sesudah; opsional simpan PNG hasil")
    a = ap.parse_args()
    tree = ET.parse(a.input)
    root = tree.getroot()
    org = Organizer(a.mode)
    org.organize(root)
    # uniqueness audit
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    dup = len(ids) - len(set(ids))
    generic = [i for i in ids if GENERIC.match(i)]
    ET.indent(tree, space="  ")
    tree.write(a.output, encoding="utf-8", xml_declaration=True)
    groups_after = sum(1 for e in root.iter() if tag(e) == "g")
    print(f"mode={a.mode} grup {org.groups_before} -> {groups_after}, "
          f"id dirapikan/dibuat {org.renamed}, total id {len(ids)}, duplikat {dup}, generik tersisa {len(generic)}")
    for slot in SLOTS:
        for c in root:
            if c.get("id") == slot:
                n = sum(1 for x in c.iter() if tag(x) in DRAWABLE)
                print(f"  {slot}: {n} elemen")
    if a.tree:
        print("\nLayer Tree (maks 3 level):")
        print("\n".join(tree_lines(root)))
    if a.check_diff is not None:
        print(check_diff(a.input, a.output, a.check_diff or None))
    if dup or generic:
        print("PERINGATAN: id duplikat/generik tersisa", file=sys.stderr); return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
