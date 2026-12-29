#!/usr/bin/env python3
"""Build every locale of a static HTML site from one source site and the translated kits.

Usage:
  python3 build_locales.py --src SITE_DIR --config LOCALES_JSON --out OUT_DIR
                           [--locale KEY ...] [--l10n DIR] [--sitemap] [--strict]
                           [--strip-markers] [--report FILE] [--check]

  --src      folder with the source-language pages (the single source of structure)
  --config   locale config, see references/locale-config.md
  --out      output folder. The source site is copied to its root and each locale
             is written under its path prefix, for example OUT_DIR/de/
  --locale   build only these locales. Without it: every locale with "published": true.
             A locale named here is built even when it is not published (for preview);
             such pages get a noindex tag and stay out of hreflang and the sitemap.
  --l10n     folder that holds one kit folder per locale, default: the config folder
  --sitemap  write OUT_DIR/sitemap.xml with every indexable page of the published locales
  --strict   exit 1 when a unit has no translation, is stale, or cannot be placed
  --strip-markers  remove the data-l10n-* attributes from the built pages
  --report   write a JSON report
  --check    report only, write nothing

For every page of every locale the build:
  1. finds each unit again with the same extractor that made the kit and replaces it by id
     (a unit with no translation keeps the source text and is reported)
  2. sets lang and dir on <html>
  3. rewrites internal links so they stay inside the locale, makes asset links root-absolute,
     and points language links (<a hreflang="xx">) at the same page in that language
  4. sets the canonical link and og:url, writes the hreflang set (published locales + x-default)
  5. replaces per-locale fixed values (prices, phone numbers, dates) from "values"
  6. applies the per-locale layout overrides from "layout" (remove, replace, css)
  7. injects the script strings as window.L10N_STRINGS and writes them as JSON
Standard library only. Nothing is sent anywhere and nothing is deployed.
"""
import argparse
import html
import json
import os
import posixpath
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l10n_units as U  # noqa: E402

URL_ATTRS = ('href', 'src', 'action', 'poster', 'data-src')
HEAD_MARK = '<!-- l10n:head -->'


def esc_attr(v):
    return html.escape(v, quote=True).replace('&#x27;', "'")


def page_url(page):
    """'pricing/index.html' -> '/pricing/', 'about.html' -> '/about.html'."""
    return '/' + re.sub(r'(^|/)index\.html?$', r'\1', page)


def loc_url(cfg, loc, page):
    return cfg['base_path'] + (loc['path'] + '/' if loc['path'] else '') + page_url(page)[1:]


def resolve(url, page, cfg, localized):
    """Classify a URL found on a page. Returns (kind, root path, tail). kind: page, asset, other."""
    u = url.strip()
    if cfg['site_url'] and u.startswith(cfg['site_url'] + '/'):
        u = u[len(cfg['site_url']):]
    elif u == cfg['site_url']:
        u = '/'
    if not u or u.startswith(('#', '//', '?')) or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', u):
        return 'other', url, ''
    m = re.match(r'([^?#]*)(.*)$', u, re.S)
    path, tail = m.group(1), m.group(2)
    if path.startswith('/'):
        bp = cfg['base_path']
        path = path[len(bp):] if path.startswith(bp) else path[1:]
    else:
        path = posixpath.normpath(posixpath.join(posixpath.dirname(page), path)) + ('/' if path.endswith('/') else '')
        if path.startswith('..'):
            return 'other', url, ''
        if path in ('.', './'):
            path = ''
    cand = [path, path + 'index.html', path.rstrip('/') + '/index.html', path + '.html'] if path else ['index.html']
    for c in cand:
        if c in localized:
            return 'page', c, tail
    return 'asset', path, tail


def set_html_attrs(src, lang, direction):
    m = re.search(r'<html\b[^>]*>', src, re.I)
    if not m:
        return src
    tag = m.group(0)
    for name, val in (('lang', lang), ('dir', direction)):
        if re.search(r'\s%s\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)' % name, tag, re.I):
            tag = re.sub(r'(\s%s\s*=\s*)("[^"]*"|\'[^\']*\'|[^\s>]+)' % name, lambda x: x.group(1) + '"%s"' % val, tag, count=1, flags=re.I)
        else:
            tag = tag[:-1] + ' %s="%s">' % (name, val)
    return src[:m.start()] + tag + src[m.end():]


