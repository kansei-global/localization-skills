#!/usr/bin/env python3
"""Scan files for forbidden or non-preferred terms, review every hit, then apply approved replacements.

Usage:
    python3 term_scan.py scan  --rules RULES.json --out HITS.tsv PATH [PATH ...]
                               [--ext .html,.json,.md,.txt,.tmx,.xml,.csv] [--context 40] [--fail-on-hits]
    python3 term_scan.py apply --hits HITS.tsv [--write] [--backup]

Two steps, always:
    1. "scan" finds every hit and writes a TSV with one row per hit: where it is, the text around it,
       and a suggested replacement where the rules give one. Nothing is changed.
    2. A person who reads the language opens the TSV and fills the "decision" column:
           y   apply the text in the "replacement" column (edit that column to change it)
           n   leave this hit alone
           (empty)  not decided yet, left alone
       "apply" then shows what it would change (dry run). With --write it changes the files.
       It refuses a file that changed since the scan. Scan again in that case.

Rules file (JSON):
    {
      "language": "he",
      "word_boundaries": true,        false for scripts written without spaces (zh, ja, th)
      "ignore_marks": true,           allow optional vowel points or diacritics inside words (he, ar)
      "prefixes": ["ו","ה","ב","ל","מ","ש","כ"],   one-letter particles written attached to the word
      "max_prefixes": 3,
      "rules": [
        {
          "id": "no-aggressive",
          "type": "forbidden",        forbidden | preferred  (label only, same mechanics)
          "reason": "why, in one sentence",
          "decided_by": "who decided, and when",
          "case_sensitive": false,
          "forms": {"bad form": "replacement form", "...": "..."},
          "stem": "optional string: any other word that contains it is reported with no suggestion",
          "exceptions": ["words or phrases in which a hit is fine"]
        }
      ]
    }

Exit codes: scan returns 1 with --fail-on-hits when there is any hit; apply returns 1 when a file
was refused. Otherwise 0.
Standard library only. Reads and writes local files only.
"""
import argparse, csv, hashlib, json, os, re, shutil, sys

MARKS = '\u0591-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u0610-\u061a\u064b-\u065f\u0670\u0640\u0300-\u036f'
DEFAULT_EXT = '.html,.htm,.json,.md,.txt,.tmx,.xml,.csv,.yml,.yaml,.js,.xliff,.xlf,.po'
COLS = ['decision', 'replacement', 'matched', 'context', 'rule', 'type', 'reason', 'file', 'line', 'col', 'where',
        'offset', 'length', 'file_sha', 'hit_id']


def sha(data):
    return hashlib.sha256(data).hexdigest()[:16]


def flex(term, ignore_marks):
    """Regex for a literal term; with ignore_marks, optional marks may sit between its letters."""
    if not ignore_marks:
        return re.escape(term)
    return ('[%s]*' % MARKS).join(re.escape(c) for c in term if not re.match('[%s]' % MARKS, c)) + '[%s]*' % MARKS


def compile_rules(cfg):
    wb = cfg.get('word_boundaries', True)
    im = cfg.get('ignore_marks', False)
    letters = r'\w' + (MARKS if im else '')
    before, after = (r'(?<![%s])' % letters, r'(?![%s])' % letters) if wb else ('', '')
    prefixes = cfg.get('prefixes') or []
    maxp = int(cfg.get('max_prefixes', 3))
    pre = ''
    if prefixes and wb:
        pre = '(?:(?:%s)(?:[%s]*)-?){0,%d}' % ('|'.join(re.escape(p) for p in sorted(prefixes, key=len, reverse=True)), MARKS, maxp)
    out, seen = [], set()
    for r in cfg.get('rules', []):
        rid = r.get('id')
        if not rid or rid in seen:
            sys.exit('rules file: every rule needs a unique "id" (problem near %r)' % rid)
        seen.add(rid)
        if not r.get('forms') and not r.get('stem'):
            sys.exit('rules file: rule "%s" needs "forms" or "stem"' % rid)
        flags = 0 if r.get('case_sensitive') else re.IGNORECASE
        forms = []
        for bad, good in sorted((r.get('forms') or {}).items(), key=lambda kv: len(kv[0]), reverse=True):
            if not bad.strip():
                sys.exit('rules file: rule "%s" has an empty form' % rid)
            forms.append((re.compile('%s(?P<pre>%s)(?P<term>%s)%s' % (before, pre, flex(bad, im), after), flags), good))
        stem = None
        if r.get('stem'):
            body = flex(r['stem'], im)
            stem = re.compile(('%s[%s]*%s[%s]*%s' % (before, letters, body, letters, after)) if wb else body, flags)
        out.append({'id': rid, 'type': r.get('type', 'forbidden'), 'reason': r.get('reason', ''),
                    'forms': forms, 'stem': stem, 'exceptions': r.get('exceptions') or [], 'flags': flags})
    return out


