#!/usr/bin/env python3
"""
contrast_check.py - WCAG contrast ratios for a brand palette.

Usage:
  python3 contrast_check.py PALETTE.json [--level AA|AAA] [--matrix]
                            [--suggest] [--format text|md|json]

Input (JSON):
  {
    "colors":   { "ink": "#1D2327", "paper": "#FFFFFF" },
    "semantic": { "text": "ink", "surface": "paper" },          (optional)
    "pairs":    [ { "fg": "text", "bg": "surface", "use": "body", "note": "" } ]
  }

  "use" is one of: body (normal text), large (24px regular / 18.66px bold and up),
  ui (icons, borders, focus rings, chart marks). Default is body.
  Colors may be #RGB, #RRGGBB or #RRGGBBAA. A foreground with alpha is blended
  over its background before the ratio is computed. Backgrounds must be opaque.

Options:
  --level    AA (default) or AAA.
  --matrix   Also test every color as text on every other color (report only,
             does not affect the exit code).
  --suggest  For each failing pair, propose the nearest lighter or darker
             shade that passes: once by moving the foreground, once by moving
             the background. Hue and saturation are kept. Pick one of the two.
  --format   text (default), md (Markdown table) or json.

Exit code: 0 if all declared pairs pass, 1 if any fails, 2 on input errors.
Standard library only. Reads one local file. No network access.
"""
import argparse
import colorsys
import json
import sys

THRESHOLDS = {
    "AA": {"body": 4.5, "large": 3.0, "ui": 3.0},
    "AAA": {"body": 7.0, "large": 4.5, "ui": 3.0},
}


class InputError(Exception):
    pass


def parse_hex(value):
    """Return (r, g, b, a) with channels 0..1."""
    if not isinstance(value, str) or not value.startswith("#"):
        raise InputError("not a hex color: %r" % (value,))
    h = value[1:]
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    if len(h) not in (6, 8):
        raise InputError("not a hex color: %r" % (value,))
    try:
        parts = [int(h[i:i + 2], 16) / 255.0 for i in range(0, len(h), 2)]
    except ValueError:
        raise InputError("not a hex color: %r" % (value,))
    if len(parts) == 3:
        parts.append(1.0)
    return tuple(parts)


def to_hex(rgb):
    return "#" + "".join("%02X" % int(round(max(0.0, min(1.0, c)) * 255)) for c in rgb[:3])


def blend(fg, bg):
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def luminance(rgb):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    if fg[3] < 1.0:
        fg = blend(fg, bg)
    l1, l2 = luminance(fg), luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def floor2(x):
    """Round down to 2 decimals so 4.499 is never shown as 4.50."""
    return int(x * 100) / 100.0


def suggest(fg, bg, need):
    """Nearest lightness change of fg (same hue and saturation) that passes."""
    if fg[3] < 1.0:
        fg = blend(fg, bg)
    h, l, s = colorsys.rgb_to_hls(*fg[:3])
    best = None
    for step in range(1, 1001):
        for direction in (-1, 1):
            nl = l + direction * step / 1000.0
            if nl < 0.0 or nl > 1.0:
                continue
            cand = colorsys.hls_to_rgb(h, nl, s) + (1.0,)
            # Test the value as it will be written (8-bit hex).
            cand = parse_hex(to_hex(cand))
            if ratio(cand, bg) >= need:
                best = cand
                break
        if best:
            break
    return to_hex(best) if best else None


def resolve(name, colors, semantic, seen=None):
    seen = seen or set()
    if isinstance(name, str) and name.startswith("#"):
        return name, parse_hex(name)
    if name in seen:
        raise InputError("circular reference at %r" % (name,))
    seen.add(name)
    if name in semantic:
        return resolve(semantic[name], colors, semantic, seen)
    if name in colors:
        return colors[name], parse_hex(colors[name])
    raise InputError("unknown color or token: %r" % (name,))


