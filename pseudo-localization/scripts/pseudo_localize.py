#!/usr/bin/env python3
"""Pseudo-translate a translation kit, a JSON strings file or an HTML page.

Usage:
  python3 pseudo_localize.py --in PATH --out PATH --mode accent|rtl|cjk [options]

  --in            a file or a folder. Handles:
                    *.html translation kit files (units are <div class="u" data-l10n-id="...">)
                    *.json strings files, flat or nested (every string value is changed)
                    *.html pages with no kit units (text nodes and text attributes are changed)
  --out           output file or folder (created). Must differ from --in.
  --mode          accent  accented Latin letters, longer text, [brackets] around each string
                  rtl     letters replaced by letters of a right-to-left script, same length
                  cjk     filler in wide characters without spaces, shorter text
  --expand N      how much longer accent text gets, default 0.35 (35 percent)
  --length-aware  expand short strings more (up to double for 10 characters or less)
  --no-brackets   do not add [ ] around each string in accent mode
  --rtl-script    hebrew (default) or arabic
  --lang TAG      value for <html lang> of kit files and pages, default qps (accent), qpr (rtl), qpc (cjk)
  --dir DIR       value for <html dir>, default rtl in rtl mode, else ltr
  --rename A=B    rename files: ".A." in a file name becomes ".B." (home.en.html -> home.qps.html)
  --protect TERM  extra text that must stay as it is (repeatable), for example a product name
  --skip-keys RE  JSON only: leave values whose key matches this regular expression

Always kept as they are: HTML tags and attributes, entities, placeholders such as {name},
{{name}}, ${name}, %s, %(name)s, URLs, email addresses, and the content of protected
elements: translate="no", class "l10n-dnt" or "notranslate", code, kbd, samp, var, script, style.
The same input always gives the same output. Standard library only. Nothing is sent anywhere.
"""
import argparse
import html
import json
import math
import os
import re
import sys

LOWER = 'abcdefghijklmnopqrstuvwxyz'
ACC_LO = '\u00e5\u0180\u00e7\u00f0\u00e9\u0192\u011d\u0125\u00ee\u0135\u0137\u013c\u1e3f\u00f1\u00f6\u00fe\u01eb\u0155\u0161\u0163\u00fb\u1e7d\u0175\u1e8b\u00fd\u017e'
ACC_UP = '\u00c5\u0181\u00c7\u00d0\u00c9\u0191\u011c\u0124\u00ce\u0134\u0136\u013b\u1e3e\u00d1\u00d6\u00de\u01ea\u0154\u0160\u0162\u00db\u1e7c\u0174\u1e8a\u00dd\u017d'
ACCENT = dict(zip(LOWER + LOWER.upper(), ACC_LO + ACC_UP))
HEBREW = '\u05d0\u05d1\u05e7\u05d3\u05e2\u05e4\u05d2\u05d4\u05d9\u05d6\u05db\u05dc\u05de\u05e0\u05d5\u05e4\u05e7\u05e8\u05e1\u05ea\u05d5\u05d5\u05e9\u05d7\u05d9\u05d6'
ARABIC = '\u0627\u0628\u0643\u062f\u0639\u0641\u062c\u0647\u064a\u062c\u0643\u0644\u0645\u0646\u0648\u0628\u0642\u0631\u0633\u062a\u0648\u0641\u0648\u062e\u064a\u0632'
PAD_WORDS = ['lorem', 'ipsum', 'dolor', 'sit', 'amet', 'consectetur', 'adipiscing', 'elit', 'sed', 'eiusmod']
CJK_POOL = ('\u5e02\u5834\u8a08\u753b\u4e16\u754c\u54c1\u8cea\u5bfe\u5fdc\u8a00\u8a9e\u4f01\u696d\u88fd\u63d0\u4f9b\u958b\u767a\u652f\u63f4\u78ba\u8a8d\u9023\u7d61'
            '\u306e\u3092\u306b\u306f\u304c\u3068\u3067\u3059\u308b\u307e\u3053\u308c\u304b\u3089\u30b5\u30fc\u30d3\u30b9\u30d7\u30e9\u30f3')

PLACEHOLDER = (r'\{\{[^{}<>]+\}\}|\$\{[^{}<>]+\}|\{[A-Za-z_][\w.]*\}|%\([A-Za-z_]\w*\)[sdif]|%(?:\d+\$)?[sdif@]'
               r'|https?://[^\s<>"\']*[^\s<>"\'.,;:!?)]|[\w.+-]+@[\w-]+(?:\.[\w-]+)+')
TAG = re.compile(r'<!--.*?-->|<[^>]+>', re.S)
ENTITY = r'&[#\w]+;'
VOID = re.compile(r'<(?:area|base|br|col|embed|hr|img|input|link|meta|source|track|wbr)\b', re.I)
PROTECTED_OPEN = re.compile(
    r'^<(?:code|kbd|samp|var|script|style)\b|\btranslate\s*=\s*["\']?no\b|\bclass\s*=\s*["\'][^"\']*\b(?:l10n-dnt|notranslate)\b', re.I)
