#!/usr/bin/env python3
"""Status of every blog article in every blog language, and safe intake of reviewed translations.

Usage:
    python3 blog_status.py status --source DIR --translations DIR --langs he,de
                                  [--fields title,summary,meta_description,image_alt,body_html]
                                  [--html-field body_html] [--json FILE] [--fail-on missing,stale,problem]
    python3 blog_status.py hash --source DIR --slug SLUG [--fields ...]
    python3 blog_status.py stamp --source DIR --translations DIR --lang he --slug SLUG
                                 [--status draft] [--fields ...]
    python3 blog_status.py apply-review --source DIR --translations DIR --lang he --slug SLUG
                                 --reviewed FILE.json --reviewer "Name" [--fields ...] [--write]

Layout it expects (names of folders are yours, passed as arguments):
    SOURCE/<slug>.json                 one source article per file, a flat JSON object
    TRANSLATIONS/<lang>/<slug>.json    one translation per file:
        {
          "source_hash": "...",          hash of the source content fields at translation time
          "status": "draft" | "reviewed",
          "reviewed_by": "", "reviewed_at": "",
          "fields": { "title": "...", "summary": "...", "body_html": "..." }
        }

Statuses reported by "status":
    missing    no translation file
    stale      the source content changed after the translation was made (hash differs)
    draft      up to date, not yet reviewed by a person
    reviewed   up to date and reviewed
    orphan     a translation exists for a slug that has no source article
    excluded   the source article has "translate": false (not meant for translation)
  and "problem" notes: an empty content field, or a different sequence of HTML tags in the
  HTML field compared with the source.

"stamp" writes the current source hash into a translation file (use it right after translating).
"apply-review" copies ONLY the content fields from a reviewer's file into the translation,
checks them, and marks it reviewed. It is a dry run unless --write is given.

Exit code of "status": 1 when a status named in --fail-on is present, else 0.
Standard library only. Reads and writes local files only. Calls no translation service.
"""
import argparse, datetime, hashlib, json, os, re, sys

