#!/usr/bin/env python3
"""Build one set of emails in several languages from a single template.

Usage:
    python3 build_emails.py --project DIR --out DIR [--strict] [--only-lang he,de]

DIR (the project folder) must contain:
    emails.json          index: source language, links, do-not-translate tokens, list of emails
    layout.html          the shared shell, with [[...]] placeholders
    bodies/<id>.html     one body fragment per email, with [[t:key]] placeholders
    strings/<lang>.json  one file per language: "_meta", "shared", and one object per email id

Placeholders:
    [[lang]] [[dir]] [[align]] [[align_end]] [[font_stack]]   from the language's "_meta"
    [[t:key]]            string of the current email, e.g. [[t:greeting]]
    [[t:shared.key]]     string shared by all emails, e.g. [[t:shared.footer]]
    [[url:name]]         link from emails.json "links", resolved for the language
    [[body]]             in layout.html only: the email body
    [[subject]] [[preheader]]   in layout.html only

Merge fields of your sending tool (default pattern {{name}}) pass through untouched.

Output:
    OUT/<lang>/<id>.html   the HTML part
    OUT/<lang>/<id>.txt    the plain-text part
    OUT/index.html         preview page: every email in every language, with subject and preheader
    OUT/email-index.csv    one row per email and language (id, trigger, delay, language, subject...)

Checks (printed as warnings; with --strict any warning makes the exit code 1):
    missing key (falls back to the source language), unused key, merge fields that differ from
    the source language, do-not-translate token missing, inline tags that differ from the source
    language, unknown link name, subject or preheader over the length limit.

Standard library only. Reads and writes local files only.
"""
import argparse, csv, html, json, os, re, sys

PH = re.compile(r'\[\[([a-z_]+)(?::([A-Za-z0-9_.\-]+))?\]\]')
TAG = re.compile(r'<[^>]+>')
warnings = []


def warn(msg):
    warnings.append(msg)
    print('  warning: ' + msg)


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def tag_names(s):
    return [re.match(r'</?\s*([a-zA-Z0-9]*)', t).group(0).lower() for t in TAG.findall(s)]


