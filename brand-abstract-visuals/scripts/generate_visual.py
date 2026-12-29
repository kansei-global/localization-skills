#!/usr/bin/env python3
"""
generate_visual.py - deterministic first draft of an abstract article image (SVG).

Usage:
  python3 generate_visual.py --tokens TOKENS.json --slug ARTICLE-SLUG
          --composition converge|diverge|sequence|filter|network|layers|compare|cycle
          --variant hero|mid|closing --out FILE.svg
          [--title "Short alt text"] [--decorative] [--dark] [--unit 75]

What it does:
  Draws one composition from a small visual grammar (dots, straight lines,
  circles and arcs on a dot grid) using only the colors in TOKENS.json.
  The same slug, composition and variant always give the same file. A
  different slug changes counts and positions, so two articles that share a
  composition do not look identical.

  hero    1200 x 675, light background, the whole idea
  mid     1200 x 800, light background, the mechanism
  closing 1200 x 675, dark background by default, the resolution

TOKENS.json keys (hex colors):
  paper, paper_alt, ink, ink_alt, line, line_soft, accent

The output is a starting point. Open it, compare it with the article's
argument, and edit the SVG by hand. Then run svg_check.py.

Standard library only. Writes one local file. No network access.
"""
import argparse
import hashlib
import json
import math
import sys

REQUIRED = ["paper", "paper_alt", "ink", "ink_alt", "line", "line_soft", "accent"]
SIZES = {"hero": (1200, 675), "mid": (1200, 800), "closing": (1200, 675)}


class Rng:
    """Small linear congruential generator, so output never depends on the Python version."""

    def __init__(self, text):
        self.state = int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:12], 16)

    def next(self):
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        return (self.state >> 33) / float(1 << 31)

    def pick(self, lo, hi):
        return lo + int(self.next() * (hi - lo + 1))

    def shuffle(self, items):
        items = list(items)
        for i in range(len(items) - 1, 0, -1):
            j = self.pick(0, i)
            items[i], items[j] = items[j], items[i]
        return items


def n(x):
    """Format a number with at most one decimal."""
    s = "%.1f" % x
    return s[:-2] if s.endswith(".0") else s


class Canvas:
    def __init__(self, w, h, unit, tok, dark):
        self.w, self.h, self.u = w, h, unit
        self.cols = int(w // unit)
        self.rows = int(h // unit)
        self.dark = dark
        self.bg0 = tok["ink"] if dark else tok["paper"]
        self.bg1 = tok["ink_alt"] if dark else tok["paper_alt"]
        self.strong = tok["line_soft"] if dark else tok["line"]
        self.soft = tok["line"] if dark else tok["line_soft"]
        self.accent = tok["accent"]
        self.out = []

    def gx(self, col):
        return (col + 0.5) * self.u

    def gy(self, row):
        return (row + 0.5) * self.u

    def line(self, x1, y1, x2, y2, strong=False, opacity=None):
        self.out.append('<path d="M%s %s L%s %s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (
            n(x1), n(y1), n(x2), n(y2), self.strong if strong else self.soft_line(),
            "3" if strong else "1.5", self.op(opacity)))

    def soft_line(self):
        return self.strong if self.dark else self.soft

    def op(self, opacity):
        return "" if opacity is None else ' opacity="%s"' % n(opacity)

    def ring(self, x, y, r, opacity=None, strong=False):
        self.out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (
            n(x), n(y), n(r), self.strong, "3" if strong else "1.5", self.op(opacity)))

    def arc(self, x, y, r, a0, a1, opacity=None):
        x0, y0 = x + r * math.cos(a0), y + r * math.sin(a0)
        x1, y1 = x + r * math.cos(a1), y + r * math.sin(a1)
        large = 1 if abs(a1 - a0) > math.pi else 0
        self.out.append('<path d="M%s %s A%s %s 0 %d 1 %s %s" fill="none" stroke="%s" stroke-width="1.5"%s/>' % (
            n(x0), n(y0), n(r), n(r), large, n(x1), n(y1), self.strong, self.op(opacity)))

    def node(self, x, y, kind="open", r=9):
        if kind == "accent":
            self.out.append('<circle cx="%s" cy="%s" r="15" fill="%s"/>' % (n(x), n(y), self.accent))
        elif kind == "solid":
            self.out.append('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (n(x), n(y), n(r), self.strong))
        else:
            self.out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="1.5"/>' % (
                n(x), n(y), n(r), self.bg0, self.strong))

    def svg(self, title, decorative):
        u = n(self.u)
        half = n(self.u / 2.0)
        if decorative:
            head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" aria-hidden="true">' % (self.w, self.h)
            label = []
        else:
            head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t">' % (
                self.w, self.h)
            safe = title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            label = ['  <title id="t">%s</title>' % safe]
        parts = [head] + label + [
            "  <defs>",
            '    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">',
            '      <stop offset="0" stop-color="%s"/>' % self.bg0,
            '      <stop offset="1" stop-color="%s"/>' % self.bg1,
            "    </linearGradient>",
            '    <pattern id="grid" width="%s" height="%s" patternUnits="userSpaceOnUse">' % (u, u),
            '      <circle cx="%s" cy="%s" r="1.5" fill="%s"/>' % (half, half, self.soft),
            "    </pattern>",
            "  </defs>",
            '  <rect width="%d" height="%d" fill="url(#bg)"/>' % (self.w, self.h),
            '  <rect width="%d" height="%d" fill="url(#grid)" opacity="0.7"/>' % (self.w, self.h),
        ]
        parts += ["  " + p for p in self.out]
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


