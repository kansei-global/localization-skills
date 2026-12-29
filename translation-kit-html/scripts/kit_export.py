#!/usr/bin/env python3
"""Export the translatable content of a static HTML site as a translation kit.

Usage:
  python3 kit_export.py --src SITE_DIR --config LOCALES_JSON [--out KIT_DIR]
                        [--manifest FILE] [--json] [--check]

  --src       folder with the source-language pages
  --config    locale config (see the i18n-foundation skill, references/locale-config.md).
              Minimum: {"source": "en", "locales": {"en": {}, "fr": {}}}
  --out       kit folder, default: <config folder>/<source locale>/
  --manifest  manifest file, default: <config folder>/MANIFEST.md
  --json      also write units.json next to the kit files (for an AI translator or a script)
  --check     write nothing, exit 1 when the kit on disk differs from a fresh export

Output: one standalone HTML file per group (a page, a marked section, or shared
parts such as the navigation), named <group>.<source locale>.html. Every unit is

  <div class="u" data-l10n-id="ID" data-l10n-type="text|attr|js"
       data-l10n-hash="8 hex" data-l10n-note="context for the translator">content</div>

Protected parts are wrapped in <span class="l10n-dnt" translate="no">. Inline
graphics are <i class="l10n-ph" data-ph="1" translate="no"></i>.
Standard library only. Nothing is sent anywhere.
"""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l10n_units as U  # noqa: E402

STYLE = ('body{font:16px/1.5 system-ui,sans-serif;max-width:860px;margin:24px auto;padding:0 16px;color:#111}'
         '.u{border:1px solid #ccd;border-radius:8px;padding:10px 12px;margin:0 0 10px}'
         '.u::before{content:attr(data-l10n-id) "  |  " attr(data-l10n-note);display:block;'
         'font:12px/1.4 ui-monospace,monospace;color:#667;margin-bottom:4px;direction:ltr;text-align:left}'
         '.u[data-l10n-state]{border-color:#c80}.l10n-dnt{background:#eef;border-radius:3px}'
         '.l10n-ph::before{content:"[graphic]";color:#99a;font-size:12px}')


def kit_file(group, covers, lang, direction, rows, title):
    """One kit file. rows: [(id, type, hash, note, content, state)]."""
    out = ['<!DOCTYPE html>', '<html lang="%s" dir="%s">' % (lang, direction), '<head>', '<meta charset="UTF-8">',
           '<meta name="robots" content="noindex">', '<title translate="no">%s</title>' % html.escape(title),
           '<style>%s</style>' % STYLE, '</head>', '<body>',
           '<!-- Translation kit. Group: %s. Covers: %s. Generated file: translate the content of each unit, '
           'keep ids, attributes and protected spans. -->' % (group, covers)]
    for i, typ, h, note, content, state in rows:
        out.append('<div class="u" data-l10n-id="%s" data-l10n-type="%s" data-l10n-hash="%s"%s data-l10n-note="%s">%s</div>' % (
            html.escape(i, quote=True), typ, h, (' data-l10n-state="%s"' % state) if state else '',
            html.escape(note, quote=True), content))
    out += ['</body>', '</html>', '']
    return '\n'.join(out)


def collect(src_dir, cfg):
    """Groups in first-seen order: {group: {'units': [Unit], 'pages': [page]}}. Shared ids are kept once."""
    groups, by_id, problems, warnings = {}, {}, [], []
    for page, units in U.all_units(src_dir, cfg).items():
        local = {}
        for u in units:
            if u.id in local and u.explicit:
                problems.append('%s: id %s is used twice on the page' % (page, u.id))
            local[u.id] = u
            if u.warn:
                warnings.append('%s: %s %s' % (page, u.id, u.warn))
            g = groups.setdefault(u.group, {'units': [], 'pages': []})
            if page not in g['pages']:
                g['pages'].append(page)
            if u.id in by_id:
                if by_id[u.id].kit != u.kit:
                    problems.append('id %s has two different texts (%s and %s)' % (u.id, by_id[u.id].page, page))
                continue
            by_id[u.id] = u
            g['units'].append(u)
    return groups, by_id, problems, warnings


