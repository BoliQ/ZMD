# -*- coding: utf-8 -*-
"""生成 8 个 64px 技能图标（原创矢量，带外发光）到 icons/ 目录"""
from PIL import Image, ImageDraw, ImageFilter
import math
import os
import sys

S = 64
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "app", "icons")


def shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color[:3]) + (255,)


def make(kind, color):
    L = Image.new("RGBA", (S * 3, S * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    c = S * 1.5
    R = S * 0.84

    if kind == "hex":                       # 战技
        pts = [(c + R * math.cos(a), c + R * math.sin(a))
               for a in [i * math.pi / 3 - math.pi / 2 for i in range(6)]]
        d.polygon(pts, fill=shade(color, 0.45), outline=shade(color, 1.1))
        d.line(pts + [pts[0]], fill=shade(color, 1.3), width=6)
    elif kind == "rings":                   # 连携
        d.ellipse([c - R * .95, c - R * .55, c + R * .15, c + R * .55],
                  outline=shade(color, 1.05), width=7)
        d.ellipse([c - R * .15, c - R * .55, c + R * .95, c + R * .55],
                  outline=shade(color, .95), width=7)
    elif kind == "star":                    # 终结
        pts = []
        for i in range(8):
            a = i * math.pi / 4 - math.pi / 2
            rr = R if i % 2 == 0 else R * .34
            pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
        d.polygon(pts, fill=shade(color, .9), outline=shade(color, 1.25))
    elif kind == "burst":                   # 印记爆发
        for i in range(12):
            a = i * math.pi / 6
            r0, r1 = R * .26, R * (1.0 if i % 2 == 0 else .66)
            d.line([(c + math.cos(a) * r0, c + math.sin(a) * r0),
                    (c + math.cos(a) * r1, c + math.sin(a) * r1)],
                   fill=shade(color, 1.05), width=7)
        d.ellipse([c - R * .2, c - R * .2, c + R * .2, c + R * .2], fill=shade(color, 1.3))
    elif kind == "cross":                   # 处决
        d.ellipse([c - R * .72, c - R * .72, c + R * .72, c + R * .72],
                  outline=shade(color, 1.05), width=7)
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            d.line([(c + dx * R * .72, c + dy * R * .72),
                    (c + dx * R * 1.02, c + dy * R * 1.02)], fill=shade(color, 1.15), width=7)
        d.ellipse([c - 6, c - 6, c + 6, c + 6], fill=shade(color, 1.3))
    elif kind == "chev":                    # 闪避
        for ox in (-R * .42, R * .12):
            d.line([(c + ox - R * .3, c - R * .55), (c + ox + R * .28, c),
                    (c + ox - R * .3, c + R * .55)], fill=shade(color, 1.05),
                   width=8, joint="curve")
    elif kind == "arc":                     # 姿态
        d.arc([c - R * .9, c - R * .9, c + R * .9, c + R * .9],
              start=35, end=325, fill=shade(color, 1.1), width=8)
        d.ellipse([c - R * .2, c - R * .2, c + R * .2, c + R * .2], fill=shade(color, 1.3))
    elif kind == "slash":                   # 普攻
        for ox in (-R * .34, R * .34):
            d.line([(c + ox - R * .26, c + R * .72), (c + ox + R * .26, c - R * .72)],
                   fill=shade(color, 1.0), width=8)
        d.line([(c - R * .6, c + R * .9), (c + R * .6, c + R * .9)], fill=shade(color, .45), width=5)

    im = L.resize((S, S), Image.LANCZOS)
    g = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g.paste(im, (0, 0), im)
    g = g.filter(ImageFilter.GaussianBlur(7))
    g.putalpha(g.split()[3].point(lambda v: int(v * .9)))
    return Image.alpha_composite(Image.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 0, 0)), g), im)


PLAN = [
    ("skill", "hex",   (63, 214, 196)),
    ("chain", "rings", (232, 163, 61)),
    ("ult",   "star",  (155, 123, 255)),
    ("mark",  "burst", (255, 138, 96)),
    ("exec",  "cross", (224, 83, 61)),
    ("dodge", "chev",  (79, 209, 139)),
    ("buff",  "arc",   (217, 140, 224)),
    ("atk",   "slash", (150, 168, 192)),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, kind, col in PLAN:
        make(kind, col).save(os.path.join(OUT, name + ".png"))
    print("icons ->", os.path.abspath(OUT))
