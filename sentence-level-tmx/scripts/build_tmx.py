#!/usr/bin/env python3
"""Build a sentence-level translation memory (TMX 1.4) from pairs of source and translated files.

Usage:
    python3 build_tmx.py --source DIR --target DIR --src-lang en-US --tgt-lang he-IL --out memory.tmx
                         [--format html|json] [--id-attr data-l10n-id]
                         [--src-suffix _en_US] [--tgt-suffix _he_IL]
                         [--abbrev FILE] [--report FILE.tsv] [--no-whole-units]
                         [--on-conflict keep|skip] [--strict]

Files are paired by name: DIR_source/<name><src-suffix>.<ext> with DIR_target/<name><tgt-suffix>.<ext>
(sub-folders are followed). Inside a pair, units are aligned by id, never by position:

    --format html  (default)  every element that carries the id attribute (default data-l10n-id)
                              is one unit; its inner HTML is the text.
    --format json             a JSON object; every string value is one unit and its key path is the
                              id ("hero.title"). Nested objects are followed.

What it does:
    * cuts each unit into sentences, separately in source and target, without cutting inside tags,
      after abbreviations, inside numbers or after single-letter initials
    * pairs sentence 1 with sentence 1 and so on, only when both sides have the same count;
      otherwise the unit is written whole and listed in the report
    * also writes every multi-sentence unit whole (turn off with --no-whole-units)
    * writes inline HTML tags as TMX inline elements (bpt, ept, ph, it)
    * removes exact duplicates and reports conflicts (one source text with two or more targets)
    * parses its own output as XML before finishing

Exit code: 0, or 2 with --strict when there are conflicts or units with unequal sentence counts.
Standard library only. Reads and writes local files only.
"""
import argparse, datetime, html, json, os, re, sys, unicodedata
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

VOID = {'br', 'img', 'hr', 'wbr', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'source', 'track'}
TAG = re.compile(r'<(/?)([a-zA-Z][a-zA-Z0-9]*)([^>]*)>')
DEFAULT_ABBREV = {'e.g', 'i.e', 'vs', 'mr', 'mrs', 'ms', 'dr', 'prof', 'st', 'cf', 'jr', 'sr',
                  'bzw', 'z.b', 'd.h', 'u.a', 'ggf', 'p.ej', 'sra', 'p.ex'}
# these block a cut only when a digit follows: "No. 5", "p. 12", "approx. 30"
NUMERIC_ABBREV = {'no', 'nr', 'p', 'pp', 'fig', 'vol', 'art', 'tel', 'ext', 'ca', 'approx', 'env', 'ch', 'sec'}
# sentence end followed by a space: . ? ! ... and Arabic, Urdu, Devanagari, Armenian, Ethiopic marks
SPACED_END = '.?!\u2026\u061f\u06d4\u0964\u0589\u1362'
# sentence end that needs no space after it (Chinese, Japanese)
TIGHT_END = '\u3002\uff01\uff1f'
CLOSERS = '"\')]\u201d\u2019\u00bb\u300d\u300f'
OPENERS = '"\'([\u201c\u2018\u00ab\u300c\u300e\u00bf\u00a1'


class UnitParser(HTMLParser):
    """Collects the inner HTML of every element that carries the id attribute."""

    def __init__(self, id_attr):
        super().__init__(convert_charrefs=False)
        self.id_attr, self.units, self.cur, self.buf, self.stack, self.dupes = id_attr, [], None, [], [], []

    def handle_starttag(self, tag, attrs):
        if self.cur is not None:
            self.buf.append(self.get_starttag_text())
            if tag not in VOID:
                self.stack.append(tag)
            return
        uid = dict(attrs).get(self.id_attr)
        if uid and tag not in VOID:
            self.cur, self.buf, self.stack = uid, [], [tag]

    def handle_startendtag(self, tag, attrs):
        if self.cur is not None:
            self.buf.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        if self.cur is None:
            return
        if tag in self.stack:
            while self.stack and self.stack[-1] != tag:      # tolerate unclosed inner tags
                self.stack.pop()
            self.stack.pop()
        if not self.stack:
            self.units.append((self.cur, ''.join(self.buf).strip()))
            self.cur = None
        else:
            self.buf.append('</%s>' % tag)

    def handle_data(self, data):
        if self.cur is not None:
            self.buf.append(data)

    def handle_entityref(self, name):
        if self.cur is not None:
            self.buf.append('&%s;' % name)

    def handle_charref(self, name):
        if self.cur is not None:
            self.buf.append('&#%s;' % name)