def value_regex(key):
    return re.compile(r'(?<![\w.,])' + re.escape(key) + r'(?![\w]|[.,]\d)')


class Report:
    def __init__(self):
        self.expected, self.applied, self.missing, self.stale, self.errors, self.unused = set(), set(), set(), set(), [], []

    def as_dict(self, key, loc):
        return {'locale': key, 'lang': loc['lang'], 'dir': loc['dir'], 'path': loc['path'],
                'units_in_source': len(self.expected), 'units_applied': len(self.applied),
                'missing': sorted(self.missing), 'stale': sorted(self.stale), 'errors': self.errors,
                'unused': self.unused}


def translate_page(src, page, kit, cfg, dnt, rep, is_source):
    """Replace every unit of a source page by its translation. Returns the new HTML."""
    units, _root = U.extract_units(src, page, dnt, cfg.get('text_attrs'), cfg.get('meta_names'))
    edits = []
    for u in units:
        rep.expected.add(u.id)
        if is_source:
            rep.applied.add(u.id)
            continue
        t = kit.get(u.id)
        if not t or t['state'] == 'new':
            rep.missing.add(u.id)
            continue
        if t['hash'] and t['hash'] != u.hash:
            rep.stale.add(u.id)
        try:
            if u.type == 'text':
                new = U.from_kit_text(t['html'], u.raw)
                lead = u.source[:len(u.source) - len(u.source.lstrip())]
                new = lead + new + u.source[len(u.source.rstrip()):]
            else:
                new = esc_attr(U.from_kit_plain(t['html'], u.source))
        except ValueError as e:
            rep.errors.append('%s: %s' % (u.id, e))
            continue
        edits.append((u.start, u.end, new))
        rep.applied.add(u.id)
    return U.apply_edits(src, edits)


def finish_page(out, page, key, loc, cfg, localized, strings, indexable, strip=False):
    """Steps 2 to 7 on a page whose units are already in the target language."""
    is_source = key == cfg['source']
    out = set_html_attrs(out, loc['lang'], loc['dir'])
    root = U.parse(out)
    edits, has_canonical = [], False
    published = [k for k in cfg['order'] if cfg['locales'][k]['published']]
    for n in U.walk(root):
        if n.tag == 'link' and n.attrs.get('rel', '').lower() == 'alternate' and 'hreflang' in n.attrs:
            edits.append((n.start, n.end, ''))          # the hreflang set is always written fresh
            continue
        if n.tag == 'link' and n.attrs.get('rel', '').lower() == 'canonical':
            has_canonical = True
            if 'href' in n.aspan:
                edits.append(n.aspan['href'] + (esc_attr(cfg['site_url'] + loc_url(cfg, loc, page)),))
            continue
        if n.tag == 'meta' and n.attrs.get('property') == 'og:url' and 'content' in n.aspan:
            edits.append(n.aspan['content'] + (esc_attr(cfg['site_url'] + loc_url(cfg, loc, page)),))
            continue
        if n.tag == 'meta' and n.attrs.get('property') == 'og:locale' and 'content' in n.aspan:
            edits.append(n.aspan['content'] + (loc['lang'].replace('-', '_'),))
            continue
        if n.tag == 'a' and n.attrs.get('hreflang') and 'href' in n.aspan:
            target = next((c for c in cfg['locales'].values() if n.attrs['hreflang'].lower() in (c['key'].lower(), c['lang'].lower())), None)
            if target:
                edits.append(n.aspan['href'] + (esc_attr(loc_url(cfg, target, page)),))
            continue
        if is_source and cfg['base_path'] == '/':
            continue
        for a in URL_ATTRS:
            if a not in n.aspan:
                continue
            kind, path, tail = resolve(html.unescape(n.attrs[a]), page, cfg, localized)
            if kind == 'page' and not is_source:
                edits.append(n.aspan[a] + (esc_attr(loc_url(cfg, loc, path) + tail),))
            elif kind == 'asset' and not is_source:
                edits.append(n.aspan[a] + (esc_attr(cfg['base_path'] + path + tail),))
    out = U.apply_edits(out, edits)

    head = []
    if not has_canonical:
        head.append('<link rel="canonical" href="%s">' % esc_attr(cfg['site_url'] + loc_url(cfg, loc, page)))
    if loc['published'] and indexable and len(published) > 1:
        for k in published:
            c = cfg['locales'][k]
            head.append('<link rel="alternate" hreflang="%s" href="%s">' % (c['lang'], esc_attr(cfg['site_url'] + loc_url(cfg, c, page))))
        head.append('<link rel="alternate" hreflang="x-default" href="%s">' % esc_attr(
            cfg['site_url'] + loc_url(cfg, cfg['locales'][cfg['source']], page)))
    if not loc['published'] and not re.search(r'<meta[^>]+name=["\']robots["\']', out, re.I):
        head.append('<meta name="robots" content="noindex">')
    if strings is not None:
        blob = json.dumps(strings, ensure_ascii=False, sort_keys=True, separators=(',', ':')).replace('</', '<\\/')
        head.append('<script>window.L10N_STRINGS=%s;</script>' % blob)

    if not is_source:
        for k in sorted(loc['values'], key=len, reverse=True):
            v = loc['values'][k]
            parts = re.split(r'(<script\b.*?</script>|<style\b.*?</style>)', out, flags=re.S | re.I)
            out = ''.join(p if i % 2 else value_regex(k).sub(lambda m: v, p) for i, p in enumerate(parts))
        lay = loc['layout']
        for pat in lay.get('remove', []):
            out = re.sub(pat, '', out, flags=re.S)
        for pat, repl in lay.get('replace', []):
            out = re.sub(pat, repl, out, flags=re.S)
        if lay.get('css'):
            head.append('<style data-l10n-layout="%s">%s</style>' % (key, lay['css']))
    if head:
        block = '\n'.join(head) + '\n'
        if HEAD_MARK in out:
            out = out.replace(HEAD_MARK, block, 1)
        elif re.search(r'</head\s*>', out, re.I):
            out = re.sub(r'</head\s*>', lambda m: block + m.group(0), out, count=1, flags=re.I)
    if strip:
        out = re.sub(r'<[A-Za-z][^<>]*>', lambda m: re.sub(r'\sdata-l10n-[\w-]+(?:="[^"]*")?', '', m.group(0)), out)
    out = re.sub(r'\n[ \t]*\n[ \t]*\n+', '\n\n', out)
    return out