def keep_case(matched, replacement):
    if matched.isupper() and len(matched) > 1 and matched.lower() != matched:
        return replacement.upper()
    if matched[:1].isupper() and matched[:1].lower() != matched[:1]:
        return replacement[:1].upper() + replacement[1:]
    return replacement


def where_of(text, pos):
    lt, gt = text.rfind('<', 0, pos), text.rfind('>', 0, pos)
    return 'inside-tag' if lt > gt and text.find('>', pos) != -1 and '\n\n' not in text[lt:pos] else 'text'


def excepted(text, start, end, rule):
    for ex in rule['exceptions']:
        for m in re.finditer(re.escape(ex), text[max(0, start - len(ex)):end + len(ex)], rule['flags']):
            a = max(0, start - len(ex)) + m.start()
            if a <= start and a + len(ex) >= end:
                return True
    return False


def scan_text(text, rules, ctx):
    hits, n_exc = [], 0
    for rule in rules:
        taken = []
        for rx, good in rule['forms']:
            for m in rx.finditer(text):
                s, e = m.start(), m.end()
                if any(s < b and a < e for a, b in taken):
                    continue
                if excepted(text, s, e, rule):
                    n_exc += 1
                    taken.append((s, e))
                    continue
                taken.append((s, e))
                hits.append((s, e, rule, m.group('pre') + keep_case(m.group('term'), good)))
        if rule['stem']:
            for m in rule['stem'].finditer(text):
                s, e = m.start(), m.end()
                if any(s < b and a < e for a, b in taken):
                    continue
                if excepted(text, s, e, rule):
                    n_exc += 1
                    continue
                taken.append((s, e))
                hits.append((s, e, rule, ''))
    hits.sort(key=lambda h: h[0])
    rows = []
    for s, e, rule, repl in hits:
        line = text.count('\n', 0, s) + 1
        col = s - (text.rfind('\n', 0, s) + 1) + 1
        c = text[max(0, s - ctx):s] + '[[' + text[s:e] + ']]' + text[e:e + ctx]
        rows.append({'decision': '', 'replacement': repl, 'matched': text[s:e],
                     'context': re.sub(r'\s+', ' ', c), 'rule': rule['id'], 'type': rule['type'],
                     'reason': rule['reason'], 'line': line, 'col': col, 'where': where_of(text, s),
                     'offset': s, 'length': e - s})
    return rows, n_exc


def iter_files(paths, exts):
    for p in paths:
        if os.path.isfile(p):
            yield p
        else:
            for root, dirs, files in os.walk(p):
                dirs[:] = sorted(d for d in dirs if not d.startswith('.') and d != 'node_modules')
                for f in sorted(files):
                    if os.path.splitext(f)[1].lower() in exts:
                        yield os.path.join(root, f)


