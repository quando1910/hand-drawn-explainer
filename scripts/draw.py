#!/usr/bin/env python3
"""Draw a hand-drawn infographic from JSON.  Usage: python draw.py spec.json out.png
Requires: pip install pillow cairocffi"""
import json, math, random, sys
from pathlib import Path
import cairocffi as cairo
from PIL import Image, ImageChops, ImageDraw, ImageFont

W, H = 1600, 900
FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
COL = {"paper": "#f3eee3", "navy": "#2d3a4f", "red": "#c94c33", "gray": "#5f6673"}
PANEL_Y, PANEL_H, ART_H, X0, X1, GAP = 185, 541, 390, 128, 1520, 72


def rgb(c):
    c = COL.get(c, c).lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


class Pen:
    def __init__(self, ctx):
        self.c, self.rng = ctx, random.Random(7)

    def stroke(self, pts, color="navy", width=3.0, amp=1.3, close=False):
        """Wobbly polyline: smooth perpendicular wave offset."""
        c, r = self.c, self.rng
        pts = list(pts) + ([pts[0]] if close else [])
        c.set_source_rgb(*[v / 255 for v in rgb(color)])
        c.set_line_width(width)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            d = math.hypot(x2 - x1, y2 - y1)
            if d == 0:
                continue
            nx, ny = -(y2 - y1) / d, (x2 - x1) / d
            n = max(2, int(d / 5))
            phase, wave = r.uniform(0, 6.3), r.uniform(70, 110)
            a = amp * min(1.0, d / 60 + 0.35)
            for i in range(n + 1):
                t = i / n
                o = a * math.sin(phase + t * d / wave * 6.283)
                p = (x1 + (x2 - x1) * t + nx * o, y1 + (y2 - y1) * t + ny * o)
                c.line_to(*p) if i else c.move_to(*p)
            c.stroke()

    def rect(self, x, y, w, h, **k):
        self.stroke([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, **k)

    def circle(self, x, y, r, **k):
        n = max(12, int(r / 2))
        self.stroke([(x + r * math.cos(i / n * 6.283), y + r * math.sin(i / n * 6.283))
                     for i in range(n)], close=True, **{"amp": 0.7, **k})


texts, warnings = [], []


def text(x, y, s, size, color="navy", bold=False, max_w=None, anchor="ls"):
    """Queue text for later; shrink to fit max_w. Returns width."""
    path = str(FONTS / f"JetBrainsMono-{'Bold' if bold else 'Regular'}.ttf")
    font, asked = ImageFont.truetype(path, size), size
    while max_w and font.getlength(s) > max_w and size > 10:
        size -= 1
        font = ImageFont.truetype(path, size)
    if size < asked * 0.85:
        warnings.append(f"Text too long, shrunk to {size}px: {s!r}")
    texts.append(((x, y), s, font, rgb(color), anchor))
    return font.getlength(s)


def art(pen, item, ox, oy, pw, accent):
    kind, color = item["type"], item.get("color", accent)
    k = {"color": color, "width": item.get("width", 3.0)}
    if kind == "rect":
        x, y, w, h = item["at"]
        pen.rect(ox + x, oy + y, w, h, **k)
        xs, ys = [x, x + w], [y, y + h]
    elif kind in ("line", "poly"):
        pts = item["points"]
        pen.stroke([(ox + x, oy + y) for x, y in pts], close=item.get("close", False), **k)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    elif kind == "circle":
        x, y, r = item["at"]
        pen.circle(ox + x, oy + y, r, **k)
        xs, ys = [x - r, x + r], [y - r, y + r]
    elif kind == "text":
        x, y = item["at"]
        w = text(ox + x, oy + y, item["text"], item.get("size", 34), color,
                 item.get("bold", True), max_w=pw - x - 24)
        xs, ys = [x, x + w], [y, y]
    else:
        sys.exit(f"Unknown type: {kind}")
    if min(xs) < 10 or max(xs) > pw - 10 or min(ys) < 60 or max(ys) > ART_H + 4:
        warnings.append(f"Shape outside the art area: {item}")


def main(spec_path, out):
    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    panels = spec["panels"]
    if not 1 <= len(panels) <= 3:
        sys.exit("Need 1 to 3 panels")

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(*[v / 255 for v in rgb("paper")])
    ctx.paint()
    pen = Pen(ctx)

    tw = text(X0, 101, spec["title"].upper(), 34, "red", True, max_w=X1 - X0)
    pen.stroke([(X0, 123), (min(X1, X0 + max(tw * 1.3, 500)), 123)],
               "red", 3, amp=1.8)

    n = len(panels)
    pw = (X1 - X0 - GAP * (n - 1)) / n
    for i, p in enumerate(panels):
        x, y = X0 + i * (pw + GAP), PANEL_Y
        accent = p.get("color", "red" if i == n - 1 and n > 1 else "navy")
        pen.rect(x, y, pw, PANEL_H, color=accent, width=3.5)
        lw = text(x + 14, y + 27, p["label"].upper(), 19, accent, True, max_w=pw - 60)
        pen.stroke([(x + lw + 30, y), (x + lw + 30, y + 41), (x, y + 41)], accent, 2.5)
        if p.get("ground", True):
            pen.stroke([(x + 40, y + ART_H), (x + pw - 40, y + ART_H)], "navy", 2.5)
        for item in p.get("art", []):
            art(pen, item, x, y, pw, accent)
        text(x + 40, y + 457, p["caption"], 22, accent, True, max_w=pw - 56)
        if p.get("note"):
            text(x + 40, y + 497, p["note"], 21, "gray", max_w=pw - 56)

    if spec.get("takeaway"):
        pen.stroke([(X0, 776), (X0, 790), (X1, 790), (X1, 776)], "navy", 2.5)
        pen.stroke([(824, 790), (824, 803)], "navy", 2.5)
        text(824, 835, spec["takeaway"], 20, "gray", max_w=X1 - X0, anchor="ms")
    if spec.get("footer_left"):
        text(X0, 874, spec["footer_left"], 19, "gray", True, max_w=600)
    if spec.get("footer_right"):
        text(X1, 874, spec["footer_right"], 19, "gray", True, max_w=600, anchor="rs")

    surf.flush()
    img = Image.frombuffer("RGBA", (W, H), bytes(surf.get_data()), "raw", "BGRA",
                           surf.get_stride(), 1).convert("RGB")
    d = ImageDraw.Draw(img)
    for xy, s, font, color, anchor in texts:
        d.text(xy, s, font=font, fill=color, anchor=anchor)
    # paper grain
    random.seed(3)
    noise = Image.frombytes("L", (W, H), random.randbytes(W * H)).point(lambda v: 122 + v // 20)
    img = ImageChops.add(img, Image.merge("RGB", [noise] * 3), 1, -128)
    img.save(out)
    for w in warnings:
        print("WARNING:", w)
    print("Saved", out)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