LETTER = re.compile(r'[^\W\d_]')
WORD = re.compile(r"[A-Za-z][A-Za-z'\u2019-]*")
TEXT_ATTRS = ('alt', 'title', 'placeholder', 'aria-label', 'aria-description')


class Pseudo:
    def __init__(self, a):
        self.mode, self.expand, self.length_aware = a.mode, a.expand, a.length_aware
        self.brackets = a.mode == 'accent' and not a.no_brackets
        rtl = ARABIC if a.rtl_script == 'arabic' else HEBREW
        self.rtl = dict(zip(LOWER, rtl))
        self.rtl.update({c.upper(): v for c, v in list(self.rtl.items())})
        extra = '|'.join(re.escape(t) for t in sorted(a.protect, key=len, reverse=True) if t)
        self.keep = re.compile('(' + ENTITY + '|' + PLACEHOLDER + (('|' + extra) if extra else '') + ')')
        self.count = 0

    def ratio(self, n):
        if not self.length_aware:
            return self.expand
        for limit, r in ((10, 1.0), (20, 0.8), (30, 0.6), (50, 0.5), (70, 0.4)):
            if n <= limit:
                return max(self.expand, r)
        return self.expand

    def letters(self, text):
        """Change the letters of a text that holds no tags."""
        parts = self.keep.split(text)
        for i in range(0, len(parts), 2):
            p = parts[i]
            if self.mode == 'accent':
                parts[i] = ''.join(ACCENT.get(c, c) for c in p)
            elif self.mode == 'rtl':
                parts[i] = ''.join(self.rtl.get(c, c) for c in p)
            else:
                parts[i] = self.cjk(p)
        return ''.join(parts)

    def cjk(self, text):
        def one(m):
            w = m.group(0).lower()
            h = sum((i + 1) * ord(c) for i, c in enumerate(w))
            return ''.join(CJK_POOL[(h + 7 * i) % len(CJK_POOL)] for i in range(max(1, round(len(w) / 2.4))))
        t = WORD.sub(one, text)
        t = re.sub(r'(?<=[\u3040-\u30ff\u4e00-\u9fff]) (?=[\u3040-\u30ff\u4e00-\u9fff])', '', t)
        return re.sub(r'(?<=[\u3040-\u30ff\u4e00-\u9fff])\. ?', '\u3002', t)

    def fragment(self, frag):
        """Pseudo-translate an HTML fragment or a plain string that may hold inline tags."""
        parts, p = [], 0
        for m in TAG.finditer(frag):
            parts.append(['text', frag[p:m.start()]])
            parts.append(['tag', m.group(0)])
            p = m.end()
        parts.append(['text', frag[p:]])
        off, visible, first, last = 0, 0, None, None
        for i, (kind, s) in enumerate(parts):
            if kind == 'tag':
                if s.startswith('<!--'):
                    continue
                if off:
                    off += -1 if s.startswith('</') else (0 if s.endswith('/>') or VOID.match(s) else 1)
                elif not s.startswith('</') and not VOID.match(s) and PROTECTED_OPEN.search(s):
                    off = 1
                continue
            visible += len(html.unescape(s))
            if off or not LETTER.search(self.keep.sub('', s)):
                continue
            parts[i][1] = self.letters(s)
            first = i if first is None else first
            last = i
        if last is None:
            return frag
        self.count += 1
        if self.mode == 'accent':
            need = math.ceil(visible * self.ratio(visible))
            pad, n = '', 0
            while len(pad) < need:
                pad += ' ' + ''.join(ACCENT.get(c, c) for c in PAD_WORDS[n % len(PAD_WORDS)])
                n += 1
            t = parts[last][1]
            parts[last][1] = t.rstrip() + pad[:max(need, 2)].rstrip() + t[len(t.rstrip()):]
        if self.brackets:
            t = parts[first][1]
            parts[first][1] = t[:len(t) - len(t.lstrip())] + '[' + t.lstrip()
            t = parts[last][1]
            parts[last][1] = t.rstrip() + ']' + t[len(t.rstrip()):]
        return ''.join(s for _k, s in parts)

    def plain(self, text):
        """Pseudo-translate a plain string (JSON value, attribute value). Inline tags in it are kept."""
        return self.fragment(text)


UNIT = re.compile(r'(<div\b(?=[^>]*\bclass="[^"]*\bu\b)(?=[^>]*\bdata-l10n-id=)[^>]*>)(.*?)(</div>\s*?\n)', re.S)


def set_html(s, lang, direction):
    m = re.search(r'<html\b[^>]*>', s, re.I)
    if not m:
        return s
    tag = re.sub(r'\s(?:lang|dir)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', m.group(0), flags=re.I)
    return s[:m.start()] + tag[:-1] + ' lang="%s" dir="%s">' % (lang, direction) + s[m.end():]