def html_units(path, id_attr):
    p = UnitParser(id_attr)
    with open(path, encoding='utf-8') as f:
        p.feed(f.read())
    p.close()
    return p.units


def json_units(path):
    out = []

    def walk(node, prefix):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, '%s.%s' % (prefix, k) if prefix else str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, '%s[%d]' % (prefix, i))
        elif isinstance(node, str):
            out.append((prefix, node.strip()))
    with open(path, encoding='utf-8') as f:
        walk(json.load(f), '')
    return out


def is_starter(ch):
    """True when ch can start a sentence: an upper-case or caseless letter, or a digit."""
    if ch.isdigit():
        return True
    if not ch.isalpha():
        return False
    return not ch.islower()        # upper case, title case, or a script without case


def split_sentences(s, abbrev):
    """Cut inner HTML into sentences. Never cuts inside a tag."""
    spans = [(m.start(), m.end()) for m in TAG.finditer(s)]
    in_tag = [False] * (len(s) + 1)
    for a, b in spans:
        for i in range(a, b):
            in_tag[i] = True
    cuts, i, n = [], 0, len(s)
    while i < n:
        ch = s[i]
        if in_tag[i] or (ch not in SPACED_END and ch not in TIGHT_END):
            i += 1
            continue
        j = i + 1
        while j < n and s[j] in SPACED_END + TIGHT_END:       # runs such as ?! or ...
            j += 1
        k = j
        while k < n:                                           # closing quotes and closing tags stay with the sentence
            if s[k] in CLOSERS:
                k += 1
                continue
            m = TAG.match(s, k)
            if m and m.group(1) == '/':
                k = m.end()
                continue
            break
        end_of_sentence = k
        w = k
        while w < n and s[w].isspace():
            w += 1
        had_space = w > k
        nxt = w
        while nxt < n:                                         # skip opening tags and opening quotes
            m = TAG.match(s, nxt)
            if m and m.group(1) != '/':
                nxt = m.end()
                continue
            if s[nxt] in OPENERS:
                nxt += 1
                continue
            break
        if nxt >= n:
            break
        ok = False
        if ch in TIGHT_END:
            ok = True
        elif had_space and is_starter(s[nxt]):
            ok = True
            if ch == '.':
                before = TAG.sub('', s[:i])
                m = re.search(r'([^\s(\[\'"\u201c]+)$', before)
                word = m.group(1) if m else ''
                if word.lower().strip('.') in abbrev or word.lower() in abbrev:
                    ok = False
                elif word.lower() in NUMERIC_ABBREV and s[nxt].isdigit():
                    ok = False
                elif len(word) == 1 and word.isalpha() and word.isupper():     # initial: J. Smith
                    ok = False
                elif word.isdigit() and before.strip() == word:                 # "1. First step" list marker
                    ok = False
        if ok:
            cuts.append((end_of_sentence, w))
            i = w
        else:
            i = j
    out, last = [], 0
    for a, b in cuts:
        out.append(s[last:a])
        last = b
    out.append(s[last:])
    return [x.strip() for x in out if x.strip()]


def seg_xml(s):
    """Inner HTML of one segment as TMX content: text escaped, paired tags as bpt/ept,
    a tag whose partner is in another segment as it, empty tags as ph."""
    toks, pos = [], 0
    for m in TAG.finditer(s):
        toks.append(('t', s[pos:m.start()]))
        toks.append(('g', m))
        pos = m.end()
    toks.append(('t', s[pos:]))
    pair, st = {}, []
    for k, (kind, v) in enumerate(toks):
        if kind != 'g':
            continue
        closing, name = v.group(1) == '/', v.group(2).lower()
        if name in VOID or v.group(3).rstrip().endswith('/'):
            continue
        if not closing:
            st.append((name, k))
        else:
            for j in range(len(st) - 1, -1, -1):
                if st[j][0] == name:
                    pair[st[j][1]] = k
                    pair[k] = st[j][1]
                    del st[j:]
                    break
    parts, ids, n = [], {}, 0
    for k, (kind, v) in enumerate(toks):
        if kind == 't':
            parts.append(html.escape(html.unescape(v), quote=False))
            continue
        raw, closing, name = html.escape(v.group(0), quote=False), v.group(1) == '/', v.group(2).lower()
        if name in VOID or v.group(3).rstrip().endswith('/'):
            n += 1
            parts.append('<ph x="%d" type="%s">%s</ph>' % (n, name, raw))
        elif k in pair and not closing:
            n += 1
            ids[pair[k]] = n
            parts.append('<bpt i="%d" type="%s">%s</bpt>' % (n, name, raw))
        elif k in pair:
            parts.append('<ept i="%d">%s</ept>' % (ids[k], raw))
        else:
            n += 1
            parts.append('<it x="%d" pos="%s" type="%s">%s</it>' % (n, 'end' if closing else 'begin', name, raw))
    return ''.join(parts)


