#!/usr/bin/env python3
"""WCAG 2.1 contrast checker: ratio + nearest passing fg suggestion.

Usage: contrast_check.py --fg #FFFFFF --bg #6E63E8 [--large]
Exit 0 if passes the applicable threshold, 1 if fails, 2 on bad input.
"""
import argparse, colorsys, sys

def parse_hex(s):
    s = s.strip().lstrip('#')
    if len(s) == 3:
        s = ''.join(c * 2 for c in s)
    if len(s) != 6:
        raise ValueError(f"hex tidak valid: {s!r}")
    return tuple(int(s[i:i+2], 16) / 255 for i in (0, 2, 4))

def to_hex(rgb):
    return '#' + ''.join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)

def luminance(rgb):
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

def ratio(fg, bg):
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)

def suggest(fg, bg, target):
    """Nearest fg (same hue/sat, lightness stepped) reaching target."""
    h, l, s = colorsys.rgb_to_hls(*fg)
    best = None
    for i in range(1001):
        for cand_l in (l - i / 1000, l + i / 1000):
            if 0 <= cand_l <= 1:
                cand = colorsys.hls_to_rgb(h, cand_l, s)
                if ratio(cand, bg) >= target:
                    return cand
    return (0, 0, 0) if ratio((0, 0, 0), bg) >= ratio((1, 1, 1), bg) else (1, 1, 1)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--fg', required=True)
    ap.add_argument('--bg', required=True)
    ap.add_argument('--large', action='store_true',
                    help='large text/UI threshold 3.0 instead of 4.5')
    a = ap.parse_args()
    try:
        fg, bg = parse_hex(a.fg), parse_hex(a.bg)
    except ValueError as e:
        print(e, file=sys.stderr); return 2
    r = ratio(fg, bg)
    target = 3.0 if a.large else 4.5
    print(f"fg {to_hex(fg)} on bg {to_hex(bg)}: ratio {r:.2f}:1")
    print(f"normal text >=4.5: {'PASS' if r >= 4.5 else 'FAIL'}; "
          f"large text/UI >=3.0: {'PASS' if r >= 3.0 else 'FAIL'}")
    if r < target:
        sug = suggest(fg, bg, target)
        print(f"saran fg terdekat lolos {target}: {to_hex(sug)} "
              f"(ratio {ratio(sug, bg):.2f}:1) — atau gelapkan/terangkan bg")
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
