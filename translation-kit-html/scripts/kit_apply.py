#!/usr/bin/env python3
"""Take translated kit files back and keep the kit of a locale in step with the source kit.

Usage:
  python3 kit_apply.py --config LOCALES_JSON --locale KEY [--from PATH ...]
                       [--kit SOURCE_KIT_DIR] [--out LOCALE_KIT_DIR]
                       [--write-delta DIR] [--forbid TEXT ...] [--check]

  --config       locale config (the same file the export used)
  --locale       locale key, for example fr or he
  --from         translated files or folders: kit *.html files (any file names, the ids decide)
                 or *.json files of {"id": "translated content"}. May be left out to only
                 re-sync the locale kit after the source kit changed.
  --kit          source kit folder, default <config folder>/<source locale>/
  --out          locale kit folder, default <config folder>/<locale>/
  --write-delta  also write kit files that hold only the units still to translate
                 (new or changed in the source), ready to send out
  --forbid       text that must not appear in a translation (repeatable), unit is refused
  --check        report only, write nothing

What it does, unit by unit, using the current source kit as the frame:
  incoming translation   checked, then placed by id
  no incoming, existing  the existing translation is kept
  neither                the source text is written with data-l10n-state="new"
A unit whose source text changed after it was translated gets data-l10n-state="stale".
Ids that the source kit no longer has are dropped and listed (orphans). The one exception is
an extra plural form of a script string (an id ending in .zero .one .two .few .many .other
next to a source id with another of these endings), which is kept.
When the protected text is still there but its span was lost on the way, the span is put back.
A translation is refused, and the previous content kept, when a placeholder, a protected
span or an inline graphic marker is missing or changed, when it is empty, or when it
holds a script tag. Exit code 1 when anything was refused.
Standard library only. Nothing is sent anywhere.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l10n_units as U  # noqa: E402
from kit_export import kit_file  # noqa: E402

HANDLER = re.compile(r'<[^>]*\s(?:on\w+\s*=|href\s*=\s*["\']?\s*javascript:)', re.I)
GROUP_OF = re.compile(r'Translation kit\. Group: (.*?)\. Covers: (.*?)\. Generated')


def read_incoming(paths):
    """{id: (content, hash or '')} from kit html files and json files."""
    out, files = {}, []
    for p in paths:
        if os.path.isdir(p):
            files += [os.path.join(p, n) for n in sorted(os.listdir(p)) if n.endswith(('.html', '.json')) and n != 'units.json']
        else:
            files.append(p)
    for p in files:
        if p.endswith('.json'):
            with open(p, encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, list):
                data = {d['id']: d for d in data}
            for k, v in data.items():
                if isinstance(v, dict):
                    out[k] = (str(v.get('target', v.get('text', ''))).strip(), v.get('hash', ''))
                else:
                    out[k] = (str(v).strip(), '')
        else:
            for k, v in U.read_kit_file(p)[0].items():
                out[k] = (v['html'], v['hash'])
    return out, files


def remark(src, tgt):
    """Put the protection spans back when a tool or a translator kept the protected text but lost the span."""
    values = sorted(set(m for m in U.DNT_SPAN.findall(src)), key=len, reverse=True)
    if not values or U.dnt_values(src) == U.dnt_values(tgt):
        return tgt
    pat = re.compile('|'.join(re.escape(v) for v in values))
    bare = U.unmark_dnt(tgt)
    out, p = [], 0
    for m in U.TAGS.finditer(bare):
        out.append(pat.sub(lambda x: U.DNT_OPEN + x.group(0) + U.DNT_CLOSE, bare[p:m.start()]))
        out.append(m.group(0))
        p = m.end()
    out.append(pat.sub(lambda x: U.DNT_OPEN + x.group(0) + U.DNT_CLOSE, bare[p:]))
    fixed = ''.join(out)
    return fixed if U.dnt_values(src) == U.dnt_values(fixed) else tgt


def problems_of(src, tgt, typ, forbid, plural=False):
    """(errors, warnings) of one translated unit against its source kit content."""
    err, warn = [], []
    if not U.plain(tgt):
        err.append('empty')
    if re.search(r'<\s*(script|iframe|object|embed)\b', tgt, re.I):
        err.append('script or frame tag in the translation')
    if HANDLER.search(tgt) and not HANDLER.search(src):
        err.append('event handler or javascript link that the source does not have')
    # A plural form may leave a placeholder out ("one item" instead of "{n} item"), but never add one.
    def differ(a, b):
        return any(x not in a for x in b) if plural else a != b
    if differ(U.placeholders(src), U.placeholders(tgt)):
        err.append('placeholders differ: source %s, translation %s' % (U.placeholders(src), U.placeholders(tgt)))
    if differ(U.dnt_values(src), U.dnt_values(tgt)):
        err.append('protected text differs: source %s, translation %s' % (U.dnt_values(src), U.dnt_values(tgt)))
    if U.ph_numbers(src) != U.ph_numbers(tgt):
        err.append('inline graphic markers differ: source %s, translation %s' % (U.ph_numbers(src), U.ph_numbers(tgt)))
    for t in forbid:
        if t and t.lower() in U.plain(tgt).lower():
            err.append('forbidden text %r' % t)
    if typ == 'text':
        if U.inline_tags(src) != U.inline_tags(tgt):
            warn.append('inline tags differ: source %s, translation %s' % (U.inline_tags(src), U.inline_tags(tgt)))
    elif U.inline_tags(tgt):
        err.append('tags are not allowed in an attribute or script string: %s' % U.inline_tags(tgt))
    return err, warn


def main():
    ap = argparse.ArgumentParser(description='Apply translated kit files to the kit of a locale.')
    ap.add_argument('--config', required=True)
    ap.add_argument('--locale', required=True)
    ap.add_argument('--from', dest='incoming', nargs='*', default=[])
    ap.add_argument('--kit')
    ap.add_argument('--out')
    ap.add_argument('--write-delta')
    ap.add_argument('--forbid', action='append', default=[])
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    cfg = U.load_config(a.config)
    base = os.path.dirname(os.path.abspath(a.config))
    src_key = cfg['source']
    if a.locale == src_key:
        sys.exit('The source locale has no translation to apply.')
    loc = cfg['locales'].get(a.locale) or U.locale_defaults(cfg, a.locale)
    kit_dir = a.kit or os.path.join(base, src_key)
    out_dir = a.out or os.path.join(base, a.locale)
    forbid = a.forbid + list(loc.get('forbidden', []))

    source, dup = U.read_kit(kit_dir)
    if not source:
        sys.exit('No source kit in %s. Run kit_export.py first.' % kit_dir)
    if dup:
        sys.exit('Duplicate ids in the source kit: ' + ', '.join(dup[:10]))
    existing, _ = U.read_kit(out_dir)
    incoming, files = read_incoming(a.incoming)

    # frame: source files in order, with their group and covers line
    frame = {}
    for name in sorted(set(v['file'] for v in source.values())):
        with open(os.path.join(kit_dir, name), encoding='utf-8') as f:
            m = GROUP_OF.search(f.read())
        frame[name] = (m.group(1), m.group(2)) if m else (name.rsplit('.', 2)[0], '')
    notes = {i: v['note'] for i, v in source.items()}

    stats = {k: [] for k in ('applied', 'unchanged', 'kept', 'new', 'stale', 'refused', 'same', 'warn')}
    rows, delta = {}, {}
    for i, s in source.items():
        content, h, state = None, '', ''
        if i in incoming:
            tgt, in_hash = incoming[i]
            tgt = remark(s['html'], tgt)
            err, warn = problems_of(s['html'], tgt, s['type'], forbid, s['type'] == 'js' and i.endswith(U.PLURAL_SUFFIXES))
            if err:
                stats['refused'].append('%s: %s' % (i, '; '.join(err)))
            else:
                content, h = tgt, in_hash or s['hash']
                prev = existing.get(i)
                (stats['unchanged'] if prev and prev['html'] == tgt and prev['state'] != 'new' else stats['applied']).append(i)
                for w in warn:
                    stats['warn'].append('%s: %s' % (i, w))
        if content is None and i in existing and existing[i]['state'] != 'new':
            content, h = existing[i]['html'], existing[i]['hash'] or s['hash']
            stats['kept'].append(i)
        if content is None:
            content, h, state = s['html'], s['hash'], 'new'
            stats['new'].append(i)
        elif h != s['hash']:
            state = 'stale'
            stats['stale'].append(i)
        if not state and content == s['html'] and U.translatable(U.plain(U.DNT_SPAN.sub(' ', content)), U.dnt_regex()) \
                and len(U.plain(content).split()) >= 3:
            stats['same'].append(i)
        rows.setdefault(s['file'], []).append((i, s['type'], h, notes.get(i, ''), content, state))
        if state:
            delta.setdefault(s['file'], []).append((i, s['type'], s['hash'], notes.get(i, ''), s['html'], ''))
    orphans, extra = [], []
    for i in sorted(set(list(incoming) + list(existing)) - set(source)):
        # an extra plural form that this language needs (for example .few or .two) is kept next to its siblings
        sib = next((source[i[:-len(suf)] + s2] for suf in U.PLURAL_SUFFIXES if i.endswith(suf)
                    for s2 in U.PLURAL_SUFFIXES if i[:-len(suf)] + s2 in source), None)
        content = incoming[i][0] if i in incoming else existing[i]['html']
        if sib and sib['type'] == 'js' and U.plain(content) and not problems_of(sib['html'], remark(sib['html'], content), 'js', forbid, True)[0]:
            rows.setdefault(sib['file'], []).append((i, 'js', '', 'Extra plural form for this language', remark(sib['html'], content), ''))
            extra.append(i)
        else:
            orphans.append(i)

    def write(folder, table, key, lang, direction):
        os.makedirs(folder, exist_ok=True)
        keep = set()
        for name, (group, covers) in frame.items():
            if name not in table:
                continue
            out_name = '%s.%s.html' % (group, key)
            keep.add(out_name)
            with open(os.path.join(folder, out_name), 'w', encoding='utf-8', newline='\n') as f:
                f.write(kit_file(group, covers, lang, direction, table[name], '%s (%s)' % (group, key)))
        for old in os.listdir(folder):
            if old.endswith('.html') and old not in keep:
                os.remove(os.path.join(folder, old))

    if not a.check:
        write(out_dir, rows, a.locale, loc['lang'], loc['dir'])
        if a.write_delta:
            src_loc = cfg['locales'][src_key]
            write(a.write_delta, delta, src_key, src_loc['lang'], src_loc['dir'])

    total = len(source)
    done = total - len(stats['new'])
    print('kit apply %s: %d source units, %d translated (%d applied now, %d unchanged, %d kept), %d new, %d stale, %d refused, %d orphans dropped' % (
        a.locale, total, done, len(stats['applied']), len(stats['unchanged']), len(stats['kept']), len(stats['new']),
        len(stats['stale']), len(stats['refused']), len(orphans)))
    for label, key in (('REFUSED', 'refused'), ('STALE (source changed after translation)', 'stale'),
                       ('NEW (not translated)', 'new'), ('WARN', 'warn'), ('SAME AS SOURCE', 'same')):
        for x in stats[key][:40]:
            print('  %s  %s' % (label, x))
        if len(stats[key]) > 40:
            print('  %s  ... and %d more' % (label, len(stats[key]) - 40))
    for x in extra:
        print('  EXTRA PLURAL FORM (kept)  ' + x)
    for x in orphans[:40]:
        print('  ORPHAN (id no longer in the source kit, dropped)  ' + x)
    if not a.check:
        print('locale kit: ' + out_dir + ((', delta: ' + a.write_delta) if a.write_delta else ''))
    return 1 if stats['refused'] else 0


if __name__ == '__main__':
    sys.exit(main())