def wrap_ltr_tokens(text, tokens):
    """In RTL text, wrap do-not-translate tokens that sit in text (not inside a tag) in a dir=ltr span."""
    if not tokens:
        return text
    rx = re.compile('|'.join(re.escape(t) for t in sorted(tokens, key=len, reverse=True)))
    out, pos = [], 0
    for m in TAG.finditer(text):
        out.append(rx.sub(lambda x: '<span dir="ltr">%s</span>' % x.group(0), text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(rx.sub(lambda x: '<span dir="ltr">%s</span>' % x.group(0), text[pos:]))
    return ''.join(out)


def to_plain(fragment):
    """HTML fragment to a readable plain-text part."""
    s = re.sub(r'<!--.*?-->', '', fragment, flags=re.S)
    s = re.sub(r'<a\b[^>]*href="([^"]*)"[^>]*>(.*?)</a>',
               lambda m: '%s: %s' % (TAG.sub('', m.group(2)).strip(), m.group(1)), s, flags=re.S | re.I)
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<li\b[^>]*>', '- ', s, flags=re.I)
    s = re.sub(r'</(p|div|tr|h[1-6]|li|table|ul|ol)>', '\n\n', s, flags=re.I)
    s = TAG.sub('', s)
    s = html.unescape(s)
    lines = [re.sub(r'[ \t]+', ' ', ln).strip() for ln in s.split('\n')]
    out = []
    for ln in lines:
        if ln or (out and out[-1]):
            out.append(ln)
    return '\n'.join(out).strip() + '\n'


def main():
    ap = argparse.ArgumentParser(description='Build multilingual emails from one template.')
    ap.add_argument('--project', required=True, help='folder with emails.json, layout.html, bodies/, strings/')
    ap.add_argument('--out', required=True, help='output folder')
    ap.add_argument('--strict', action='store_true', help='exit with code 1 when there is any warning')
    ap.add_argument('--only-lang', default='', help='comma-separated language codes to build')
    ap.add_argument('--subject-max', type=int, default=60)
    ap.add_argument('--preheader-max', type=int, default=110)
    a = ap.parse_args()

    cfg = load_json(os.path.join(a.project, 'emails.json'))
    src = cfg['source_language']
    merge_rx = re.compile(cfg.get('merge_field_pattern', r'\{\{\s*[A-Za-z0-9_.]+\s*\}\}'))
    dnt = cfg.get('do_not_translate', [])
    links = cfg.get('links', {})
    layout = read(os.path.join(a.project, 'layout.html'))

    sdir = os.path.join(a.project, 'strings')
    strings = {f[:-5]: load_json(os.path.join(sdir, f)) for f in sorted(os.listdir(sdir)) if f.endswith('.json')}
    if src not in strings:
        sys.exit('strings/%s.json (the source language) is missing' % src)
    langs = [src] + [l for l in strings if l != src]
    if a.only_lang:
        keep = set(a.only_lang.split(','))
        langs = [l for l in langs if l in keep or l == src]

    rows = []
    for lang in langs:
        S = strings[lang]
        meta = S.get('_meta', {})
        direction = meta.get('dir', 'ltr')
        if direction not in ('ltr', 'rtl'):
            sys.exit('%s: _meta.dir must be ltr or rtl' % lang)
        base = {
            'lang': meta.get('lang', lang), 'dir': direction,
            'align': 'right' if direction == 'rtl' else 'left',
            'align_end': 'left' if direction == 'rtl' else 'right',
            'font_stack': meta.get('font_stack', 'Arial, Helvetica, sans-serif'),
        }
        print('%s (%s)' % (lang, direction))
        for em in cfg['emails']:
            eid = em['id']
            used = set()

            def lookup(key, eid=eid, lang=lang, S=S):
                group, _, name = key.partition('.') if key.startswith('shared.') else (eid, '', key)
                used.add((group, name))
                val = S.get(group, {}).get(name)
                srcval = strings[src].get(group, {}).get(name)
                if srcval is None:
                    warn('%s/%s: key "%s" is not in the source language file' % (lang, eid, key))
                    return '[[MISSING %s]]' % key
                if val is None or not str(val).strip():
                    warn('%s/%s: key "%s" is missing, source text used' % (lang, eid, key))
                    return srcval
                if lang != src:
                    if sorted(merge_rx.findall(val)) != sorted(merge_rx.findall(srcval)):
                        warn('%s/%s: merge fields of "%s" differ from the source' % (lang, eid, key))
                    if tag_names(val) != tag_names(srcval):
                        warn('%s/%s: inline tags of "%s" differ from the source' % (lang, eid, key))
                    for tok in dnt:
                        if tok in srcval and tok not in val:
                            warn('%s/%s: "%s" should keep the token "%s"' % (lang, eid, key, tok))
                return val

            def url(name, lang=lang, eid=eid, meta=meta):
                if name not in links:
                    warn('%s/%s: unknown link "%s"' % (lang, eid, name))
                    return '#'
                over = meta.get('links', {}).get(name)
                if over:
                    return over
                return links[name].replace('{lang}', lang).replace('{lang_path}', meta.get('lang_path', ''))

            def fill(text, in_body, extra=None):
                def rep(m):
                    kind, arg = m.group(1), m.group(2)
                    if kind == 't' and arg:
                        v = lookup(arg)
                        if in_body and direction == 'rtl':
                            v = wrap_ltr_tokens(v, dnt)
                        return PH.sub(rep, v)       # strings may hold [[url:...]]
                    if kind == 'url' and arg:
                        return html.escape(url(arg), quote=True)
                    if kind in base and not arg:
                        return base[kind]
                    if extra and kind in extra and not arg:
                        return extra[kind]
                    return m.group(0)
                return PH.sub(rep, text)

            body_path = os.path.join(a.project, 'bodies', eid + '.html')
            body = fill(read(body_path), True)
            subject = TAG.sub('', fill('[[t:subject]]', False))
            preheader = TAG.sub('', fill('[[t:preheader]]', False))
            if len(subject) > a.subject_max:
                warn('%s/%s: subject is %d characters (limit %d)' % (lang, eid, len(subject), a.subject_max))
            if len(preheader) > a.preheader_max:
                warn('%s/%s: preheader is %d characters (limit %d)' % (lang, eid, len(preheader), a.preheader_max))
            page = fill(layout, True, {'body': '\x00BODY\x00', 'subject': html.escape(subject, quote=True),
                                       'preheader': html.escape(preheader, quote=True)})
            page = page.replace('\x00BODY\x00', body)
            left = PH.findall(page)
            if left:
                warn('%s/%s: placeholder left in output: %s' % (lang, eid, left[0]))
            write(os.path.join(a.out, lang, eid + '.html'), page)
            shared_txt = fill(cfg.get('plain_text_footer', ''), False)
            write(os.path.join(a.out, lang, eid + '.txt'), to_plain(body) + ('\n' + to_plain(shared_txt) if shared_txt else ''))
            for name in S.get(eid, {}):
                if (eid, name) not in used and name not in ('subject', 'preheader'):
                    warn('%s/%s: key "%s" is not used by the template' % (lang, eid, name))
            rows.append({'id': eid, 'trigger': em.get('trigger', ''), 'delay': em.get('delay', ''),
                         'type': em.get('type', ''), 'language': lang, 'dir': direction,
                         'subject': subject, 'preheader': preheader,
                         'html': '%s/%s.html' % (lang, eid), 'text': '%s/%s.txt' % (lang, eid)})

    cols = ['id', 'type', 'trigger', 'delay', 'language', 'dir', 'subject', 'preheader', 'html', 'text']
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'email-index.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    e = lambda s: html.escape(str(s), quote=True)
    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Email preview index</title>',
           '<style>body{font-family:Arial,sans-serif;margin:24px;color:#222}table{border-collapse:collapse;width:100%}'
           'td,th{border:1px solid #ccc;padding:8px;vertical-align:top;text-align:start}th{background:#f2f2f2}'
           '.pre{color:#666;font-size:13px}.meta{color:#666;font-size:12px}</style></head><body>',
           '<h1>Email preview index</h1><p>%d emails, %d languages, %d warnings. Open each cell and read it as a recipient would.</p>'
           % (len(cfg['emails']), len(langs), len(warnings)), '<table><tr><th>Email</th>']
    out += ['<th>%s</th>' % e(l) for l in langs]
    out.append('</tr>')
    for em in cfg['emails']:
        out.append('<tr><td><b>%s</b><div class="meta">%s<br>trigger: %s<br>delay: %s</div></td>'
                   % (e(em['id']), e(em.get('type', '')), e(em.get('trigger', '')), e(em.get('delay', ''))))
        for l in langs:
            r = next(x for x in rows if x['id'] == em['id'] and x['language'] == l)
            out.append('<td dir="%s" lang="%s"><a href="%s">%s</a><div class="pre">%s</div>'
                       '<div class="meta" dir="ltr"><a href="%s">plain text</a></div></td>'
                       % (r['dir'], e(l), e(r['html']), e(r['subject']), e(r['preheader']), e(r['text'])))
        out.append('</tr>')
    out.append('</table>')
    if warnings:
        out.append('<h2>Warnings</h2><ul>%s</ul>' % ''.join('<li>%s</li>' % e(w) for w in warnings))
    out.append('</body></html>')
    write(os.path.join(a.out, 'index.html'), '\n'.join(out) + '\n')
    print('%d files for %d emails in %d languages, %d warnings -> %s'
          % (len(rows) * 2, len(cfg['emails']), len(langs), len(warnings), a.out))
    sys.exit(1 if (a.strict and warnings) else 0)


if __name__ == '__main__':
    main()
