#!/usr/bin/env python3
"""
scan_direction.py - find direction-bound CSS and HTML and suggest the logical replacement.

Usage:
    python3 scan_direction.py PATH [PATH ...] [options]

    PATH            File or folder. Folders are walked for the extensions in --ext.

Options:
    --ext LIST      Comma list of extensions to scan.
                    Default: css,scss,less,html,htm,vue,svelte,jsx,tsx
    --exclude LIST  Comma list of folder names to skip.
                    Default: node_modules,.git,dist,build,vendor
    --no-classes    Do not check utility class names (Tailwind and Bootstrap style).
    --only LEVEL    Show only "replace" or only "review" findings.
    --json          Print findings as JSON instead of text.
    --fail          Exit with code 1 when at least one finding is reported.

Levels:
    replace   A physical property or value with a direct logical equivalent.
    review    Direction may be baked in. A person must decide (transforms, gradients,
              shadows, asymmetric shorthands, absolute positioning).

Suppress a line by adding a comment that contains "rtl:ignore" on the same line.
Rules inside a selector that already targets a direction ([dir=rtl], :dir(rtl), .rtl)
are reported as "review", because they are usually deliberate overrides.

Standard library only. Reads files, writes nothing, makes no network calls.
"""
import argparse
import json
import os
import re
import sys

DEFAULT_EXT = "css,scss,less,html,htm,vue,svelte,jsx,tsx"
DEFAULT_EXCLUDE = "node_modules,.git,dist,build,vendor"

# property -> logical property
PROP_MAP = {
    "margin-left": "margin-inline-start",
    "margin-right": "margin-inline-end",
    "padding-left": "padding-inline-start",
    "padding-right": "padding-inline-end",
    "border-left": "border-inline-start",
    "border-right": "border-inline-end",
    "border-left-width": "border-inline-start-width",
    "border-right-width": "border-inline-end-width",
    "border-left-color": "border-inline-start-color",
    "border-right-color": "border-inline-end-color",
    "border-left-style": "border-inline-start-style",
    "border-right-style": "border-inline-end-style",
    "border-top-left-radius": "border-start-start-radius",
    "border-top-right-radius": "border-start-end-radius",
    "border-bottom-left-radius": "border-end-start-radius",
    "border-bottom-right-radius": "border-end-end-radius",
    "left": "inset-inline-start",
    "right": "inset-inline-end",
    "scroll-margin-left": "scroll-margin-inline-start",
    "scroll-margin-right": "scroll-margin-inline-end",
    "scroll-padding-left": "scroll-padding-inline-start",
    "scroll-padding-right": "scroll-padding-inline-end",
    "overflow-x": "overflow-inline (or keep overflow-x: it is not mirrored, usually fine)",
}
# properties whose left/right keyword values have logical equivalents
VALUE_MAP = {
    "text-align": {"left": "start", "right": "end"},
    "float": {"left": "inline-start", "right": "inline-end"},
    "clear": {"left": "inline-start", "right": "inline-end"},
    "caption-side": {"left": "inline-start", "right": "inline-end"},
    "resize": {"horizontal": "inline"},
}
FOUR_SIDED = {
    "margin": "margin-block / margin-inline",
    "padding": "padding-block / padding-inline",
    "inset": "inset-block / inset-inline",
    "border-width": "border-block-width / border-inline-width",
    "border-color": "border-block-color / border-inline-color",
    "border-style": "border-block-style / border-inline-style",
    "scroll-margin": "scroll-margin-block / scroll-margin-inline",
    "scroll-padding": "scroll-padding-block / scroll-padding-inline",
}
JS_STYLE_MAP = {
    "marginLeft": "marginInlineStart", "marginRight": "marginInlineEnd",
    "paddingLeft": "paddingInlineStart", "paddingRight": "paddingInlineEnd",
    "borderLeft": "borderInlineStart", "borderRight": "borderInlineEnd",
    "borderLeftWidth": "borderInlineStartWidth", "borderRightWidth": "borderInlineEndWidth",
    "borderLeftColor": "borderInlineStartColor", "borderRightColor": "borderInlineEndColor",
    "borderTopLeftRadius": "borderStartStartRadius", "borderTopRightRadius": "borderStartEndRadius",
    "borderBottomLeftRadius": "borderEndStartRadius", "borderBottomRightRadius": "borderEndEndRadius",
}
# utility classes: regex on the class token (after variants such as md: or hover:) -> suggestion
CLASS_RULES = [
    (r"^-?ml-(.+)$", r"ms-\1"), (r"^-?mr-(.+)$", r"me-\1"),
    (r"^pl-(.+)$", r"ps-\1"), (r"^pr-(.+)$", r"pe-\1"),
    (r"^-?left-(.+)$", r"start-\1"), (r"^-?right-(.+)$", r"end-\1"),
    (r"^text-left$", "text-start"), (r"^text-right$", "text-end"),
    (r"^float-left$", "float-start"), (r"^float-right$", "float-end"),
    (r"^clear-left$", "clear-start"), (r"^clear-right$", "clear-end"),
    (r"^rounded-l(-.+)?$", r"rounded-s\1"), (r"^rounded-r(-.+)?$", r"rounded-e\1"),
    (r"^rounded-tl(-.+)?$", r"rounded-ss\1"), (r"^rounded-tr(-.+)?$", r"rounded-se\1"),
    (r"^rounded-bl(-.+)?$", r"rounded-es\1"), (r"^rounded-br(-.+)?$", r"rounded-ee\1"),
    (r"^border-l(-.+)?$", r"border-s\1"), (r"^border-r(-.+)?$", r"border-e\1"),
    (r"^scroll-ml-(.+)$", r"scroll-ms-\1"), (r"^scroll-mr-(.+)$", r"scroll-me-\1"),
    (r"^scroll-pl-(.+)$", r"scroll-ps-\1"), (r"^scroll-pr-(.+)$", r"scroll-pe-\1"),
    (r"^(pull|float)-(left|right)$", "float-start / float-end"),
]
CLASS_REVIEW = [
    (r"^-?translate-x-", "horizontal translate keeps its sign in RTL; add an rtl: variant or use a logical offset"),
    (r"^(origin)-(left|right|top-left|top-right|bottom-left|bottom-right)$", "transform origin is physical; add an rtl: variant"),
    (r"^bg-gradient-to-(r|l|tr|tl|br|bl)$", "gradient direction is physical; decide whether it should flip"),
    (r"^bg-(left|right)(-.+)?$", "background position is physical; add an rtl: variant if it carries direction"),
    (r"^-?skew-x-|^-?rotate-", "rotation and skew are not mirrored; check icons and decorations"),
]
DIR_SELECTOR = re.compile(r"\[dir\s*[=~|^$*]?=?|:dir\(|\.rtl\b|\.ltr\b|:lang\(", re.I)
LR_WORD = re.compile(r"(?<![\w-])(left|right)(?![\w-])", re.I)


