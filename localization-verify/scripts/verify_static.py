#!/usr/bin/env python3
"""Static checks that a localized site is complete and safe to publish.

Usage:
  python3 verify_static.py --config LOCALES_JSON --site BUILT_SITE_DIR
                           [--locale KEY ...] [--l10n DIR] [--src SOURCE_DIR]
                           [--forbid TEXT ...] [--allow-same FILE] [--min-words 3]
                           [--allow-stale] [--json FILE]

  --config      locale config: {"site_url": "...", "source": "en", "dnt": [...],
                "locales": {"en": {"lang": "en", "dir": "ltr", "path": ""},
                            "ar": {"lang": "ar", "dir": "rtl", "path": "ar", "forbidden": [...]}}}
  --site        folder of the built site: source locale at its root (or its path),
                each other locale under its path prefix
  --locale      check only these locales, default: every non-source locale with "published": true
  --l10n        folder with one kit folder per locale (kit checks are skipped when there is none),
                default: the config folder
  --src         source folder the site was built from. Adds a freshness check (built page
                older than its source page or than the translated kit)
  --forbid      text that must not appear in any locale (repeatable). Per-locale lists go in
                "forbidden" of the locale entry
  --allow-same  text file, one entry per line: unit ids or exact texts that may stay in the
                source language (for example a slogan that is not translated)
  --min-words   shortest text, in words, that counts as left-over source text. Default 3
  --allow-stale report translations of changed source text as a warning, not a failure
  --json        write the full result as JSON

Kit checks (when kit folders exist): every id translated, nothing stale, placeholders,
protected spans and inline graphic markers intact, nothing empty, nothing identical to source.
Site checks: page exists, lang and dir, canonical, hreflang set, links stay inside the locale,
no broken internal links, no source text left in visible content or text attributes,
do-not-translate terms still present, placeholders still present, forbidden text absent,
no kit markup leaked, sitemap lists the locale pages.
Exit code 0 only when no check fails. Standard library only. Reads files, sends nothing.
"""
import argparse
import html
import json
import os
import posixpath
import re
import sys
from html.parser import HTMLParser

RTL_LANGS = {'ar', 'he', 'fa', 'ur', 'ps', 'yi', 'dv', 'sd', 'ug', 'ckb'}
PLACEHOLDER = re.compile(r'\{\{[^{}<>]+\}\}|\$\{[^{}<>]+\}|\{[A-Za-z_][\w.]*\}|%\([A-Za-z_]\w*\)[sdif]|%(?:\d+\$)?[sdif@]')
NOISE = re.compile(r'https?://\S+|[\w.+-]+@[\w-]+(?:\.[\w-]+)+')
TEXT_ATTRS = ('alt', 'title', 'placeholder', 'aria-label', 'aria-description')
META_TEXT = ('description', 'og:title', 'og:description', 'twitter:title', 'twitter:description')
WS = re.compile(r'\s+')
TAGS = re.compile(r'<[^>]+>')
DNT_SPAN = re.compile(r'<span\b(?=[^>]*\bclass="[^"]*\bl10n-dnt\b)[^>]*>(.*?)</span>', re.S)
PH = re.compile(r'<i\b(?=[^>]*\bdata-ph="(\d+)")[^>]*>\s*</i>', re.S)
PLURAL = ('.zero', '.one', '.two', '.few', '.many', '.other')
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


def plain(fragment):
    return WS.sub(' ', html.unescape(TAGS.sub(' ', fragment))).strip()


def weight(text, dnt):
    """How many translatable words a text has, after protected terms, placeholders and addresses are removed."""
    t = PLACEHOLDER.sub(' ', NOISE.sub(' ', text))
    for term in dnt:
        t = t.replace(term, ' ')
    cjk = len(re.findall(r'[\u3040-\u30ff\u3400-\u9fff]', t))
    return len(re.findall(r'[^\W\d_]{2,}', re.sub(r'[\u3040-\u30ff\u3400-\u9fff]', ' ', t))) + cjk // 2


# ---------------------------------------------------------------- config

