#!/usr/bin/env python3
"""Collect the user-facing strings of script files into one flat JSON strings file.

Usage:
  python3 extract_js_strings.py --out STRINGS_JSON [--fn t] [--check] FILE [FILE ...]

Reads JavaScript files, or HTML files with inline scripts, and finds every call of the
translate helper with a fixed id and a fixed source text:

  t('cart.empty', 'Your cart is empty')
  t('cart.total', 'Total: {amount}', {amount: sum})
  tp('cart.items', n, '{n} item', '{n} items')     -> ids cart.items.one and cart.items.other

  --out    the strings file to write: {"id": "source text"}, sorted by id
  --fn     name of the helper, default t. The plural helper is the same name plus "p"
  --check  write nothing, exit 1 when the file on disk differs from what the code holds

A call whose id or text is built at run time cannot be read and is reported as an error:
give every message a fixed id. The same id with two different texts is an error too.
The script also lists quoted sentences that are not inside a helper call, as candidates
for strings that are still hardcoded. That list is a hint, check it by eye.
Standard library only.
"""
import argparse
import json
import os
import re
import sys

JS_STR = re.compile(r"'(?:[^'\\\n]|\\[\s\S])*'|\"(?:[^\"\\\n]|\\[\s\S])*\"|`(?:[^`\\$]|\\[\s\S])*`")


def unescape(lit):
    def rep(m):
        c = m.group(1)
        if c[0] in 'ux':
            return chr(int(c[1:], 16))
        return {'n': '\n', 't': '\t', 'r': '\r', '\n': ''}.get(c, c)
    return re.sub(r'\\(u[0-9a-fA-F]{4}|x[0-9a-fA-F]{2}|[\s\S])', rep, lit[1:-1])


def call_args(js, pos):
    """Top level arguments of a call. pos is just after the opening bracket."""
    args, depth, start, i = [], 0, pos, pos
    while i < len(js):
        c = js[i]
        if c in '\'"`':
            m = JS_STR.match(js, i)
            if not m:
                raise ValueError('string not closed')
            i = m.end()
            continue
        if c in '([{':
            depth += 1
        elif c in ')]}':
            if depth == 0:
                args.append(js[start:i])
                return args
            depth -= 1
        elif c == ',' and depth == 0:
            args.append(js[start:i])
            start = i + 1
        i += 1
    raise ValueError('call not closed')


def fixed(arg):
    """The text of an argument that is one literal or literals joined with +, else None."""
    lits = JS_STR.findall(arg)
    if lits and re.fullmatch(r'[\s+]*', JS_STR.sub('', arg)):
        return ''.join(unescape(x) for x in lits)
    return None


def scripts_of(path):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    if path.lower().endswith(('.html', '.htm')):
        return '\n'.join(re.findall(r'<script\b(?![^>]*\bsrc=)[^>]*>(.*?)</script>', s, re.S | re.I))
    return s


def main():
    ap = argparse.ArgumentParser(description='Collect script strings into a flat JSON file.')
    ap.add_argument('files', nargs='+')
    ap.add_argument('--out', required=True)
    ap.add_argument('--fn', default='t')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    out, errors, loose = {}, [], []

    def put(k, v, where):
        if k in out and out[k] != v:
            errors.append('%s: id %s has two source texts: %r and %r' % (where, k, out[k], v))
        out[k] = v

    call = re.compile(r'(?<![\w.$])(%s|%sp)\(' % (re.escape(a.fn), re.escape(a.fn)))
    for path in a.files:
        js = scripts_of(path)
        spans = []
        for m in call.finditer(js):
            if re.search(r'function\s+$', js[max(0, m.start() - 12):m.start()]):
                continue
            near = js[m.start():m.start() + 70].replace('\n', ' ')
            try:
                args = call_args(js, m.end())
            except ValueError as e:
                errors.append('%s: %s near %r' % (path, e, near))
                continue
            if not args or not args[0].strip():
                continue
            k = fixed(args[0])
            if m.group(1) == a.fn + 'p':
                texts = [fixed(x) for x in args[2:4]]
                if k is None or len(texts) < 2 or None in texts:
                    errors.append('%s: plural call needs a fixed id and two fixed texts near %r' % (path, near))
                    continue
                put(k + '.one', texts[0], path)
                put(k + '.other', texts[1], path)
            else:
                v = fixed(args[1]) if len(args) > 1 else None
                if k is None or v is None:
                    if re.fullmatch(r'\s*[A-Za-z_$][\w$]*\s*', args[0]) and len(args) < 2:
                        continue        # a different function that happens to share the name
                    errors.append('%s: id and source text must be fixed strings near %r' % (path, near))
                    continue
                put(k, v, path)
            spans.append((m.start(), m.end() + sum(len(x) + 1 for x in args)))
        for m in JS_STR.finditer(js):
            if any(s <= m.start() < e for s, e in spans):
                continue
            v = unescape(m.group(0))
            if re.match(r'[A-Z][a-z]', v) and len(v.split()) >= 2 and not re.search(r'[<>{}\\/=]|https?:', v):
                loose.append('%s: %r' % (path, v))

    for e in errors:
        print('ERROR  ' + e)
    for x in loose[:60]:
        print('HARDCODED?  ' + x)
    text = json.dumps(dict(sorted(out.items())), ensure_ascii=False, indent=1) + '\n'
    if a.check:
        same = os.path.exists(a.out) and open(a.out, encoding='utf-8').read() == text
        print('strings check: %d strings, %s' % (len(out), 'up to date' if same else 'OUT OF DATE'))
        return 0 if same and not errors else 1
    if errors:
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('strings: %d written to %s, %d possible hardcoded strings' % (len(out), a.out, len(loose)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