def main():
    ap = argparse.ArgumentParser(description='Build the locales of a static HTML site.')
    ap.add_argument('--src', required=True)
    ap.add_argument('--config', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--locale', action='append', default=[])
    ap.add_argument('--l10n')
    ap.add_argument('--sitemap', action='store_true')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--strip-markers', action='store_true')
    ap.add_argument('--report')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()

    cfg = U.load_config(a.config)
    cfg['base_path'] = '/' + cfg.get('base_path', '/').strip('/') + ('/' if cfg.get('base_path', '/').strip('/') else '')
    cfg['base_path'] = cfg['base_path'].replace('//', '/')
    l10n = a.l10n or os.path.dirname(os.path.abspath(a.config))
    for k in a.locale:
        if k not in cfg['locales']:
            cfg['locales'][k] = U.locale_defaults(cfg, k, {'published': False, 'pseudo': True})
    cfg['order'] = list(cfg['locales'])
    src_key = cfg['source']
    targets = a.locale or [k for k in cfg['order'] if cfg['locales'][k]['published']]
    if src_key not in targets:
        targets = [src_key] + targets
    paths = [cfg['locales'][k]['path'] for k in cfg['order']]
    if len(set(paths)) != len(paths):
        sys.exit('Two locales share a path prefix: %s' % paths)

    dnt = U.dnt_regex(cfg['dnt'])
    pages = U.list_pages(a.src, cfg)
    localized = set(pages) | set(cfg['strings'])
    sources = {}
    for p in pages:
        with open(os.path.join(a.src, p), encoding='utf-8') as f:
            sources[p] = f.read()
    indexable = {p: not re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', s, re.I) for p, s in sources.items()}
    string_files = U.read_strings(a.src, cfg)

    src_abs, out_abs = os.path.abspath(a.src), os.path.abspath(a.out)
    if not a.check and src_abs != out_abs:
        skip = {os.path.abspath(l10n), out_abs}
        for base, dirs, files in os.walk(src_abs):
            dirs[:] = [d for d in dirs if os.path.join(base, d) not in skip and not d.startswith('.')]
            for n in files:
                if n.startswith('.'):
                    continue
                dst = os.path.join(out_abs, os.path.relpath(os.path.join(base, n), src_abs))
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(base, n), dst)

    reports, failed = [], False
    for key in targets:
        loc = cfg['locales'][key]
        is_source = key == src_key
        kit, dup = ({}, []) if is_source else U.read_kit(os.path.join(l10n, key))
        rep = Report()
        if dup:
            rep.errors.append('duplicate ids in the kit: ' + ', '.join(sorted(set(dup))[:10]))
        if not is_source and not kit:
            rep.errors.append('no kit files in %s' % os.path.join(l10n, key))
        # script strings
        strings, per_file = {}, {}
        for rel, group, src_strings in string_files:
            mine = {}
            for u in U.string_units(src_strings, group, dnt, rel):
                rep.expected.add(u.id)
                t = kit.get(u.id)
                if is_source:
                    mine[u.id] = u.source
                    rep.applied.add(u.id)
                elif not t or t['state'] == 'new':
                    mine[u.id] = u.source
                    rep.missing.add(u.id)
                else:
                    if t['hash'] and t['hash'] != u.hash:
                        rep.stale.add(u.id)
                    mine[u.id] = U.from_kit_plain(t['html'], u.source)
                    rep.applied.add(u.id)
            for i, t in kit.items():       # extra plural forms a language needs
                for suf in U.PLURAL_SUFFIXES:
                    if i.endswith(suf) and i not in mine and any(i[:-len(suf)] + s in mine for s in U.PLURAL_SUFFIXES):
                        mine[i] = U.from_kit_plain(t['html'])
                        rep.expected.add(i)
                        rep.applied.add(i)
            per_file[rel] = mine
            strings.update(mine)
        built = {}
        for p in pages:
            body = translate_page(sources[p], p, kit, cfg, dnt, rep, is_source)
            built[p] = finish_page(body, p, key, loc, cfg, localized, strings if string_files else None, indexable[p], a.strip_markers)
        rep.unused = sorted(i for i in kit if i not in rep.expected)
        if not a.check:
            root = os.path.join(out_abs, loc['path']) if loc['path'] else out_abs
            for p, text in built.items():
                dst = os.path.join(root, p)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, 'w', encoding='utf-8', newline='\n') as f:
                    f.write(text)
            for rel, mine in per_file.items():
                dst = os.path.join(root, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, 'w', encoding='utf-8', newline='\n') as f:
                    json.dump(mine, f, ensure_ascii=False, indent=1)
        r = rep.as_dict(key, loc)
        reports.append(r)
        bad = r['missing'] or r['stale'] or r['errors']
        failed = failed or bool(bad and not is_source)
        print('build %-10s lang %-7s dir %s  /%s  pages %d  units %d  applied %d  missing %d  stale %d  errors %d  unused %d' % (
            key, loc['lang'], loc['dir'], loc['path'], len(pages), r['units_in_source'], r['units_applied'],
            len(r['missing']), len(r['stale']), len(r['errors']), len(r['unused'])))
        for label, k in (('MISSING', 'missing'), ('STALE', 'stale'), ('ERROR', 'errors'), ('UNUSED', 'unused')):
            for x in r[k][:15]:
                print('    %s  %s' % (label, x))
            if len(r[k]) > 15:
                print('    %s  ... and %d more' % (label, len(r[k]) - 15))

    if a.sitemap and not a.check:
        published = [k for k in cfg['order'] if cfg['locales'][k]['published']]
        rows = ['<?xml version="1.0" encoding="UTF-8"?>',
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
        for p in pages:
            if not indexable[p]:
                continue
            for k in published:
                rows.append('  <url>')
                rows.append('    <loc>%s</loc>' % html.escape(cfg['site_url'] + loc_url(cfg, cfg['locales'][k], p)))
                if len(published) > 1:
                    for k2 in published:
                        c = cfg['locales'][k2]
                        rows.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (c['lang'], html.escape(cfg['site_url'] + loc_url(cfg, c, p))))
                    rows.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % html.escape(
                        cfg['site_url'] + loc_url(cfg, cfg['locales'][src_key], p)))
                rows.append('  </url>')
        rows.append('</urlset>')
        with open(os.path.join(out_abs, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(rows) + '\n')
        print('sitemap: %s (%d locales, %d pages each)' % (os.path.join(a.out, 'sitemap.xml'), len(published), sum(indexable.values())))
    if a.report:
        with open(a.report, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(reports, f, ensure_ascii=False, indent=1)
    return 1 if (failed and a.strict) else 0


if __name__ == '__main__':
    sys.exit(main())
