#!/usr/bin/env python3
"""
svg_check.py - check abstract brand SVG images against the visual grammar rules.

Usage:
  python3 svg_check.py FILE.svg [FILE.svg ...] --tokens TOKENS.json
          [--max-kb 30] [--max-accent 2] [--allow-text] [--format text|json]

Checks per file:
  palette       every color used is one of the token colors (or none/transparent)
  accent        the accent color fills or strokes at most --max-accent elements
  no-text       no <text> elements (captions belong in the page, not the image)
  no-raster     no <image> elements and no embedded base64 data
  self-contained no external references (http, https, //, @import, <script>, <foreignObject>)
  viewbox       a viewBox is present; fixed width/height are reported as a warning
  accessible    either role="img" with a non-empty <title>, or aria-hidden="true"
  size          file size at most --max-kb kilobytes
  ids           no duplicate id values

With several files, also reports whether they share the same set of stroke
widths, as a hint that a hero, mid and closing set belongs together.

TOKENS.json: any JSON object whose string values are hex colors. A key named
"accent" marks the accent color.

Exit code: 0 no errors, 1 at least one error, 2 bad input.
Standard library only. Reads local files. No network access.
"""
import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![0-9a-fA-F])")
COLOR_ATTRS = ("fill", "stroke", "stop-color", "flood-color", "lighting-color", "color")
NAMED_OK = {"none", "transparent", "currentcolor", "inherit"}
FUNC = re.compile(r"\b(?:rgba?|hsla?|oklch|lab|lch|color)\(", re.IGNORECASE)