def spread_rows(c, rng, count, avoid):
    rows = [r for r in range(1, c.rows - 1) if r != avoid]
    return sorted(rng.shuffle(rows)[:count])


def converge(c, rng, flip=False):
    mid = c.rows // 2
    count = rng.pick(5, 8)
    rows = spread_rows(c, rng, min(count, c.rows - 3), mid)
    near, far = (c.cols - 5, 1) if not flip else (4, c.cols - 2)
    fx, fy = c.gx(near), c.gy(mid)
    pts = []
    for r in rows:
        col = far + (rng.pick(0, 3) if not flip else -rng.pick(0, 3))
        pts.append((c.gx(col), c.gy(r)))
        c.line(pts[-1][0], pts[-1][1], fx, fy)
    edge = c.w if not flip else 0     # the strong line runs on to the edge past the focus
    c.line(c.gx(far), fy, fx, fy, strong=True)
    c.line(fx, fy, edge, fy, strong=True)
    for p in pts:
        c.node(p[0], p[1])
    c.node(c.gx(far), fy, "solid")
    c.ring(fx, fy, c.u * 0.8)
    c.ring(fx, fy, c.u * 0.48, opacity=0.6)
    c.node(fx, fy, "accent")


def diverge(c, rng):
    converge(c, rng, flip=True)


def sequence(c, rng):
    mid = c.rows // 2
    steps = rng.pick(4, 6)
    start, end = 2, c.cols - 3
    xs = [c.gx(start + (end - start) * i / float(steps - 1)) for i in range(steps)]
    y = c.gy(mid)
    c.line(0, y, xs[-1], y, strong=True)
    for i, x in enumerate(xs[:-1]):
        off = rng.pick(1, 2) * (1 if i % 2 == 0 else -1)
        yy = c.gy(mid + off)
        c.line(x, y, x, yy)
        c.node(x, yy)
        c.node(x, y, "solid")
    c.ring(xs[-1], y, c.u * 0.8)
    c.node(xs[-1], y, "accent")


def filt(c, rng):
    mid = c.rows // 2
    half = min(mid - 1, rng.pick(2, 3))
    rows = list(range(mid - half, mid + half + 1))
    g1, g2 = c.cols // 2 - 2, c.cols // 2 + 2
    x0, xe = c.gx(2), c.gx(c.cols - 3)
    c.line(c.gx(g1), c.gy(rows[0]) - c.u, c.gx(g1), c.gy(rows[-1]) + c.u, strong=True)
    c.line(c.gx(g2), c.gy(mid - 1) - c.u / 2.0, c.gx(g2), c.gy(mid + 1) + c.u / 2.0, strong=True)
    for r in rows:
        y = c.gy(r)
        d = abs(r - mid)
        if d == 0:
            c.line(x0, y, xe, y, strong=True)
            c.node(x0, y, "solid")
            c.ring(xe, y, c.u * 0.48, opacity=0.6)
            c.node(xe, y, "accent")
        elif d == 1:
            c.line(x0, y, c.gx(g2), y)
            c.node(x0, y)
            c.node(c.gx(g2), y, r=6)
        else:
            c.line(x0, y, c.gx(g1), y)
            c.node(x0, y)
            c.node(c.gx(g1), y, r=6)