def load_config(path):
    with open(path, encoding='utf-8') as f:
        cfg = json.load(f)
    cfg['site_url'] = cfg.get('site_url', 'https://www.example.com').rstrip('/')
    cfg.setdefault('source', 'en')
    cfg.setdefault('dnt', [])
    cfg.setdefault('forbidden', [])
    cfg.setdefault('exclude', [])
    bp = cfg.get('base_path', '/').strip('/')
    cfg['base_path'] = '/' + bp + ('/' if bp else '')
    cfg.setdefault('locales', {}).setdefault(cfg['source'], {})
    for key, c in cfg['locales'].items():
        c.setdefault('lang', key.replace('_', '-'))
        c.setdefault('dir', 'rtl' if c['lang'].split('-')[0].lower() in RTL_LANGS else 'ltr')
        c.setdefault('path', '' if key == cfg['source'] else key.lower().replace('_', '-'))
        c['path'] = c['path'].strip('/')
        c.setdefault('published', key == cfg['source'])
        c.setdefault('forbidden', [])
        c['key'] = key
    return cfg


def page_url(page):
    return re.sub(r'(^|/)index\.html?$', r'\1', page)


def loc_url(cfg, loc, page):
    return cfg['base_path'] + (loc['path'] + '/' if loc['path'] else '') + page_url(page)


# ---------------------------------------------------------------- kit files