def do_kit(s, ps, lang, direction):
    def one(m):
        head = re.sub(r'\sdata-l10n-state="[^"]*"', '', m.group(1))
        return head + ps.fragment(m.group(2)) + m.group(3)
    return set_html(UNIT.sub(one, s), lang, direction)


def do_page(s, ps, lang, direction):
    """A whole HTML page: text nodes and text attributes outside protected elements."""
    out, p, off = [], 0, 0
    for m in TAG.finditer(s):
        chunk, t = s[p:m.start()], m.group(0)
        out.append(chunk if off or not LETTER.search(chunk) else ps.fragment(chunk))
        p = m.end()
        if t.startswith('<!--') or t.startswith('<!'):
            out.append(t)
            continue
        if off:
            off += -1 if t.startswith('</') else (0 if t.endswith('/>') or VOID.match(t) else 1)
        elif not t.startswith('</') and PROTECTED_OPEN.search(t) and not VOID.match(t):
            off = 1
        elif not t.startswith('</'):
            def attr(a):
                return a.group(1) + ps.plain(a.group(2)) + a.group(3) if LETTER.search(a.group(2)) else a.group(0)
            t = re.sub(r'(\s(?:%s)\s*=\s*")([^"]*)(")' % '|'.join(TEXT_ATTRS), attr, t)
            if re.match(r'<input\b', t, re.I) and re.search(r'\stype\s*=\s*"(?:submit|button|reset)"', t, re.I):
                t = re.sub(r'(\svalue\s*=\s*")([^"]*)(")', attr, t)
            if re.match(r'<meta\b', t, re.I) and re.search(r'(?:name|property)\s*=\s*"(?:description|og:title|og:description|twitter:title|twitter:description)"', t, re.I):
                t = re.sub(r'(\scontent\s*=\s*")([^"]*)(")', attr, t)
        out.append(t)
    tail = s[p:]
    out.append(tail if off or not LETTER.search(tail) else ps.fragment(tail))
    return set_html(''.join(out), lang, direction)


def do_json(data, ps, skip, key=''):
    if isinstance(data, dict):
        return {k: do_json(v, ps, skip, k) for k, v in data.items()}
    if isinstance(data, list):
        return [do_json(v, ps, skip, key) for v in data]
    if isinstance(data, str) and not (skip and skip.search(key)):
        return ps.plain(data)
    return data


def main():
    ap = argparse.ArgumentParser(description='Pseudo-translate a kit, a JSON strings file or an HTML page.')
    ap.add_argument('--in', dest='src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--mode', required=True, choices=['accent', 'rtl', 'cjk'])
    ap.add_argument('--expand', type=float, default=0.35)
    ap.add_argument('--length-aware', action='store_true')
    ap.add_argument('--no-brackets', action='store_true')
    ap.add_argument('--rtl-script', choices=['hebrew', 'arabic'], default='hebrew')
    ap.add_argument('--lang')
    ap.add_argument('--dir', choices=['ltr', 'rtl'])
    ap.add_argument('--rename')
    ap.add_argument('--protect', action='append', default=[])
    ap.add_argument('--skip-keys')
    a = ap.parse_args()

    if os.path.abspath(a.src) == os.path.abspath(a.out):
        sys.exit('--out must differ from --in')
    lang = a.lang or {'accent': 'qps', 'rtl': 'qpr', 'cjk': 'qpc'}[a.mode]
    direction = a.dir or ('rtl' if a.mode == 'rtl' else 'ltr')
    skip = re.compile(a.skip_keys) if a.skip_keys else None
    ps = Pseudo(a)

    if os.path.isdir(a.src):
        names = sorted(n for n in os.listdir(a.src) if n.endswith(('.html', '.htm', '.json')) and n != 'units.json')
        jobs = [(os.path.join(a.src, n), n) for n in names]
        out_dir = a.out
    else:
        jobs = [(a.src, None)]
        out_dir = None
    if not jobs:
        sys.exit('No .html or .json files in ' + a.src)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    kinds = {'kit': 0, 'page': 0, 'json': 0}
    for path, name in jobs:
        with open(path, encoding='utf-8') as f:
            s = f.read()
        if path.endswith('.json'):
            text = json.dumps(do_json(json.loads(s), ps, skip), ensure_ascii=False, indent=1) + '\n'
            kinds['json'] += 1
        elif UNIT.search(s):
            text = do_kit(s, ps, lang, direction)
            kinds['kit'] += 1
        else:
            text = do_page(s, ps, lang, direction)
            kinds['page'] += 1
        if name is None:
            dst = a.out
            os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
        else:
            if a.rename and '=' in a.rename:
                old, new = a.rename.split('=', 1)
                name = name.replace('.%s.' % old, '.%s.' % new)
            dst = os.path.join(out_dir, name)
        with open(dst, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    print('pseudo %s (lang %s, dir %s): %d kit files, %d pages, %d json files, %d strings changed -> %s' % (
        a.mode, lang, direction, kinds['kit'], kinds['page'], kinds['json'], ps.count, a.out))
    return 0


if __name__ == '__main__':
    sys.exit(main())