class Finding(dict):
    pass


def add(findings, path, line, level, found, suggestion, context=""):
    findings.append(Finding(file=path, line=line, level=level, found=found.strip(),
                            suggestion=suggestion, context=context.strip()[:120]))


def split_values(value):
    """Split a CSS value on top-level spaces (not inside parentheses)."""
    parts, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch.isspace() and depth == 0:
            if cur:
                parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        parts.append(cur)
    return parts


def check_declaration(findings, path, line, prop, value, selector=""):
    prop_l = prop.strip().lower()
    value_c = re.sub(r"!important", "", value, flags=re.I).strip()
    value_l = value_c.lower()
    if not prop_l or prop_l.startswith("--") or prop_l.startswith("$") or prop_l.startswith("@"):
        return
    scoped = bool(DIR_SELECTOR.search(selector or ""))
    text = "%s: %s" % (prop.strip(), value.strip())

    def level(default):
        return "review" if scoped else default

    note = " (inside a direction selector; likely a deliberate override)" if scoped else ""

    if prop_l in PROP_MAP:
        add(findings, path, line, level("replace"), text,
            "%s: %s%s" % (PROP_MAP[prop_l], value_c, note), selector)
        return
    if prop_l in VALUE_MAP:
        first = value_l.split()[0] if value_l.split() else ""
        if first in VALUE_MAP[prop_l]:
            add(findings, path, line, level("replace"), text,
                "%s: %s%s" % (prop_l, VALUE_MAP[prop_l][first], note), selector)
        return
    if prop_l in FOUR_SIDED:
        parts = split_values(value_c)
        if len(parts) == 4 and parts[1] != parts[3]:
            add(findings, path, line, "review", text,
                "4-value shorthand is top right bottom left and does not flip. Use %s "
                "(block: %s %s; inline: %s %s)" % (FOUR_SIDED[prop_l], parts[0], parts[2], parts[3], parts[1]),
                selector)
        return
    if prop_l == "border-radius":
        main = value_c.split("/")[0]
        parts = split_values(main)
        asym = (len(parts) == 4 and (parts[0] != parts[1] or parts[2] != parts[3])) or \
               (len(parts) in (2, 3) and parts[0] != parts[1])
        if asym:
            add(findings, path, line, "review", text,
                "asymmetric radius does not flip. Use border-start-start-radius, border-start-end-radius, "
                "border-end-end-radius, border-end-start-radius", selector)
        return
    if prop_l == "direction":
        add(findings, path, line, "review", text,
            "set direction with the HTML dir attribute, not CSS. Keep CSS direction only for a "
            "deliberate technical island", selector)
        return
    if prop_l == "unicode-bidi" and "override" in value_l:
        add(findings, path, line, "review", text,
            "bidi-override forces character order and breaks RTL words. Use isolate or plaintext "
            "unless you truly need an override", selector)
        return
    if prop_l in ("background-position", "background", "background-position-x", "object-position",
                  "transform-origin", "perspective-origin", "mask-position", "-webkit-mask-position"):
        if LR_WORD.search(value_l) and "to left" not in value_l and "to right" not in value_l:
            add(findings, path, line, "review", text,
                "left/right position is physical and does not flip. Add an RTL override, or for "
                "background-position use an offset from the start edge set per direction", selector)
    if prop_l in ("transform", "translate", "-webkit-transform"):
        m = re.search(r"translate(x|3d)?\(\s*(-?[\d.]+[a-z%]*)", value_l)
        if prop_l == "translate":
            first = split_values(value_l)[:1]
            if first and re.match(r"^-?[\d.]+[a-z%]+$", first[0]) and not re.match(r"^-?0[a-z%]*$", first[0]):
                add(findings, path, line, "review", text,
                    "horizontal translate keeps its sign in RTL. Multiply by a --dir variable "
                    "(1 in LTR, -1 in RTL) if the motion carries direction", selector)
        elif m and not re.match(r"^-?0[a-z%]*$", m.group(2)) and not re.search(r"translate\(\s*-50%\s*,", value_l):
            add(findings, path, line, "review", text,
                "horizontal translate keeps its sign in RTL. Multiply by a --dir variable "
                "(1 in LTR, -1 in RTL) if the motion carries direction", selector)
        if re.search(r"scalex\(\s*-1\s*\)|scale\(\s*-1\s*,\s*1\s*\)", value_l) and not scoped:
            add(findings, path, line, "review", text,
                "a horizontal flip outside a direction selector applies in both directions. "
                "Scope it to [dir=rtl] if it is meant to mirror an icon", selector)
    if "gradient(" in value_l:
        if re.search(r"to\s+(left|right)|to\s+(top|bottom)\s+(left|right)", value_l) or \
           re.search(r"linear-gradient\(\s*-?(?!0deg|180deg)\d+(\.\d+)?(deg|turn|rad|grad)", value_l):
            add(findings, path, line, "review", text,
                "gradient direction is physical. If it fades toward the reading end, add an RTL "
                "override with the opposite direction", selector)
    if prop_l in ("box-shadow", "text-shadow", "filter", "drop-shadow"):
        for shadow in re.split(r",(?![^(]*\))", value_l):
            nums = re.findall(r"(?<![\w#.-])(-?[\d.]+)(px|rem|em)?(?![\w%])", re.sub(r"(rgba?|hsla?|color|oklch)\([^)]*\)", "", shadow))
            if nums and float(nums[0][0] or 0) != 0:
                add(findings, path, line, "review", text,
                    "shadow has a horizontal offset. Keep it if it models a fixed light source, "
                    "flip it if it follows layout direction", selector)
                break
    if prop_l in ("animation", "animation-name", "transition", "transition-property"):
        if re.search(r"(?<![a-z])(left|right)(?![a-z])", value_l):
            add(findings, path, line, "review", text,
                "name or property mentions left/right. Check the animation in RTL", selector)
    if prop_l == "letter-spacing" and value_l not in ("0", "normal", "0px", "0em", "inherit", "initial", "unset"):
        add(findings, path, line, "review", text,
            "letter-spacing breaks joined scripts such as Arabic. Reset it to normal for those languages",
            selector)