def plain(s):
    return html.unescape(TAG.sub('', s))


def norm(s):
    """Key for duplicate and conflict detection: tags removed, Unicode NFC, spaces collapsed."""
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', plain(s))).strip()


def has_text(s):
    return any(c.isalpha() for c in plain(s))


def find_pairs(src_dir, tgt_dir, src_suffix, tgt_suffix, ext):
    for root, _, files in os.walk(src_dir):
        for f in sorted(files):
            stem, e = os.path.splitext(f)
            if e.lower() not in ext or not stem.endswith(src_suffix):
                continue
            base = stem[:len(stem) - len(src_suffix)] if src_suffix else stem
            rel = os.path.relpath(root, src_dir)
            tp = os.path.normpath(os.path.join(tgt_dir, rel, base + tgt_suffix + e))
            yield os.path.normpath(os.path.join(rel, base + e)), os.path.join(root, f), tp


def main():
    ap = argparse.ArgumentParser(description='Sentence-level TMX from pairs of source and translated files.')
    ap.add_argument('--source', required=True)
    ap.add_argument('--target', required=True)
    ap.add_argument('--src-lang', required=True, help='BCP 47 code, e.g. en-US')
    ap.add_argument('--tgt-lang', required=True, help='BCP 47 code, e.g. he-IL')
    ap.add_argument('--out', required=True)
    ap.add_argument('--format', choices=['html', 'json'], default='html')
    ap.add_argument('--id-attr', default='data-l10n-id')
    ap.add_argument('--src-suffix', default='')
    ap.add_argument('--tgt-suffix', default='')
    ap.add_argument('--abbrev', help='text file, one abbreviation per line, without the final period')
    ap.add_argument('--report', help='write the review report here (TSV)')
    ap.add_argument('--no-whole-units', action='store_true')
    ap.add_argument('--on-conflict', choices=['keep', 'skip'], default='keep')
    ap.add_argument('--strict', action='store_true')
    a = ap.parse_args()

    for code in (a.src_lang, a.tgt_lang):
        if not re.fullmatch(r'[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*', code):
            sys.exit('language code "%s" is not a BCP 47 tag such as en-US or zh-Hant-TW (use a hyphen, not an underscore)' % code)
    abbrev = set(DEFAULT_ABBREV)
    if a.abbrev:
        with open(a.abbrev, encoding='utf-8') as f:
            abbrev |= {ln.strip().lower().rstrip('.') for ln in f if ln.strip() and not ln.startswith('#')}

    ext = {'.json'} if a.format == 'json' else {'.html', '.htm', '.xhtml'}
    read = json_units if a.format == 'json' else (lambda p: html_units(p, a.id_attr))
    report, rows = [], []          # rows: (doc, uid, part, src, tgt)
    n_files = n_units = n_uneven = 0
    for doc, sp, tp in find_pairs(a.source, a.target, a.src_suffix, a.tgt_suffix, ext):
        if not os.path.exists(tp):
            report.append(('no-target-file', doc, '', '', ''))
            continue
        n_files += 1
        s_units, t_list = read(sp), read(tp)
        t_units = dict(t_list)
        seen = set()
        for uid, _ in s_units:
            if uid in seen:
                report.append(('duplicate-id-in-source', doc, uid, '', ''))
            seen.add(uid)
        for uid in t_units:
            if uid not in seen:
                report.append(('id-only-in-target', doc, uid, '', ''))
        done = set()
        for uid, src in s_units:
            if uid in done:
                continue
            done.add(uid)
            tgt = t_units.get(uid, '')
            if not has_text(src):
                continue
            if not tgt.strip():
                report.append(('no-translation', doc, uid, plain(src), ''))
                continue
            n_units += 1
            if norm(src) == norm(tgt):
                report.append(('target-equals-source', doc, uid, plain(src), plain(tgt)))
            ss, tt = split_sentences(src, abbrev), split_sentences(tgt, abbrev)
            if len(ss) == 1 and len(tt) == 1:
                rows.append((doc, uid, '1', src, tgt))
            elif len(ss) == len(tt):
                for k, (x, y) in enumerate(zip(ss, tt)):
                    rows.append((doc, uid, str(k + 1), x, y))
                if not a.no_whole_units:
                    rows.append((doc, uid, 'all', src, tgt))
            else:
                n_uneven += 1
                report.append(('unequal-sentences %d/%d, unit kept whole' % (len(ss), len(tt)), doc, uid, plain(src), plain(tgt)))
                rows.append((doc, uid, 'all', src, tgt))

    # duplicates and conflicts
    by_pair, by_src = {}, {}
    for doc, uid, part, src, tgt in rows:
        key = (norm(src), norm(tgt))
        if key in by_pair:
            by_pair[key]['docs'].add(doc)
            by_pair[key]['count'] += 1
            continue
        by_pair[key] = {'doc': doc, 'uid': uid, 'part': part, 'src': src, 'tgt': tgt, 'docs': {doc}, 'count': 1}
        by_src.setdefault(key[0], []).append(key)
    n_dupes = len(rows) - len(by_pair)
    conflicts = {k: v for k, v in by_src.items() if len(v) > 1}
    for srcn, keys in conflicts.items():
        for key in keys:
            e = by_pair[key]
            report.append(('conflict (%d targets)' % len(keys), e['doc'], '%s#%s' % (e['uid'], e['part']), srcn, key[1]))

    esc = lambda s: html.escape(s, quote=True)
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<tmx version="1.4">',
           '<header creationtool="build_tmx" creationtoolversion="1.0" segtype="sentence" o-tmf="%s" '
           'adminlang="en" srclang="%s" datatype="%s" creationdate="%s"/>' % (a.format, a.src_lang, 'html' if a.format == 'html' else 'plaintext', now),
           '<body>']
    n_tu = 0
    for key, e in by_pair.items():
        is_conflict = key[0] in conflicts
        if is_conflict and a.on_conflict == 'skip':
            continue
        props = '<prop type="x-document">%s</prop>' % esc(e['doc'])
        if e['count'] > 1:
            props += '<prop type="x-occurrences">%d</prop>' % e['count']
        if is_conflict:
            props += '<prop type="x-conflict">yes</prop>'
        out.append('<tu tuid="%s#%s" creationdate="%s">%s<tuv xml:lang="%s"><seg>%s</seg></tuv><tuv xml:lang="%s"><seg>%s</seg></tuv></tu>'
                   % (esc(e['uid']), e['part'], now, props, a.src_lang, seg_xml(e['src']), a.tgt_lang, seg_xml(e['tgt'])))
        n_tu += 1
    out += ['</body>', '</tmx>']
    text = '\n'.join(out) + '\n'
    try:
        ET.fromstring(text.encode('utf-8'))
    except ET.ParseError as err:
        sys.exit('internal error: the TMX is not well-formed XML (%s). Nothing written.' % err)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)

    if a.report:
        with open(a.report, 'w', encoding='utf-8', newline='\n') as f:
            f.write('issue\tdocument\tunit\tsource\ttarget\n')
            for r in report:
                f.write('\t'.join(str(x).replace('\t', ' ').replace('\n', ' ') for x in r) + '\n')
    print('%d file pairs, %d units, %d translation units written (%d duplicates removed) -> %s'
          % (n_files, n_units, n_tu, n_dupes, a.out))
    print('%d units with unequal sentence counts (kept whole), %d source texts with conflicting targets, %d report lines'
          % (n_uneven, len(conflicts), len(report)))
    if not a.report:
        for r in report:
            print('  %s | %s | %s' % (r[0], r[1], r[2]))
    sys.exit(2 if (a.strict and (conflicts or n_uneven)) else 0)


if __name__ == '__main__':
    main()