def cmd_scan(a):
    with open(a.rules, encoding='utf-8') as f:
        cfg = json.load(f)
    rules = compile_rules(cfg)
    exts = {e.strip().lower() for e in a.ext.split(',') if e.strip()}
    all_rows, n_files, n_exc, skipped = [], 0, 0, []
    for path in iter_files(a.paths, exts):
        if os.path.abspath(path) in (os.path.abspath(a.out), os.path.abspath(a.rules)):
            continue
        with open(path, 'rb') as f:
            data = f.read()
        try:
            text = data.decode('utf-8')
        except UnicodeDecodeError:
            skipped.append(path)
            continue
        n_files += 1
        rows, exc = scan_text(text, rules, a.context)
        n_exc += exc
        fsha = sha(data)
        for r in rows:
            r['file'], r['file_sha'] = path, fsha
            r['hit_id'] = hashlib.sha1(('%s|%s|%s|%s' % (path, r['offset'], r['matched'], r['rule'])).encode('utf-8')).hexdigest()[:10]
        all_rows += rows
    with open(a.out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, delimiter='\t')
        w.writeheader()
        w.writerows(all_rows)
    by_rule, no_sugg = {}, 0
    for r in all_rows:
        by_rule[r['rule']] = by_rule.get(r['rule'], 0) + 1
        no_sugg += 0 if r['replacement'] else 1
    print('%d files scanned, %d hits in %d files, %d without a suggested replacement, %d skipped as listed exceptions'
          % (n_files, len(all_rows), len({r['file'] for r in all_rows}), no_sugg, n_exc))
    for k in sorted(by_rule):
        print('  %-30s %d' % (k, by_rule[k]))
    for p in skipped:
        print('  not UTF-8, skipped: %s' % p)
    print('hits written to %s. Fill the "decision" column (y or n), then run: apply --hits %s' % (a.out, a.out))
    return 1 if (a.fail_on_hits and all_rows) else 0


def cmd_apply(a):
    with open(a.hits, encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    miss = [c for c in ('decision', 'replacement', 'matched', 'file', 'offset', 'length', 'file_sha') if rows and c not in rows[0]]
    if miss:
        sys.exit('the hits file lost columns: %s. Keep all columns when editing it.' % ', '.join(miss))
    yes = [r for r in rows if (r['decision'] or '').strip().lower() in ('y', 'yes')]
    no = sum(1 for r in rows if (r['decision'] or '').strip().lower() in ('n', 'no'))
    open_ = len(rows) - len(yes) - no
    by_file, refused, changed, empty = {}, [], 0, 0
    for r in yes:
        if not r['replacement']:
            empty += 1
            continue
        by_file.setdefault(r['file'], []).append(r)
    for path, items in sorted(by_file.items()):
        if not os.path.exists(path):
            refused.append((path, 'file not found'))
            continue
        with open(path, 'rb') as f:
            data = f.read()
        if sha(data) != items[0]['file_sha']:
            refused.append((path, 'file changed since the scan'))
            continue
        text = data.decode('utf-8')
        items.sort(key=lambda r: int(r['offset']), reverse=True)
        ok, last = True, len(text) + 1
        for r in items:
            s, n = int(r['offset']), int(r['length'])
            if text[s:s + n] != r['matched'] or s + n > last:
                ok = False
                break
            last = s
        if not ok:
            refused.append((path, 'a hit does not match the file text, or two hits overlap'))
            continue
        for r in items:
            s, n = int(r['offset']), int(r['length'])
            print('%s:%s  %s -> %s' % (path, r['line'], r['matched'], r['replacement']))
            text = text[:s] + r['replacement'] + text[s + n:]
            changed += 1
        if a.write:
            if a.backup:
                shutil.copy2(path, path + '.bak')
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(text)
    print()
    print('%s: %d replacements in %d files. Decided no: %d. Not decided: %d. Approved but with an empty replacement (skipped): %d.'
          % ('written' if a.write else 'dry run, nothing written', changed, len(by_file) - len(refused), no, open_, empty))
    for path, why in refused:
        print('  refused: %s (%s). Scan again.' % (path, why))
    if not a.write and changed:
        print('add --write to change the files. Then scan again to confirm zero hits remain.')
    return 1 if refused else 0


def main():
    ap = argparse.ArgumentParser(description='Scan for forbidden terms, review, apply approved replacements.')
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('scan')
    p.add_argument('--rules', required=True)
    p.add_argument('--out', required=True, help='TSV file to write the hits to')
    p.add_argument('--ext', default=DEFAULT_EXT)
    p.add_argument('--context', type=int, default=40)
    p.add_argument('--fail-on-hits', action='store_true')
    p.add_argument('paths', nargs='+')
    p = sub.add_parser('apply')
    p.add_argument('--hits', required=True)
    p.add_argument('--write', action='store_true')
    p.add_argument('--backup', action='store_true', help='with --write, keep a .bak copy of each changed file')
    a = ap.parse_args()
    sys.exit(cmd_scan(a) if a.cmd == 'scan' else cmd_apply(a))


if __name__ == '__main__':
    main()