def load(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        raise InputError("cannot read %s: %s" % (path, exc))
    if not isinstance(data, dict) or not isinstance(data.get("colors"), dict) or not data["colors"]:
        raise InputError('the file needs a non-empty "colors" object')
    return data


def check(data, level, want_suggest):
    colors = data["colors"]
    semantic = data.get("semantic") or {}
    rows = []
    for i, pair in enumerate(data.get("pairs") or []):
        if not isinstance(pair, dict) or "fg" not in pair or "bg" not in pair:
            raise InputError('pair %d needs "fg" and "bg"' % (i + 1))
        use = pair.get("use", "body")
        if use not in THRESHOLDS[level]:
            raise InputError('pair %d: "use" must be body, large or ui' % (i + 1))
        fg_hex, fg = resolve(pair["fg"], colors, semantic)
        bg_hex, bg = resolve(pair["bg"], colors, semantic)
        if bg[3] < 1.0:
            raise InputError("pair %d: background %s must be opaque" % (i + 1, pair["bg"]))
        need = THRESHOLDS[level][use]
        r = ratio(fg, bg)
        row = {
            "fg": pair["fg"], "fg_hex": fg_hex.upper(),
            "bg": pair["bg"], "bg_hex": bg_hex.upper(),
            "use": use, "ratio": floor2(r), "required": need,
            "pass": r >= need, "note": pair.get("note", ""),
        }
        if want_suggest and not row["pass"]:
            row["suggest_fg"] = suggest(fg, bg, need)
            # The other way round: keep the foreground, move the background.
            row["suggest_bg"] = suggest(bg, blend(fg, bg) if fg[3] < 1.0 else fg, need)
        rows.append(row)
    return rows


def matrix(data, level):
    colors = data["colors"]
    out = []
    for fg_name, fg_hex in colors.items():
        fg = parse_hex(fg_hex)
        if fg[3] < 1.0:
            continue
        for bg_name, bg_hex in colors.items():
            bg = parse_hex(bg_hex)
            if fg_name == bg_name or bg[3] < 1.0:
                continue
            r = ratio(fg, bg)
            t = THRESHOLDS[level]
            grade = "body" if r >= t["body"] else ("large/ui" if r >= t["large"] else "fail")
            out.append({"fg": fg_name, "bg": bg_name, "ratio": floor2(r), "ok_for": grade})
    return out


def print_text(rows, mat, level):
    print("Declared pairs (WCAG %s)" % level)
    if not rows:
        print('  none declared. Add a "pairs" list, or use --matrix.')
    for r in rows:
        line = "  %-4s %-20s on %-20s %-5s %6.2f (needs %.1f)" % (
            "PASS" if r["pass"] else "FAIL", r["fg"], r["bg"], r["use"], r["ratio"], r["required"])
        if "suggest_fg" in r:
            tips = []
            if r.get("suggest_fg"):
                tips.append("fg %s" % r["suggest_fg"])
            if r.get("suggest_bg"):
                tips.append("bg %s" % r["suggest_bg"])
            line += "  try " + " or ".join(tips) if tips else "  no shade of these hues passes"
        print(line)
    if mat is not None:
        print("\nMatrix (text color on background color)")
        for m in mat:
            print("  %-20s on %-20s %6.2f  %s" % (m["fg"], m["bg"], m["ratio"], m["ok_for"]))
    fails = sum(1 for r in rows if not r["pass"])
    print("\n%d pair(s) checked, %d failing." % (len(rows), fails))


def print_md(rows, mat, level):
    print("| Foreground | Background | Use | Ratio | Required (%s) | Result |" % level)
    print("|---|---|---|---|---|---|")
    for r in rows:
        res = "Pass" if r["pass"] else "Fail"
        tips = []
        if r.get("suggest_fg"):
            tips.append("fg %s" % r["suggest_fg"])
        if r.get("suggest_bg"):
            tips.append("bg %s" % r["suggest_bg"])
        if tips:
            res += ", try " + " or ".join(tips)
        print("| %s `%s` | %s `%s` | %s | %.2f | %.1f | %s |" % (
            r["fg"], r["fg_hex"], r["bg"], r["bg_hex"], r["use"], r["ratio"], r["required"], res))
    if mat is not None:
        print("\n| Text color | On background | Ratio | Usable for |")
        print("|---|---|---|---|")
        for m in mat:
            print("| %s | %s | %.2f | %s |" % (m["fg"], m["bg"], m["ratio"], m["ok_for"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="WCAG contrast check for a palette JSON file.")
    ap.add_argument("palette")
    ap.add_argument("--level", choices=["AA", "AAA"], default="AA")
    ap.add_argument("--matrix", action="store_true")
    ap.add_argument("--suggest", action="store_true")
    ap.add_argument("--format", choices=["text", "md", "json"], default="text")
    args = ap.parse_args(argv)
    try:
        data = load(args.palette)
        rows = check(data, args.level, args.suggest)
        mat = matrix(data, args.level) if args.matrix else None
    except InputError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if args.format == "json":
        out = {"level": args.level, "pairs": rows}
        if mat is not None:
            out["matrix"] = mat
        print(json.dumps(out, indent=2))
    elif args.format == "md":
        print_md(rows, mat, args.level)
    else:
        print_text(rows, mat, args.level)
    return 1 if any(not r["pass"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