def blank_comments(text):
    """Replace CSS comments with spaces, keep newlines, remember rtl:ignore lines."""
    ignored = set()

    def repl(m):
        if "rtl:ignore" in m.group(0):
            start = text.count("\n", 0, m.start()) + 1
            for i in range(m.group(0).count("\n") + 1):
                ignored.add(start + i)
        return re.sub(r"[^\n]", " ", m.group(0))

    out = re.sub(r"/\*.*?\*/", repl, text, flags=re.S)
    for i, ln in enumerate(text.split("\n"), 1):
        if "rtl:ignore" in ln:
            ignored.add(i)
    return out, ignored


def scan_css(findings, path, text, line_offset=0, base_selector=""):
    text, ignored = blank_comments(text)
    stack = [base_selector] if base_selector else []
    buf, buf_line, line = "", None, 1 + line_offset
    depth_paren, quote = 0, None
    i, n = 0, len(text)

    def flush_decl(s, at):
        s = s.strip()
        if not s or ":" not in s or not stack:
            return
        if (at - line_offset) in ignored:
            return
        prop, _, value = s.partition(":")
        if re.match(r"^[\w-]+$", prop.strip()):
            check_declaration(findings, path, at, prop, value, stack[-1] if stack else "")

    while i < n:
        ch = text[i]
        if ch == "\n":
            line += 1
        if quote:
            buf += ch
            if ch == "\\" and i + 1 < n:
                buf += text[i + 1]
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            buf += ch
        elif ch == "/" and text[i:i + 2] == "//" and (not buf.strip() or buf.rstrip()[-1:] in ";{}") and depth_paren == 0:
            j = text.find("\n", i)
            i = (n if j == -1 else j) - 1
        elif ch == "(":
            depth_paren += 1
            buf += ch
        elif ch == ")":
            depth_paren = max(0, depth_paren - 1)
            buf += ch
        elif depth_paren:
            buf += ch
        elif ch == "{":
            if text[i - 1:i] == "#" or text[i - 1:i] == "$":  # SCSS or template interpolation
                buf += ch
            else:
                parent = stack[-1] if stack else ""
                stack.append((parent + " " + buf.strip()).strip())
                buf, buf_line = "", None
        elif ch == "}":
            if buf.count("{") > buf.count("}"):
                buf += ch
            else:
                flush_decl(buf, buf_line or line)
                buf, buf_line = "", None
                if stack:
                    stack.pop()
        elif ch == ";":
            flush_decl(buf, buf_line or line)
            buf, buf_line = "", None
        else:
            if buf_line is None and not ch.isspace():
                buf_line = line
            buf += ch
        i += 1


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def check_classes(findings, path, line, class_value):
    for token in re.split(r"\s+", class_value.strip()):
        if not token or "{" in token or "$" in token:
            continue
        core = token.split(":")[-1].lstrip("!")
        if re.match(r"^(rtl|ltr)$", token.split(":")[0]) and ":" in token:
            continue  # already direction scoped
        done = False
        for pattern, repl in CLASS_RULES:
            if re.match(pattern, core):
                suggestion = re.sub(pattern, repl, core)
                prefix = token[:len(token) - len(core)]
                add(findings, path, line, "replace", "class " + token,
                    "class %s%s (logical utility, if your framework version has it)" % (prefix, suggestion))
                done = True
                break
        if done:
            continue
        for pattern, why in CLASS_REVIEW:
            if re.match(pattern, core):
                add(findings, path, line, "review", "class " + token, why)
                break
        if re.match(r"^-?space-x-(?!reverse)", core) or re.match(r"^divide-x(-|$)(?!reverse)", core):
            add(findings, path, line, "review", "class " + token,
                "older framework versions apply this on the left side only. Check in RTL, or use gap")