def network(c, rng):
    count = rng.pick(8, 11)
    cells = [(col, row) for col in range(1, c.cols - 1) for row in range(1, c.rows - 1)]
    chosen = rng.shuffle(cells)[:count]
    pts = [(c.gx(a), c.gy(b)) for a, b in chosen]
    hub = min(range(count), key=lambda i: (pts[i][0] - c.w / 2.0) ** 2 + (pts[i][1] - c.h / 2.0) ** 2)
    edges = set()
    for i in range(count):
        order = sorted((j for j in range(count) if j != i),
                       key=lambda j: (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2)
        for j in order[:2]:
            edges.add((min(i, j), max(i, j)))
    for i, j in sorted(edges):
        c.line(pts[i][0], pts[i][1], pts[j][0], pts[j][1], strong=(hub in (i, j)))
    for i, p in enumerate(pts):
        if i != hub:
            c.node(p[0], p[1])
    c.ring(pts[hub][0], pts[hub][1], c.u * 0.8)
    c.node(pts[hub][0], pts[hub][1], "accent")


def layers(c, rng):
    cx, cy = c.gx(c.cols // 2 - 2 + rng.pick(0, 3)), c.gy(c.rows // 2)
    count = min(rng.pick(3, 5), int((c.h / 2.0 - c.u / 2.0) // c.u))   # rings stay inside the canvas
    for i in range(count):
        r = c.u * (i + 1)
        c.ring(cx, cy, r, opacity=max(0.25, 0.9 - i * 0.2))
    turn = rng.pick(0, 11) * math.pi / 6.0
    for i in range(min(3, count)):
        a = turn + i * (2 * math.pi / 3.0)
        r = c.u * (i + 1)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        c.line(cx, cy, x, y)
        c.node(x, y)
    c.line(0, cy, cx, cy, strong=True)
    c.node(cx, cy, "accent")


def compare(c, rng):
    mid = c.rows // 2
    top, bottom = c.gy(mid - 2), c.gy(mid + 2)
    x0, x1 = c.gx(2), c.gx(c.cols - 3)
    stops = rng.pick(3, 5)
    c.line(x0, top, x1, top)
    c.line(x0, bottom, x1, bottom, strong=True)
    for i in range(stops):
        x = x0 + (x1 - x0) * i / float(stops - 1)
        c.node(x, top)
        if i < stops - 1:
            c.node(x, bottom, "solid")
    c.line(c.gx(c.cols // 2), top, c.gx(c.cols // 2), bottom, opacity=0.6)
    c.ring(x1, bottom, c.u * 0.8)
    c.node(x1, bottom, "accent")


def cycle(c, rng):
    cx, cy = c.w / 2.0, c.gy(c.rows // 2)
    r = c.u * min(3, (c.rows - 2) // 2)
    count = rng.pick(4, 6)
    turn = rng.pick(0, 5) * math.pi / 3.0
    gap = 0.22
    for i in range(count):
        a0 = turn + i * 2 * math.pi / count + gap
        a1 = turn + (i + 1) * 2 * math.pi / count - gap
        c.arc(cx, cy, r, a0, a1)
    for i in range(count):
        a = turn + i * 2 * math.pi / count
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if i == 0:
            c.ring(x, y, c.u * 0.48, opacity=0.6)
            c.node(x, y, "accent")
        else:
            c.node(x, y, "solid" if i == 1 else "open")
    c.ring(cx, cy, c.u, opacity=0.4)


COMPOSITIONS = {"converge": converge, "diverge": diverge, "sequence": sequence, "filter": filt,
                "network": network, "layers": layers, "compare": compare, "cycle": cycle}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Deterministic abstract SVG draft from brand tokens.")
    ap.add_argument("--tokens", required=True)
    ap.add_argument("--slug", required=True, help="article slug or any stable id, used as the seed")
    ap.add_argument("--composition", required=True, choices=sorted(COMPOSITIONS))
    ap.add_argument("--variant", required=True, choices=sorted(SIZES))
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="", help="short alt text placed in <title>")
    ap.add_argument("--decorative", action="store_true", help='mark the image aria-hidden="true", no title')
    ap.add_argument("--dark", action="store_true", help="force the dark background")
    ap.add_argument("--light", action="store_true", help="force the light background")
    ap.add_argument("--unit", type=float, default=75.0, help="grid unit in px (default 75)")
    args = ap.parse_args(argv)

    try:
        with open(args.tokens, "r", encoding="utf-8") as fh:
            tok = json.load(fh)
    except (OSError, ValueError) as exc:
        print("error: cannot read tokens: %s" % exc, file=sys.stderr)
        return 2
    missing = [k for k in REQUIRED if k not in tok]
    if missing:
        print("error: tokens file is missing: %s" % ", ".join(missing), file=sys.stderr)
        return 2
    if not args.decorative and not args.title:
        print("error: give --title with a short description, or --decorative", file=sys.stderr)
        return 2
    if args.unit < 40 or args.unit > 150:
        print("error: --unit must be between 40 and 150", file=sys.stderr)
        return 2

    w, h = SIZES[args.variant]
    dark = args.dark or (args.variant == "closing" and not args.light)
    canvas = Canvas(w, h, args.unit, tok, dark)
    rng = Rng("%s|%s|%s" % (args.slug, args.composition, args.variant))
    COMPOSITIONS[args.composition](canvas, rng)
    with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(canvas.svg(args.title, args.decorative))
    print("wrote %s (%s, %s, %dx%d, %s)" % (args.out, args.composition, args.variant, w, h,
                                            "dark" if dark else "light"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