def main():
    ap = argparse.ArgumentParser(description='Export a translation kit from a static HTML site.')
    ap.add_argument('--src', required=True)
    ap.add_argument('--config', required=True)
    ap.add_argument('--out')
    ap.add_argument('--manifest')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    cfg = U.load_config(a.config)
    base = os.path.dirname(os.path.abspath(a.config))
    key = cfg['source']
    loc = cfg['locales'][key]
    out_dir = a.out or os.path.join(base, key)
    manifest = a.manifest or os.path.join(base, 'MANIFEST.md')

    groups, by_id, problems, warnings = collect(a.src, cfg)
    if problems:
        for p in problems:
            print('ERROR  ' + p)
        return 2
    files, rows_m, total_u, total_w = {}, [], 0, 0
    for n, (group, g) in enumerate(groups.items(), 1):
        name = '%s.%s.html' % (group, key)
        covers = ', '.join(g['pages'])
        rows = [(u.id, u.type, u.hash, u.note, u.kit, '') for u in g['units']]
        files[name] = kit_file(group, covers, loc['lang'], loc['dir'], rows, '%s (%s)' % (group, key))
        w = sum(u.words for u in g['units'])
        rows_m.append('| %d | `%s` | %s | %d | %d |' % (n, name, covers, len(g['units']), w))
        total_u += len(g['units'])
        total_w += w
    seen_text = {}
    for u in by_id.values():
        seen_text[u.kit] = seen_text.get(u.kit, 0) + 1
    repeats = sum(c - 1 for c in seen_text.values())
    md = ['# Translation Kit Manifest', '',
          'Generated by `kit_export.py`. Do not edit by hand, run the export again.', '',
          'Source locale: %s (%s). Files: %d. Units: %d. Words: %d. Units that repeat another unit word for word: %d.' % (
              key, loc['lang'], len(files), total_u, total_w, repeats), '',
          'Words are counted on the visible source text, including protected names. A tool with a translation '
          'memory will count repeated units once, so its billable count can be lower.', '',
          '| # | File | Covers | Units | Words |', '|---:|---|---|---:|---:|'] + rows_m + ['']
    if cfg['dnt']:
        md += ['Protected terms (never translated): ' + ', '.join('`%s`' % t for t in cfg['dnt']), '']
    md = '\n'.join(md)

    if a.check:
        stale = []
        have = sorted(n for n in os.listdir(out_dir) if n.endswith('.html')) if os.path.isdir(out_dir) else []
        for name, text in files.items():
            p = os.path.join(out_dir, name)
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != text:
                stale.append(name)
        stale += [n for n in have if n not in files]
        print('kit check: %d files, %d units, %s' % (len(files), total_u, 'up to date' if not stale else 'OUT OF DATE: ' + ', '.join(stale)))
        return 1 if stale else 0

    os.makedirs(out_dir, exist_ok=True)
    for old in os.listdir(out_dir):
        if old.endswith('.%s.html' % key) and old not in files:
            os.remove(os.path.join(out_dir, old))
            print('removed  ' + old)
    for name, text in files.items():
        with open(os.path.join(out_dir, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    with open(manifest, 'w', encoding='utf-8', newline='\n') as f:
        f.write(md)
    if a.json:
        data = [{'id': u.id, 'type': u.type, 'group': u.group, 'hash': u.hash, 'words': u.words, 'note': u.note,
                 'source': u.kit} for u in by_id.values()]
        with open(os.path.join(out_dir, 'units.json'), 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    for w in warnings:
        print('WARN   ' + w)
    print('kit export: %d files, %d units, %d words -> %s' % (len(files), total_u, total_w, out_dir))
    print('manifest: ' + manifest)
    return 0


if __name__ == '__main__':
    sys.exit(main())