def scan_markup(findings, path, text, classes=True, check_root=True):
    ignored = {i for i, ln in enumerate(text.split("\n"), 1) if "rtl:ignore" in ln}
    # style blocks
    for m in re.finditer(r"<style\b[^>]*>(.*?)</style>", text, flags=re.S | re.I):
        scan_css(findings, path, m.group(1), line_offset=line_of(text, m.start(1)) - 1)
    body = re.sub(r"<(style|script)\b[^>]*>.*?</\1>", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S | re.I)
    # root element
    if check_root:
        root = re.search(r"<html\b[^>]*>", body, flags=re.I)
        if root:
            ln = line_of(body, root.start())
            if not re.search(r"\bdir\s*=", root.group(0), re.I):
                add(findings, path, ln, "review", root.group(0)[:80],
                    "add dir=\"ltr\" or dir=\"rtl\" on <html> so direction is explicit per language")
            if not re.search(r"\blang\s*=", root.group(0), re.I):
                add(findings, path, ln, "review", root.group(0)[:80],
                    "add lang on <html>; fonts, hyphenation and screen readers depend on it")
    # tags
    for m in re.finditer(r"<([a-zA-Z][\w:-]*)\b([^<>]*)>", body, flags=re.S):
        tag, attrs = m.group(1), m.group(2)
        ln = line_of(body, m.start())
        if ln in ignored:
            continue
        sm = re.search(r"""\bstyle\s*=\s*(?:"([^"]*)"|'([^']*)')""", attrs, flags=re.S)
        if sm:
            style = sm.group(1) if sm.group(1) is not None else sm.group(2)
            sel = "<%s style>" % tag
            for decl in re.split(r";(?![^(]*\))", style):
                if ":" in decl:
                    prop, _, value = decl.partition(":")
                    if re.match(r"^[\w-]+$", prop.strip()):
                        check_declaration(findings, path, ln, prop, value, sel)
        am = re.search(r"""\balign\s*=\s*["']?(left|right)\b""", attrs, flags=re.I)
        if am:
            flip = "right" if am.group(1).lower() == "left" else "left"
            add(findings, path, ln, "replace", "<%s align=%s>" % (tag, am.group(1)),
                "on the web use CSS text-align: start/end. In HTML email, where align is needed, "
                "write the RTL template with align=%s" % flip)
        if tag.lower() == "marquee":
            add(findings, path, ln, "review", "<marquee>", "scroll direction is physical; replace with CSS and set it per direction")
        dm = re.search(r"""\bdir\s*=\s*["']?(\w+)""", attrs, flags=re.I)
        if dm and dm.group(1).lower() not in ("ltr", "rtl", "auto"):
            add(findings, path, ln, "review", "dir=%s" % dm.group(1), "dir must be ltr, rtl or auto")
        if classes:
            for cm in re.finditer(r"""\b(?:class|className)\s*=\s*(?:"([^"]*)"|'([^']*)'|\{\s*[`"']([^`"']*)[`"']\s*\})""", attrs, flags=re.S):
                check_classes(findings, path, ln, next(g for g in cm.groups() if g is not None))
    # JS style objects in component files
    if path.lower().endswith((".jsx", ".tsx", ".vue", ".svelte")):
        for m in re.finditer(r"\b(" + "|".join(JS_STYLE_MAP) + r")\s*:", text):
            ln = line_of(text, m.start())
            if ln not in ignored:
                add(findings, path, ln, "replace", m.group(1) + ":", JS_STYLE_MAP[m.group(1)] + ":")
        for m in re.finditer(r"\btextAlign\s*:\s*[\"'](left|right)[\"']", text):
            ln = line_of(text, m.start())
            if ln not in ignored:
                add(findings, path, ln, "replace", m.group(0),
                    "textAlign: '%s'" % ("start" if m.group(1) == "left" else "end"))