DEFAULT_FIELDS = 'title,summary,meta_description,image_alt,body_html'
TAG = re.compile(r'</?[a-zA-Z][^>]*>')


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def save(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write('\n')


def source_hash(article, fields):
    payload = json.dumps([str(article.get(f, '') or '') for f in fields], ensure_ascii=False)
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()[:16]


def tag_seq(s):
    """Tag names in order, e.g. ['<p', '</p', '<a', '</a']. Attributes are ignored except href."""
    out = []
    for t in TAG.findall(s or ''):
        name = re.match(r'</?\s*[a-zA-Z0-9]+', t).group(0).lower().replace(' ', '')
        href = re.search(r'href="([^"]*)"', t)
        out.append(name + (' ' + href.group(1) if href else ''))
    return out


def problems(src, fields_tr, fields, html_field):
    p = []
    for f in fields:
        if str(src.get(f, '') or '').strip() and not str(fields_tr.get(f, '') or '').strip():
            p.append('%s is empty' % f)
    if html_field in fields and str(fields_tr.get(html_field, '') or '').strip():
        a = [x.split(' ')[0] for x in tag_seq(src.get(html_field, ''))]
        b = [x.split(' ')[0] for x in tag_seq(fields_tr.get(html_field, ''))]
        if a != b:
            k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            p.append('%s: tags differ from the source (%d in source, %d in translation, first difference at tag %d)'
                     % (html_field, len(a), len(b), k + 1))
    return p


def slugs_in(d):
    return sorted(f[:-5] for f in os.listdir(d) if f.endswith('.json')) if os.path.isdir(d) else []


def cmd_status(a, fields):
    langs = [l for l in a.langs.split(',') if l]
    src_slugs = slugs_in(a.source)
    rows, counts = [], {}
    for lang in langs:
        tdir = os.path.join(a.translations, lang)
        for slug in src_slugs:
            src = load(os.path.join(a.source, slug + '.json'))
            h = source_hash(src, fields)
            tp = os.path.join(tdir, slug + '.json')
            row = {'slug': slug, 'lang': lang, 'source_hash': h, 'notes': []}
            if src.get('translate') is False:
                row['status'] = 'excluded'
                row['notes'].append('source has "translate": false')
                if os.path.exists(tp):
                    row['notes'].append('a translation file exists anyway')
            elif not os.path.exists(tp):
                row['status'] = 'missing'
            else:
                tr = load(tp)
                if tr.get('source_hash') != h:
                    row['status'] = 'stale'
                    row['notes'].append('translated from source %s, source is now %s' % (tr.get('source_hash') or 'unknown', h))
                    if tr.get('status') == 'reviewed':
                        row['notes'].append('was reviewed by %s: keep that text as the base for the update' % (tr.get('reviewed_by') or 'someone'))
                else:
                    row['status'] = 'reviewed' if tr.get('status') == 'reviewed' else 'draft'
                pr = problems(src, tr.get('fields', {}), fields, a.html_field)
                if pr:
                    row['notes'] += ['problem: ' + x for x in pr]
                    counts['problem'] = counts.get('problem', 0) + 1
            counts[row['status']] = counts.get(row['status'], 0) + 1
            rows.append(row)
        for slug in slugs_in(tdir):
            if slug not in src_slugs:
                rows.append({'slug': slug, 'lang': lang, 'status': 'orphan', 'source_hash': '', 'notes': ['no source article with this slug']})
                counts['orphan'] = counts.get('orphan', 0) + 1
    w = max([len(r['slug']) for r in rows] + [4])
    print('%-*s  %-6s  %-9s  %s' % (w, 'slug', 'lang', 'status', 'notes'))
    for r in rows:
        print('%-*s  %-6s  %-9s  %s' % (w, r['slug'], r['lang'], r['status'], '; '.join(r['notes'])))
    print()
    print('%d source articles, %d languages: %s' % (len(src_slugs), len(langs),
          ', '.join('%s %d' % (k, counts[k]) for k in ('reviewed', 'draft', 'stale', 'missing', 'excluded', 'orphan', 'problem') if k in counts) or 'nothing to report'))
    if a.json:
        save(a.json, {'generated': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                      'fields': fields, 'counts': counts, 'rows': rows})
    fail = {x for x in (a.fail_on or '').split(',') if x}
    return 1 if any(counts.get(x) for x in fail) else 0


def cmd_hash(a, fields):
    print(source_hash(load(os.path.join(a.source, a.slug + '.json')), fields))
    return 0


def cmd_stamp(a, fields):
    src = load(os.path.join(a.source, a.slug + '.json'))
    tp = os.path.join(a.translations, a.lang, a.slug + '.json')
    if not os.path.exists(tp):
        sys.exit('no translation file: %s' % tp)
    tr = load(tp)
    tr['source_hash'] = source_hash(src, fields)
    tr['status'] = a.status
    if a.status != 'reviewed':
        tr['reviewed_by'], tr['reviewed_at'] = '', ''
    save(tp, tr)
    print('%s/%s stamped with source hash %s, status %s' % (a.lang, a.slug, tr['source_hash'], a.status))
    return 0


def cmd_apply_review(a, fields):
    src = load(os.path.join(a.source, a.slug + '.json'))
    tp = os.path.join(a.translations, a.lang, a.slug + '.json')
    if not os.path.exists(tp):
        sys.exit('no translation file to update: %s' % tp)
    tr, rev = load(tp), load(a.reviewed)
    rev_fields = rev.get('fields', rev) if isinstance(rev.get('fields', None), dict) else rev
    h = source_hash(src, fields)
    if tr.get('source_hash') != h:
        sys.exit('refused: the translation is stale (source changed). Update the translation first, then review it.')
    new = dict(tr.get('fields', {}))
    taken, ignored = [], []
    for k, v in rev_fields.items():
        if k in fields:
            if isinstance(v, str) and v.strip() and v != new.get(k):
                new[k] = v
                taken.append(k)
        else:
            ignored.append(k)
    pr = problems(src, new, fields, a.html_field)
    if a.html_field in fields:
        sa = sorted(x for x in tag_seq(src.get(a.html_field, '')) if ' ' in x)
        sb = sorted(x for x in tag_seq(new.get(a.html_field, '')) if ' ' in x)
        if sa != sb:
            print('note: link targets in %s differ from the source. Confirm this is intended (localized links).' % a.html_field)
    print('fields changed by the reviewer: %s' % (', '.join(taken) or 'none'))
    if ignored:
        print('fields in the reviewed file that were NOT taken (not content fields): %s' % ', '.join(sorted(ignored)))
    if pr:
        for x in pr:
            print('problem: ' + x)
        sys.exit('refused: fix the problems above in the reviewed file and run again.')
    if not a.write:
        print('dry run: nothing written. Add --write to save and mark as reviewed.')
        return 0
    tr['fields'] = new
    tr['status'] = 'reviewed'
    tr['reviewed_by'] = a.reviewer
    tr['reviewed_at'] = datetime.date.today().isoformat()
    save(tp, tr)
    print('%s/%s saved, status reviewed by %s' % (a.lang, a.slug, a.reviewer))
    return 0


def main():
    ap = argparse.ArgumentParser(description='Blog translation status and review intake.')
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p, need_tr=True):
        p.add_argument('--source', required=True)
        if need_tr:
            p.add_argument('--translations', required=True)
        p.add_argument('--fields', default=DEFAULT_FIELDS, help='content fields, comma-separated')
        p.add_argument('--html-field', default='body_html')

    p = sub.add_parser('status'); common(p)
    p.add_argument('--langs', required=True, help='blog languages, comma-separated')
    p.add_argument('--json'); p.add_argument('--fail-on', default='')
    p = sub.add_parser('hash'); common(p, False); p.add_argument('--slug', required=True)
    p = sub.add_parser('stamp'); common(p)
    p.add_argument('--lang', required=True); p.add_argument('--slug', required=True)
    p.add_argument('--status', choices=['draft', 'reviewed'], default='draft')
    p = sub.add_parser('apply-review'); common(p)
    p.add_argument('--lang', required=True); p.add_argument('--slug', required=True)
    p.add_argument('--reviewed', required=True); p.add_argument('--reviewer', required=True)
    p.add_argument('--write', action='store_true')
    a = ap.parse_args()
    fields = [f.strip() for f in a.fields.split(',') if f.strip()]
    sys.exit({'status': cmd_status, 'hash': cmd_hash, 'stamp': cmd_stamp, 'apply-review': cmd_apply_review}[a.cmd](a, fields))


if __name__ == '__main__':
    main()