class KitReader(HTMLParser):
    """Units of a kit file: {id: {'html', 'hash', 'state', 'type'}}. Works after a tool has re-wrapped the file."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.units, self.cur, self.depth = text, {}, None, 0
        self.lines = [0]
        for m in re.finditer('\n', text):
            self.lines.append(m.end())
        self.feed(text)

    def off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.cur is None:
            if tag == 'div' and 'u' in (a.get('class') or '').split() and a.get('data-l10n-id'):
                self.cur = {'id': a['data-l10n-id'], 'hash': a.get('data-l10n-hash') or '', 'state': a.get('data-l10n-state') or '',
                            'type': a.get('data-l10n-type') or '', 'start': self.off() + len(self.get_starttag_text())}
                self.depth = 1
        elif tag == 'div':
            self.depth += 1

    def handle_endtag(self, tag):
        if self.cur is not None and tag == 'div':
            self.depth -= 1
            if self.depth == 0:
                c = self.cur
                c['html'] = self.text[c.pop('start'):self.off()].strip()
                self.units[c.pop('id')] = c
                self.cur = None


def read_kit(folder):
    out = {}
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if name.endswith('.html'):
            with open(os.path.join(folder, name), encoding='utf-8') as f:
                out.update(KitReader(f.read()).units)
    return out


# ---------------------------------------------------------------- built pages

class Page(HTMLParser):
    """What the checks need from a built page."""

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.html_attrs, self.links, self.canonical, self.alternates = {}, [], None, {}
        self.robots, self.texts, self.attr_texts, self.stack, self.buf = '', [], [], [], []
        self.raw = text
        self.feed(text)
        self.close()
        self.flush()

    def hidden(self):
        return any(h for _t, h in self.stack)

    def flush(self):
        t = WS.sub(' ', ''.join(self.buf)).strip()
        self.buf = []
        if t:
            self.texts.append(t)

    def handle_starttag(self, tag, attrs):
        a = {k: (v or '') for k, v in attrs}
        if tag == 'html':
            self.html_attrs = a
        if tag == 'link':
            rel = a.get('rel', '').lower()
            if rel == 'canonical':
                self.canonical = a.get('href', '')
            elif rel == 'alternate' and a.get('hreflang'):
                self.alternates[a['hreflang']] = a.get('href', '')
        if tag == 'meta':
            if a.get('name', '').lower() == 'robots':
                self.robots = a.get('content', '').lower()
            if (a.get('name') or a.get('property') or '') in META_TEXT and a.get('content'):
                self.attr_texts.append(WS.sub(' ', a['content']).strip())
        for name in ('href', 'src', 'action', 'poster'):
            if name in a and tag != 'link' or (tag == 'link' and name == 'href' and a.get('rel', '').lower() in ('stylesheet', 'icon', 'manifest')):
                if a.get(name):
                    self.links.append((tag, name, a[name], bool(a.get('hreflang'))))
        no = a.get('translate', '').lower() == 'no' or 'notranslate' in a.get('class', '').split()
        if not self.hidden() and not no:
            for name in TEXT_ATTRS:
                if a.get(name):
                    self.attr_texts.append(WS.sub(' ', a[name]).strip())
            if tag == 'input' and a.get('type', '').lower() in ('submit', 'button', 'reset') and a.get('value'):
                self.attr_texts.append(WS.sub(' ', a['value']).strip())
        self.flush()
        if tag not in VOID:
            self.stack.append((tag, no or tag in ('script', 'style', 'template', 'code', 'pre', 'kbd', 'samp', 'var')))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack:
            self.stack.pop()

    def handle_endtag(self, tag):
        self.flush()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not self.hidden():
            self.buf.append(data)

    @property
    def visible(self):
        return ' '.join(self.texts + self.attr_texts)


def find_pages(site, cfg):
    """Pages of the source locale inside the built site, relative to the source locale root."""
    src = cfg['locales'][cfg['source']]
    root = os.path.join(site, src['path']) if src['path'] else site
    if cfg.get('pages'):
        return root, list(cfg['pages'])
    prefixes = tuple(c['path'] + '/' for c in cfg['locales'].values() if c['path'] and c['path'] != src['path'])
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if not d.startswith(('.', '_')) and d != 'node_modules')
        for n in sorted(files):
            if n.lower().endswith(('.html', '.htm')):
                rel = os.path.relpath(os.path.join(base, n), root).replace(os.sep, '/')
                if rel.startswith(prefixes) or any(re.search(x, rel) for x in cfg['exclude']):
                    continue
                # a page that declares another language belongs to a locale folder the config does not list
                with open(os.path.join(base, n), encoding='utf-8', errors='replace') as f:
                    m = re.search(r'<html\b[^>]*\blang\s*=\s*["\']?([\w-]+)', f.read(4000), re.I)
                if m and m.group(1).split('-')[0].lower() != src['lang'].split('-')[0].lower():
                    continue
                out.append(rel)
    return root, out


def site_file(site, cfg, url_path):
    """The file a root-relative URL path points at inside the built site, or None."""
    bp = cfg['base_path']
    p = url_path[len(bp):] if url_path.startswith(bp) else url_path.lstrip('/')
    for c in (p, posixpath.join(p, 'index.html'), p + '.html'):
        f = os.path.join(site, c)
        if c and os.path.isfile(f):
            return c
    if p == '' and os.path.isfile(os.path.join(site, 'index.html')):
        return 'index.html'
    return None


def internal_path(url, page_path, cfg):
    """Root-relative path of an internal link, or None for an outside or special link."""
    u = url.strip()
    if u.startswith(cfg['site_url'] + '/') or u == cfg['site_url']:
        u = u[len(cfg['site_url']):] or '/'
    if not u or u.startswith(('#', '//', '?')) or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', u):
        return None
    u = re.match(r'[^?#]*', u).group(0)
    if u.startswith('/'):
        return u
    base = posixpath.dirname(cfg['base_path'] + page_path)
    p = posixpath.normpath(posixpath.join(base, u))
    return p + ('/' if u.endswith('/') and not p.endswith('/') else '')


# ---------------------------------------------------------------- run

class Result:
    def __init__(self):
        self.rows = []

    def add(self, locale, check, problems, warn=False, note=''):
        status = 'PASS' if not problems else ('WARN' if warn else 'FAIL')
        self.rows.append({'locale': locale, 'check': check, 'status': status, 'problems': problems, 'note': note})
        print('%s  %-4s %s%s' % (status, locale, check, ('  (' + note + ')') if note else ''))
        for p in problems[:12]:
            print('        ' + p)
        if len(problems) > 12:
            print('        ... and %d more' % (len(problems) - 12))


def check_kit(res, key, source, target, cfg, allow, min_words, allow_stale):
    missing = [i for i in source if i not in target or target[i]['state'] == 'new']
    res.add(key, 'kit: every unit is translated', missing, note='%d of %d units' % (len(source) - len(missing), len(source)))
    stale = [i for i in source if i in target and target[i]['state'] != 'new' and target[i]['hash'] and target[i]['hash'] != source[i]['hash']]
    res.add(key, 'kit: no translation of a source text that changed since', stale, warn=allow_stale)
    def extra_plural(i):
        return any(i.endswith(s1) and i[:-len(s1)] + s2 in source for s1 in PLURAL for s2 in PLURAL)
    res.add(key, 'kit: no ids that the source no longer has', sorted(i for i in set(target) - set(source) if not extra_plural(i)), warn=True)
    ph, dnt, gfx, empty, same, tags = [], [], [], [], [], []
    for i, s in source.items():
        t = target.get(i)
        if not t or t['state'] == 'new':
            continue
        sp, tp = plain(s['html']), plain(t['html'])
        if not tp:
            empty.append(i)
            continue
        plural = s['type'] == 'js' and i.endswith(PLURAL)   # a plural form may leave a placeholder out

        def differ(a, b):
            return any(x not in a for x in b) if plural else a != b
        a, b = sorted(PLACEHOLDER.findall(sp)), sorted(PLACEHOLDER.findall(tp))
        if differ(a, b):
            ph.append('%s: source %s, translation %s' % (i, a, b))
        a, b = sorted(plain(x) for x in DNT_SPAN.findall(s['html'])), sorted(plain(x) for x in DNT_SPAN.findall(t['html']))
        if differ(a, b):
            dnt.append('%s: source %s, translation %s' % (i, a, b))
        if sorted(PH.findall(s['html'])) != sorted(PH.findall(t['html'])):
            gfx.append(i)
        if re.search(r'<\s*(script|iframe|object|embed)\b', t['html'], re.I):
            tags.append(i)
        if sp == tp and weight(plain(DNT_SPAN.sub(' ', s['html'])), cfg['dnt']) >= min_words \
                and i not in allow and sp not in allow:
            same.append('%s: %s' % (i, sp[:70]))
    res.add(key, 'kit: no empty translation', empty)
    res.add(key, 'kit: placeholders intact', ph)
    res.add(key, 'kit: do-not-translate spans intact', dnt)
    res.add(key, 'kit: inline graphic markers intact', gfx)
    res.add(key, 'kit: no script or frame tags in translations', tags)
    res.add(key, 'kit: no unit identical to the source text', same)


def check_site(res, key, cfg, site, pages, src_pages, a, allow, kit_dir):
    loc = cfg['locales'][key]
    src_loc = cfg['locales'][cfg['source']]
    root = os.path.join(site, loc['path']) if loc['path'] else site
    published = [k for k, c in cfg['locales'].items() if c['published']]
    literal_dnt = [t for t in cfg['dnt'] if not t.startswith('re:')]
    forbidden = [t for t in a.forbid + cfg['forbidden'] + loc['forbidden'] if t]
    p = {k: [] for k in ('exists', 'lang', 'canonical', 'hreflang', 'inside', 'broken', 'source', 'dnt', 'dntw', 'ph',
                         'forbidden', 'leak', 'fresh', 'robots')}
    locale_pages = {}
    for page in pages:
        f = os.path.join(root, page)
        if not os.path.isfile(f):
            p['exists'].append(page)
            continue
        with open(f, encoding='utf-8') as fh:
            pg = Page(fh.read())
        locale_pages[page] = pg
        sp = src_pages[page]
        here = (loc['path'] + '/' if loc['path'] else '') + page
        if pg.html_attrs.get('lang') != loc['lang'] or pg.html_attrs.get('dir', 'ltr') != loc['dir']:
            p['lang'].append('%s: lang=%r dir=%r, expected %s %s' % (here, pg.html_attrs.get('lang'), pg.html_attrs.get('dir'), loc['lang'], loc['dir']))
        want = cfg['site_url'] + loc_url(cfg, loc, page)
        if pg.canonical != want:
            p['canonical'].append('%s: canonical %r, expected %s' % (here, pg.canonical, want))
        indexable = 'noindex' not in sp.robots
        if loc['published'] and indexable and len(published) > 1:
            exp = {cfg['locales'][k]['lang']: cfg['site_url'] + loc_url(cfg, cfg['locales'][k], page) for k in published}
            exp['x-default'] = cfg['site_url'] + loc_url(cfg, src_loc, page)
            if pg.alternates != exp:
                diff = sorted(set(exp.items()) ^ set(pg.alternates.items()))
                p['hreflang'].append('%s: %s' % (here, ', '.join('%s=%s' % d for d in diff[:4])))
            if sp.alternates != exp:
                p['hreflang'].append('%s (source page): hreflang set differs from the locale page, the set must be the same on every version' % page)
        elif not loc['published']:
            if 'noindex' not in pg.robots:
                p['robots'].append('%s: locale is not published but the page has no noindex' % here)
            if pg.alternates:
                p['hreflang'].append('%s: unpublished locale must not carry hreflang links' % here)
        # links
        prefix = cfg['base_path'] + (loc['path'] + '/' if loc['path'] else '')
        for tag, name, url, is_lang_link in pg.links:
            path = internal_path(url, here, cfg)
            if path is None:
                continue
            target = site_file(site, cfg, path)
            if target is None:
                p['broken'].append('%s: <%s %s="%s">' % (here, tag, name, url))
                continue
            if tag in ('a', 'form', 'area') and not is_lang_link and loc['path'] and not path.startswith(prefix):
                rel = path[len(cfg['base_path']):]
                if site_file(site, cfg, prefix + rel):
                    p['inside'].append('%s: <%s %s="%s"> leaves the locale, %s%s exists' % (here, tag, name, url, prefix, rel))
        # left-over source text
        mine = set(pg.texts) | set(pg.attr_texts)
        for t in list(dict.fromkeys(sp.texts + sp.attr_texts)):
            if t in mine and weight(t, literal_dnt) >= a.min_words and t not in allow:
                p['source'].append('%s: %s' % (here, t[:90]))
        # protected terms and placeholders
        sv, lv = sp.visible, pg.visible
        for term in literal_dnt:
            n, m = sv.count(term), lv.count(term)
            if n and not m:
                p['dnt'].append('%s: "%s" is on the source page %d times, on this page 0' % (here, term, n))
            elif m < n:
                p['dntw'].append('%s: "%s" %d times on the source page, %d here' % (here, term, n, m))
        gone = sorted(set(PLACEHOLDER.findall(sv)) - set(PLACEHOLDER.findall(lv)))
        if gone:
            p['ph'].append('%s: %s' % (here, ' '.join(gone)))
        low = lv.lower()
        for term in forbidden:
            if term.lower() in low:
                p['forbidden'].append('%s: "%s"' % (here, term))
        if re.search(r'class="[^"]*\bl10n-(?:dnt|ph)\b|data-l10n-state=', pg.raw):
            p['leak'].append(here)
        if a.src:
            s = os.path.join(a.src, page)
            newest_kit = max([os.path.getmtime(os.path.join(kit_dir, n)) for n in os.listdir(kit_dir) if n.endswith('.html')] or [0]) if os.path.isdir(kit_dir) else 0
            if os.path.isfile(s) and os.path.getmtime(s) > os.path.getmtime(f) + 1:
                p['fresh'].append('%s: source page is newer than the built page, build again' % here)
            elif newest_kit > os.path.getmtime(f) + 1:
                p['fresh'].append('%s: the translated kit is newer than the built page, build again' % here)
    p = {k: list(dict.fromkeys(v)) for k, v in p.items()}
    n = len(pages)
    res.add(key, 'site: every page exists in the locale', p['exists'], note='%d pages' % n)
    res.add(key, 'site: lang and dir on <html>', p['lang'])
    res.add(key, 'site: canonical points at the page itself', p['canonical'])
    res.add(key, 'site: hreflang set is complete and the same on every version', p['hreflang'])
    if not loc['published']:
        res.add(key, 'site: unpublished locale is noindex', p['robots'])
    res.add(key, 'site: links stay inside the locale', p['inside'])
    res.add(key, 'site: no broken internal links', p['broken'])
    res.add(key, 'site: no source-language text left in visible content', p['source'])
    res.add(key, 'site: do-not-translate terms still present', p['dnt'])
    if p['dntw']:
        res.add(key, 'site: do-not-translate terms appear as often as on the source page', p['dntw'], warn=True)
    res.add(key, 'site: placeholders still present', p['ph'])
    res.add(key, 'site: forbidden text absent', p['forbidden'], note='%d terms' % len(forbidden))
    res.add(key, 'site: no kit markup left in the pages', p['leak'])
    if a.src:
        res.add(key, 'site: built pages are newer than source and kit', p['fresh'])
    sm = os.path.join(site, 'sitemap.xml')
    if loc['published'] and os.path.isfile(sm):
        with open(sm, encoding='utf-8') as fh:
            locs = set(re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', fh.read()))
        gone = [cfg['site_url'] + loc_url(cfg, loc, pg) for pg in pages
                if 'noindex' not in src_pages[pg].robots and html.escape(cfg['site_url'] + loc_url(cfg, loc, pg)) not in locs
                and cfg['site_url'] + loc_url(cfg, loc, pg) not in locs]
        res.add(key, 'site: sitemap lists the locale pages', gone)


def main():
    ap = argparse.ArgumentParser(description='Static checks of a localized site.')
    ap.add_argument('--config', required=True)
    ap.add_argument('--site', required=True)
    ap.add_argument('--locale', action='append', default=[])
    ap.add_argument('--l10n')
    ap.add_argument('--src')
    ap.add_argument('--forbid', action='append', default=[])
    ap.add_argument('--allow-same')
    ap.add_argument('--min-words', type=int, default=3)
    ap.add_argument('--allow-stale', action='store_true')
    ap.add_argument('--json')
    a = ap.parse_args()

    cfg = load_config(a.config)
    l10n = a.l10n or os.path.dirname(os.path.abspath(a.config))
    for k in a.locale:
        if k not in cfg['locales']:      # a pseudo or preview locale that the config does not list
            lang = k.replace('_', '-')
            cfg['locales'][k] = {'lang': lang, 'dir': 'rtl' if lang.split('-')[0].lower() in RTL_LANGS or lang == 'qpr' else 'ltr',
                                 'path': k.lower().replace('_', '-'), 'published': False, 'forbidden': [], 'key': k}
    targets = a.locale or [k for k, c in cfg['locales'].items() if c['published'] and k != cfg['source']]
    if not targets:
        sys.exit('No locale to check. Publish one in the config or name it with --locale.')
    allow = set()
    if a.allow_same:
        with open(a.allow_same, encoding='utf-8') as f:
            allow = set(WS.sub(' ', x).strip() for x in f if x.strip() and not x.startswith('#'))

    src_root, pages = find_pages(a.site, cfg)
    if not pages:
        sys.exit('No source pages found in %s.' % src_root)
    src_pages = {}
    for page in pages:
        with open(os.path.join(src_root, page), encoding='utf-8') as f:
            src_pages[page] = Page(f.read())
    source_kit = read_kit(os.path.join(l10n, cfg['source']))
    res = Result()
    print('Checking %d pages, locales: %s' % (len(pages), ', '.join(targets)))
    for key in targets:
        kit_dir = os.path.join(l10n, key)
        if source_kit and os.path.isdir(kit_dir):
            check_kit(res, key, source_kit, read_kit(kit_dir), cfg, allow, a.min_words, a.allow_stale)
        else:
            print('SKIP  %-4s kit checks (no kit folder for the source or for this locale in %s)' % (key, l10n))
        check_site(res, key, cfg, a.site, pages, src_pages, a, allow, kit_dir)
    fails = [r for r in res.rows if r['status'] == 'FAIL']
    warns = [r for r in res.rows if r['status'] == 'WARN']
    print()
    print('RESULT: %d checks, %d failed, %d warnings' % (len(res.rows), len(fails), len(warns)))
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(res.rows, f, ensure_ascii=False, indent=1)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