def norm(h):
    h = h.lstrip("#").upper()
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h)
    return "#" + h[:6]


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def check_file(path, palette, accent, args):
    errors, warnings = [], []
    try:
        size = os.path.getsize(path)
        with open(path, "r", encoding="utf-8") as fh:
            raw = fh.read()
        root = ET.fromstring(raw)
    except (OSError, UnicodeDecodeError) as exc:
        return {"file": path, "errors": ["cannot read: %s" % exc], "warnings": [], "widths": []}
    except ET.ParseError as exc:
        return {"file": path, "errors": ["not well-formed XML: %s" % exc], "warnings": [], "widths": []}

    if local(root.tag) != "svg":
        errors.append("root element is not <svg>")
    if not root.get("viewBox"):
        errors.append("viewbox: no viewBox attribute")
    if root.get("width") or root.get("height"):
        warnings.append("viewbox: fixed width/height on the root, let the page size the image")

    hidden = root.get("aria-hidden") == "true"
    title = None
    for child in root:
        if local(child.tag) == "title":
            title = (child.text or "").strip()
    if not hidden:
        if root.get("role") != "img" or not title:
            errors.append('accessible: add role="img" and a <title>, or aria-hidden="true" if decorative')
    elif title:
        warnings.append("accessible: aria-hidden image also has a <title>, pick one")

    used, accent_count, widths, ids = {}, 0, set(), {}
    for el in root.iter():
        tag = local(el.tag)
        if tag == "text" and not args.allow_text:
            errors.append("no-text: <text> element found")
        if tag == "image":
            errors.append("no-raster: <image> element found")
        if tag in ("script", "foreignObject"):
            errors.append("self-contained: <%s> element found" % tag)
        if el.get("id"):
            ids[el.get("id")] = ids.get(el.get("id"), 0) + 1
        values = [(a, el.get(a)) for a in COLOR_ATTRS if el.get(a)]
        style = el.get("style") or ""
        for m in re.finditer(r"(fill|stroke|stop-color|color)\s*:\s*([^;]+)", style):
            values.append((m.group(1), m.group(2).strip()))
        m = re.search(r"stroke-width\s*:\s*([^;]+)", style)
        sw = el.get("stroke-width") or (m.group(1).strip() if m else None)
        if sw:
            widths.add(sw)
        el_accent = False
        for attr, val in values:
            v = val.strip()
            if v.lower() in NAMED_OK or v.startswith("url("):
                continue
            hexes = HEX.findall(v)
            if not hexes:
                if FUNC.search(v):
                    errors.append("palette: %s uses a color function (%s), use a token hex value" % (attr, v))
                else:
                    errors.append("palette: %s uses a named color (%s), use a token hex value" % (attr, v))
                continue
            for h in hexes:
                c = norm(h)
                used[c] = used.get(c, 0) + 1
                if accent and c == accent and tag not in ("stop",):
                    el_accent = True
        if el_accent:
            accent_count += 1

    for c in sorted(used):
        if c not in palette:
            errors.append("palette: %s is not a token color (used %d time(s))" % (c, used[c]))
    if accent and accent_count > args.max_accent:
        errors.append("accent: accent color is used on %d elements, limit %d" % (accent_count, args.max_accent))
    if accent and accent_count == 0:
        warnings.append("accent: no accent element, the image has no focal point")
    for k, v in sorted(ids.items()):
        if v > 1:
            errors.append("ids: duplicate id %r" % k)
    if re.search(r"(?:https?:)?//(?!www\.w3\.org/)", re.sub(r'xmlns(:\w+)?="[^"]*"', "", raw)):
        errors.append("self-contained: external reference found")
    if "@import" in raw:
        errors.append("self-contained: @import found")
    if re.search(r"data:[a-z]+/[a-z0-9.+-]+;base64", raw, re.IGNORECASE):
        errors.append("no-raster: embedded base64 data found")
    if size > args.max_kb * 1024:
        errors.append("size: %.1f KB, limit %d KB" % (size / 1024.0, args.max_kb))
    if len(widths) > 3:
        warnings.append("more than three stroke widths (%s)" % ", ".join(sorted(widths)))

    return {"file": path, "size_kb": round(size / 1024.0, 1), "colors": sorted(used),
            "accent_elements": accent_count, "widths": sorted(widths),
            "errors": sorted(set(errors)), "warnings": sorted(set(warnings))}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check brand SVG images against palette and grammar rules.")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--tokens", required=True)
    ap.add_argument("--max-kb", type=int, default=30)
    ap.add_argument("--max-accent", type=int, default=2)
    ap.add_argument("--allow-text", action="store_true")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    args = ap.parse_args(argv)
    try:
        with open(args.tokens, "r", encoding="utf-8") as fh:
            tok = json.load(fh)
        if not isinstance(tok, dict):
            raise ValueError("tokens file must hold a JSON object")
    except (OSError, ValueError) as exc:
        print("error: cannot read tokens: %s" % exc, file=sys.stderr)
        return 2
    palette = set()
    for value in tok.values():
        if isinstance(value, str) and HEX.fullmatch(value.strip()):
            palette.add(norm(value.strip()))
    if not palette:
        print("error: no hex colors found in tokens file", file=sys.stderr)
        return 2
    accent = norm(tok["accent"]) if isinstance(tok.get("accent"), str) and HEX.fullmatch(tok["accent"].strip()) else None

    results = [check_file(p, palette, accent, args) for p in args.files]
    set_notes = []
    if len(results) > 1:
        sets = set(tuple(r["widths"]) for r in results if r["widths"])
        if len(sets) > 1:
            set_notes.append("stroke widths differ between files, check that the set belongs together")
    n_err = sum(len(r["errors"]) for r in results)
    if args.format == "json":
        print(json.dumps({"errors": n_err, "files": results, "set_notes": set_notes}, indent=2))
    else:
        for r in results:
            state = "FAIL" if r["errors"] else "ok"
            print("%-4s %s  (%s KB, accent on %s element(s))" % (
                state, r["file"], r.get("size_kb", "?"), r.get("accent_elements", "?")))
            for e in r["errors"]:
                print("     error:   " + e)
            for w in r["warnings"]:
                print("     warning: " + w)
        for s in set_notes:
            print("note: " + s)
        print("%d file(s), %d error(s)." % (len(results), n_err))
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
