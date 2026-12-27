#!/usr/bin/env python3
"""Audit mekanis human-pen-tool-logic (inverse-vector-engine v2.3).

Memeriksa SVG: open stroke centerline (round cap/join), clipPath
clip-mask shading, dan kepadatan anchor kasar per path.
Hanya stdlib. Exit 0 selalu kecuali file tidak terbaca; temuan
dilaporkan sebagai ringkasan, bukan vonis visual.
"""
import argparse, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

def local(tag): return tag.rsplit('}', 1)[-1]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', required=True)
    ap.add_argument('--report')
    a = ap.parse_args()
    tree = ET.parse(a.input)
    root = tree.getroot()
    paths = [e for e in root.iter() if local(e.tag) == 'path']
    clips = [e for e in root.iter() if local(e.tag) == 'clipPath']
    stroke_paths, round_ok, dense = [], 0, []
    for p in paths:
        d = p.get('d', '')
        anchors = len(re.findall(r'[MLCQAZmlcqaz]', d))
        if p.get('stroke') and p.get('fill') in (None, 'none'):
            stroke_paths.append(p.get('id', '?'))
            if p.get('stroke-linecap') == 'round' and p.get('stroke-linejoin') == 'round':
                round_ok += 1
        if anchors > 400:
            dense.append({'id': p.get('id', '?'), 'commands': anchors})
    result = {
        'input': a.input, 'paths': len(paths),
        'open_stroke_centerline': len(stroke_paths),
        'round_cap_join': round_ok,
        'clip_paths': [c.get('id') for c in clips],
        'very_dense_paths_gt400cmd': dense[:20],
        'notes': 'Anchor rapat tanpa ekstrem/infleksi/corner perlu fit ulang; '
                 'garis tipis wajib open stroke; shading wajib clip-mask base-shape.',
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if a.report:
        Path(a.report).write_text(json.dumps(result, indent=2, ensure_ascii=False))
    return 0

if __name__ == '__main__':
    sys.exit(main())