def iter_files(paths, exts, exclude):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d not in exclude)
                for f in sorted(files):
                    if f.rsplit(".", 1)[-1].lower() in exts and not f.endswith(".min.css"):
                        yield os.path.join(root, f)
        else:
            print("warning: not found: %s" % p, file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description="Find direction-bound CSS and HTML and suggest logical replacements.")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--ext", default=DEFAULT_EXT)
    ap.add_argument("--exclude", default=DEFAULT_EXCLUDE)
    ap.add_argument("--no-classes", action="store_true")
    ap.add_argument("--only", choices=["replace", "review"])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fail", action="store_true")
    a = ap.parse_args()

    exts = {e.strip().lower().lstrip(".") for e in a.ext.split(",") if e.strip()}
    exclude = {e.strip() for e in a.exclude.split(",") if e.strip()}
    findings, scanned = [], 0
    for path in iter_files(a.paths, exts, exclude):
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as e:
            print("warning: cannot read %s: %s" % (path, e), file=sys.stderr)
            continue
        scanned += 1
        ext = path.rsplit(".", 1)[-1].lower()
        if ext in ("css", "scss", "less"):
            scan_css(findings, path, text)
        else:
            scan_markup(findings, path, text, classes=not a.no_classes, check_root=ext in ("html", "htm"))

    if a.only:
        findings = [f for f in findings if f["level"] == a.only]
    findings.sort(key=lambda f: (f["file"], f["line"]))

    if a.json:
        json.dump({"files_scanned": scanned, "findings": findings}, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        last = None
        for f in findings:
            if f["file"] != last:
                print("\n%s" % f["file"])
                last = f["file"]
            print("  %5d  %-7s %s" % (f["line"], f["level"], f["found"]))
            print("                 -> %s" % f["suggestion"])
        rep = sum(1 for f in findings if f["level"] == "replace")
        print("\n%d files scanned, %d findings (%d replace, %d review)" % (scanned, len(findings), rep, len(findings) - rep))
    return 1 if (a.fail and findings) else 0


if __name__ == "__main__":
    sys.exit(main())
