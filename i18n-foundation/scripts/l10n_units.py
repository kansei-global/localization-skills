#!/usr/bin/env python3
"""Shared unit extractor for localization-ready static HTML sites.

Python 3 standard library only. Import it from a script in the same folder:

    import l10n_units as U

The same extractor runs when a translation kit is exported and when a locale is
built, so a unit id always points at the same place in the source page.

Unit convention (short form)
  A unit is one translatable piece with a stable id:
    text   the inner HTML of the lowest element that has its own text
    attr   one translatable attribute value (alt, title, placeholder, aria-label,
           meta description and similar)
    js     one string of a flat JSON strings file used by scripts
  Id      explicit: data-l10n-id="hero.title" on the source element (survives
          wording changes), attribute units of that element get "hero.title@alt".
          derived: <group>.<kind>.<first-words>.<hash4> (changes when the text
          changes, so the old id becomes an orphan and the new one is untranslated).
  Group   the page key, or the page key plus data-l10n-group of an ancestor, or
          the bare group name when it starts with "shared" (same id on all pages).
  Hash    data-l10n-hash, 8 hex characters of the source text in kit form.
  Kit     <div class="u" data-l10n-id=".." data-l10n-type=".." data-l10n-hash=".."
          data-l10n-note="..">source or translated content</div>
  Never translated inside a unit:
          <span class="l10n-dnt" translate="no">..</span> and
          <i class="l10n-ph" data-ph="1" translate="no"></i> (an inline graphic).
"""
import hashlib
import html
import json
import os
import re

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
RAWTEXT = {'script', 'style'}
SKIP_TAGS = {'script', 'style', 'template', 'code', 'pre', 'kbd', 'samp', 'var'}
BLOCK = {'address', 'article', 'aside', 'blockquote', 'div', 'dl', 'fieldset', 'figure', 'footer', 'form',
         'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'main', 'nav', 'ol', 'p', 'section', 'table', 'ul'}
AUTOCLOSE = {'p': {'p'}, 'li': {'li'}, 'option': {'option'}, 'dt': {'dt', 'dd'}, 'dd': {'dt', 'dd'},
             'tr': {'tr', 'td', 'th'}, 'td': {'td', 'th'}, 'th': {'td', 'th'}}
TEXT_ATTRS = ['alt', 'title', 'placeholder', 'aria-label', 'aria-description', 'aria-placeholder', 'label']
META_NAMES = ['description', 'og:title', 'og:description', 'og:image:alt', 'og:site_name',
              'twitter:title', 'twitter:description', 'twitter:image:alt']
RTL_LANGS = {'ar', 'he', 'fa', 'ur', 'ps', 'yi', 'dv', 'sd', 'ug', 'ckb'}
PLURAL_SUFFIXES = ('.zero', '.one', '.two', '.few', '.many', '.other')

TAG_NOTES = {
    'title': 'Browser tab and search result title, about 60 characters',
    'h1': 'Main heading', 'h2': 'Heading', 'h3': 'Sub heading', 'h4': 'Sub heading', 'p': 'Paragraph',
    'li': 'List item', 'a': 'Link', 'button': 'Button label, keep it short', 'label': 'Form label',
    'option': 'Dropdown option', 'small': 'Small print', 'span': 'Short text', 'legend': 'Form group title',
    'summary': 'Expandable title', 'dt': 'Term', 'dd': 'Description', 'th': 'Table heading', 'td': 'Table cell',
    'figcaption': 'Caption', 'text': 'Label inside a graphic, keep it short', 'blockquote': 'Quotation',
}
ATTR_NOTES = {
    'alt': 'Image description for screen readers', 'title': 'Tooltip',
    'placeholder': 'Example text inside an empty field', 'aria-label': 'Screen reader label, not visible',
    'aria-description': 'Screen reader description, not visible', 'label': 'Group label', 'value': 'Button label',
    'meta-description': 'Search result description, about 155 characters',
    'meta-og-title': 'Title shown when the page is shared', 'meta-og-description': 'Description shown when the page is shared',
    'meta-twitter-title': 'Title shown when the page is shared',
    'meta-twitter-description': 'Description shown when the page is shared',
}

TOKEN = re.compile(
    r'<!--.*?-->|<![A-Za-z][^>]*>|'
    r'<(/?)([A-Za-z][\w:-]*)((?:\s+[^\s=<>/]+(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s"\'<>]+))?)*)\s*(/?)>', re.S)
ATTR = re.compile(r'([^\s=<>/]+)(?:(\s*=\s*)(?:"([^"]*)"|\'([^\']*)\'|([^\s"\'<>]+)))?', re.S)
COMMENT = re.compile(r'<!--.*?-->', re.S)
TAGS = re.compile(r'<[^>]+>')
WS = re.compile(r'\s+')
LETTER = re.compile(r'[^\W\d_]')
INLINE_RAW = re.compile(r'<(svg|script|style|math)\b.*?</\1\s*>', re.S | re.I)

DNT_OPEN = '<span class="l10n-dnt" translate="no">'
DNT_CLOSE = '</span>'
DNT_SPAN = re.compile(r'<span\b(?=[^>]*\bclass="[^"]*\bl10n-dnt\b)[^>]*>(.*?)</span>', re.S)
PH_TAG = '<i class="l10n-ph" data-ph="%d" translate="no"></i>'
PH = re.compile(r'<i\b(?=[^>]*\bdata-ph="(\d+)")[^>]*>\s*</i>', re.S)

# Patterns that are never translated, whatever the project.
PLACEHOLDER = (
    r'\{\{[^{}<>]+\}\}'                 # {{mergeField}}
    r'|\$\{[^{}<>]+\}'                  # ${name}
    r'|\{[A-Za-z_][\w.]*\}'             # {name}
    r'|%\([A-Za-z_]\w*\)[sdif]'         # %(name)s
    r'|%(?:\d+\$)?[sdif@]'              # %s %d %1$s
)
BUILTIN_DNT = (
    PLACEHOLDER +
    r'|https?://[^\s<>"\']*[^\s<>"\'.,;:!?)]'   # URLs
    r'|[\w.+-]+@[\w-]+(?:\.[\w-]+)+'            # email addresses
)
PLACEHOLDER_RE = re.compile(PLACEHOLDER)


def dnt_regex(terms=()):
    """Compile the do-not-translate pattern: built-in patterns plus project terms (names, products, codes)."""
    parts = [BUILTIN_DNT]
    for t in sorted(set(t for t in terms if t), key=len, reverse=True):
        if t.startswith('re:'):
            parts.append(t[3:])
        else:
            parts.append(r'(?<![\w])' + re.escape(t) + r'(?![\w])')
    return re.compile('|'.join(parts))


# ---------------------------------------------------------------- tolerant HTML tree with source offsets

class El:
    __slots__ = ('tag', 'attrs', 'aspan', 'start', 'open_end', 'close_start', 'end', 'parent', 'children')

    def __init__(self, tag, start, open_end, parent):
        self.tag, self.start, self.open_end, self.parent = tag, start, open_end, parent
        self.close_start = self.end = open_end
        self.attrs, self.aspan, self.children = {}, {}, []

    def ancestors(self):
        n = self
        while n is not None:
            yield n
            n = n.parent


def parse(src):
    """Element tree of an HTML source. Every node knows where its tags start and end in the source."""
    root = El('#root', 0, 0, None)
    root.close_start = root.end = len(src)
    stack = [root]
    pos = 0
    while True:
        m = TOKEN.search(src, pos)
        if not m:
            break
        pos = m.end()
        if m.group(2) is None:
            continue
        tag = m.group(2).lower()
        if m.group(1):
            for i in range(len(stack) - 1, 0, -1):
                if stack[i].tag == tag:
                    for n in stack[i + 1:]:
                        n.close_start = n.end = m.start()
                    stack[i].close_start, stack[i].end = m.start(), m.end()
                    del stack[i:]
                    break
            continue
        while len(stack) > 1 and stack[-1].tag in AUTOCLOSE.get(tag, ()):
            n = stack.pop()
            n.close_start = n.end = m.start()
        node = El(tag, m.start(), m.end(), stack[-1])
        a0 = m.start(3)
        for am in ATTR.finditer(m.group(3)):
            name = am.group(1).lower()
            if am.group(2) is None:
                node.attrs[name] = ''
                continue
            g = 3 if am.group(3) is not None else 4 if am.group(4) is not None else 5
            node.attrs[name] = am.group(g)
            node.aspan[name] = (a0 + am.start(g), a0 + am.end(g))
        stack[-1].children.append(node)
        if tag in VOID or m.group(4):
            continue
        if tag in RAWTEXT:
            e = re.compile(r'</' + tag + r'\s*>', re.I).search(src, pos)
            node.close_start = e.start() if e else len(src)
            node.end = e.end() if e else len(src)
            pos = node.end
            continue
        stack.append(node)
    for n in stack[1:]:
        n.close_start = n.end = len(src)
    return root


def walk(node):
    for c in node.children:
        yield c
        yield from walk(c)


def direct_text(src, node):
    out, p = [], node.open_end
    for c in node.children:
        out.append(src[p:c.start])
        p = c.end
    out.append(src[p:node.close_start])
    return COMMENT.sub('', ''.join(out))


def apply_edits(src, edits):
    """Replace (start, end, text) ranges of a source string. Ranges must not overlap."""
    out, p = [], 0
    for s, e, t in sorted(edits, key=lambda x: (x[0], x[1])):
        if s < p:
            raise ValueError('overlapping edits at offset %d' % s)
        out.append(src[p:s])
        out.append(t)
        p = e
    out.append(src[p:])
    return ''.join(out)


# ---------------------------------------------------------------- text helpers

def plain(fragment):
    """Visible text of an HTML fragment, one line."""
    return WS.sub(' ', html.unescape(TAGS.sub(' ', COMMENT.sub('', fragment)))).strip()


def sha(text, n=8):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:n]


def slug(v):
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', str(v).lower()))


def mark_dnt(fragment, dnt):
    """Wrap do-not-translate parts of the text nodes of a fragment. Text inside translate="no", code, kbd, samp and var is left alone."""
    out, p, off = [], 0, 0
    for m in TAGS.finditer(fragment):
        chunk = fragment[p:m.start()]
        out.append(chunk if off else dnt.sub(lambda x: DNT_OPEN + x.group(0) + DNT_CLOSE, chunk))
        t = m.group(0)
        if off:
            off += -1 if t.startswith('</') else (0 if t.endswith('/>') or TOKEN_VOID.match(t) else 1)
        elif NO_TRANSLATE_OPEN.search(t) and not t.startswith('</') and not TOKEN_VOID.match(t):
            off = 1
        out.append(t)
        p = m.end()
    chunk = fragment[p:]
    out.append(chunk if off else dnt.sub(lambda x: DNT_OPEN + x.group(0) + DNT_CLOSE, chunk))
    return ''.join(out)


NO_TRANSLATE_OPEN = re.compile(r'\btranslate\s*=\s*["\']?no\b|^<(?:code|kbd|samp|var)\b', re.I)
TOKEN_VOID = re.compile(r'<(?:' + '|'.join(sorted(VOID)) + r')\b', re.I)


def unmark_dnt(fragment):
    return DNT_SPAN.sub(lambda m: m.group(1), fragment)


def dnt_values(fragment):
    """Sorted list of the protected texts of a kit fragment."""
    return sorted(plain(x) for x in DNT_SPAN.findall(fragment))


def placeholders(fragment):
    """Sorted list of code placeholders in the text of a kit fragment."""
    return sorted(PLACEHOLDER_RE.findall(plain(fragment)))


def inline_tags(fragment):
    """Sorted list of inline tag names of a kit fragment, without the protection markup."""
    s = PH.sub('', unmark_dnt(fragment))
    return sorted(m.group(2).lower() for m in TOKEN.finditer(s) if m.group(2) and not m.group(1))


def ph_numbers(fragment):
    return sorted(int(n) for n in PH.findall(fragment))


def word_count(fragment):
    """Words of the visible text. Languages written without spaces are counted per character."""
    t = plain(unmark_dnt(PH.sub(' ', fragment)))
    cjk = len(re.findall(r'[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]', t))
    t = re.sub(r'[\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff]', ' ', t)
    return cjk + len(re.findall(r"[^\W_]+(?:['\u2019.@/-][^\W_]+)*", t))


def translatable(text, dnt):
    """True when plain text still has a letter after the do-not-translate parts are removed."""
    return bool(LETTER.search(dnt.sub(' ', text)))


# ---------------------------------------------------------------- units

class Unit:
    """One translatable unit. type: text (inner HTML of an element), attr, js."""
    __slots__ = ('id', 'type', 'group', 'tag', 'attr', 'kind', 'start', 'end', 'source', 'kit', 'raw', 'note',
                 'explicit', 'page', 'warn')

    def __init__(self, **kw):
        self.id = self.tag = self.attr = self.kind = self.note = self.page = ''
        self.start = self.end = 0
        self.raw, self.explicit, self.warn = [], False, ''
        for k, v in kw.items():
            setattr(self, k, v)

    @property
    def hash(self):
        return sha(self.kit)

    @property
    def words(self):
        return word_count(self.kit)


def kit_text(inner, dnt):
    """Kit form of an element's inner HTML: one line, inline graphics and code as placeholders, DNT marked."""
    raw = []

    def ph(m):
        raw.append(m.group(0))
        return PH_TAG % len(raw)
    s = INLINE_RAW.sub(ph, COMMENT.sub('', inner))
    s = WS.sub(' ', s).strip()
    return mark_dnt(s, dnt), raw


def from_kit_text(fragment, raw):
    """Inner HTML back from a kit fragment. Raises ValueError when an inline placeholder is lost or doubled."""
    s = unmark_dnt(fragment.strip())
    seen = []

    def back(m):
        n = int(m.group(1))
        if n < 1 or n > len(raw):
            raise ValueError('unknown inline placeholder %d' % n)
        seen.append(n)
        return raw[n - 1]
    s = PH.sub(back, s)
    if sorted(seen) != list(range(1, len(raw) + 1)):
        raise ValueError('inline placeholders %s expected, %s found' % (list(range(1, len(raw) + 1)), sorted(seen)))
    return s


def kit_plain(text, dnt):
    """Kit form of a plain string (attribute value or script string)."""
    return mark_dnt(html.escape(text, quote=False), dnt)


def from_kit_plain(fragment, source=''):
    """Plain string back from a kit fragment. Spaces at both ends are taken from the source string."""
    s = WS.sub(' ', html.unescape(TAGS.sub('', unmark_dnt(fragment)))).strip()
    return source[:len(source) - len(source.lstrip())] + s + source[len(source.rstrip()):]


def page_key(path):
    """'index.html' -> 'home', 'pricing/index.html' -> 'pricing', 'docs/setup.html' -> 'docs-setup'."""
    p = path.replace('\\', '/')
    p = re.sub(r'(^|/)index\.html?$', '', p)
    p = re.sub(r'\.html?$', '', p)
    return slug(p) or 'home'


def group_of(node, key):
    for n in node.ancestors():
        g = n.attrs.get('data-l10n-group')
        if g:
            g = slug(g)
            return g if g.startswith('shared') else '%s-%s' % (key, g)
    return key


def describe(node):
    s = node.tag
    if node.attrs.get('id'):
        s += '#' + node.attrs['id']
    elif node.attrs.get('class'):
        s += '.' + node.attrs['class'].split()[0]
    return s


def skipped(node):
    if node.tag in SKIP_TAGS:
        return True
    if node.attrs.get('translate', '').lower() == 'no' or 'data-l10n-skip' in node.attrs:
        return True
    return 'notranslate' in node.attrs.get('class', '').split()


def note_for(node, base):
    extra = html.unescape(node.attrs.get('data-l10n-note', ''))
    return (extra + '. ' if extra else '') + base + ' (' + describe(node) + ')'


def extract_units(src, path, dnt=None, text_attrs=None, meta_names=None):
    """All text and attribute units of a source page, with ids, in source order.

    Returns (units, root). Unit.start and Unit.end are offsets into src."""
    dnt = dnt or dnt_regex()
    text_attrs = text_attrs or TEXT_ATTRS
    meta_names = meta_names or META_NAMES
    root = parse(src)
    key = page_key(path)
    units = []

    def attrs_of(c):
        names = []
        if c.tag == 'meta':
            k = c.attrs.get('name') or c.attrs.get('property') or ''
            if k in meta_names and 'content' in c.aspan:
                names.append(('content', 'meta-' + k.replace(':', '-').replace('_', '-')))
        else:
            names += [(a, a) for a in text_attrs if a in c.aspan]
            if c.tag == 'input' and c.attrs.get('type', '').lower() in ('submit', 'button', 'reset') and 'value' in c.aspan:
                names.append(('value', 'value'))
        for a, kind in names:
            val = html.unescape(c.attrs[a])
            if not translatable(val, dnt):
                continue
            s, e = c.aspan[a]
            units.append(Unit(type='attr', group=group_of(c, key), tag=c.tag, attr=a, kind=kind, start=s, end=e,
                              source=val, kit=kit_plain(val, dnt), page=path,
                              explicit=c.attrs.get('data-l10n-id', ''),
                              note=note_for(c, ATTR_NOTES.get(kind, 'Attribute ' + a))))

    def visit(node):
        for c in node.children:
            if skipped(c):
                continue
            attrs_of(c)
            if c.tag in VOID:
                continue
            own = translatable(html.unescape(direct_text(src, c)), dnt)
            forced = 'data-l10n-id' in c.attrs and translatable(plain(src[c.open_end:c.close_start]), dnt)
            if own or forced:
                inner = src[c.open_end:c.close_start]
                kit, raw = kit_text(inner, dnt)
                warn = ''
                blocks = sorted(set(d.tag for d in walk(c) if d.tag in BLOCK))
                if blocks:
                    warn = 'contains block elements (%s): wrap the loose text in its own element' % ', '.join(blocks)
                units.append(Unit(type='text', group=group_of(c, key), tag=c.tag, kind=c.tag, start=c.open_end,
                                  end=c.close_start, source=inner, kit=kit, raw=raw, page=path, warn=warn,
                                  explicit=c.attrs.get('data-l10n-id', ''),
                                  note=note_for(c, TAG_NOTES.get(c.tag, 'Text'))))
            else:
                visit(c)
    visit(root)
    units.sort(key=lambda u: u.start)
    seen = {}
    for u in units:
        if u.explicit:
            u.id = u.explicit if u.type == 'text' else '%s@%s' % (u.explicit, u.attr)
            u.explicit = True
            continue
        u.explicit = False
        w = re.findall(r'[^\W_]+', plain(unmark_dnt(u.kit)).lower())[:4]
        base = '%s.%s.%s.%s' % (u.group, u.kind, slug('-'.join(w))[:36] or 'x', sha(u.kind + '\n' + u.kit, 4))
        seen[base] = seen.get(base, 0) + 1
        u.id = base if seen[base] == 1 else '%s.%d' % (base, seen[base])
    return units, root


def string_units(strings, group, dnt=None, path=''):
    """Units of a flat {id: text} strings file used by scripts."""
    dnt = dnt or dnt_regex()
    out = []
    for k, v in strings.items():
        if not isinstance(v, str):
            raise ValueError('%s: value of %r is not a string. Use a flat file of id and text' % (path, k))
        note = 'Text set by script'
        ph = sorted(set(PLACEHOLDER_RE.findall(v)))
        if ph:
            note += '. Keep the placeholders: ' + ' '.join(ph)
        for suf in PLURAL_SUFFIXES:
            if k.endswith(suf):
                note += '. Plural form "%s". Add or drop forms as the target language needs' % suf[1:]
        out.append(Unit(id=k, type='js', group=group, kind='js', source=v, kit=kit_plain(v, dnt), page=path,
                        explicit=True, note=note))
    return out


# ---------------------------------------------------------------- kit files and config

def read_kit_file(path):
    """{id: {'html', 'hash', 'state', 'type', 'note', 'file'}} of one kit file, and the ids it repeats."""
    with open(path, encoding='utf-8') as f:
        s = f.read()
    out, dup = {}, []
    for n in walk(parse(s)):
        i = n.attrs.get('data-l10n-id')
        if not i or 'u' not in n.attrs.get('class', '').split():
            continue
        i = html.unescape(i)
        if i in out:
            dup.append(i)
        out[i] = {'html': s[n.open_end:n.close_start].strip(), 'hash': n.attrs.get('data-l10n-hash', ''),
                  'state': n.attrs.get('data-l10n-state', ''), 'type': n.attrs.get('data-l10n-type', ''),
                  'note': html.unescape(n.attrs.get('data-l10n-note', '')), 'file': os.path.basename(path)}
    return out, dup


def read_kit(folder):
    """Units of every *.html kit file in a folder, by id, and the duplicate ids. File names do not matter."""
    out, dup = {}, []
    if not os.path.isdir(folder):
        return out, dup
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.html'):
            continue
        one, d = read_kit_file(os.path.join(folder, name))
        dup += d + [i for i in one if i in out]
        out.update(one)
    return out, dup


def locale_defaults(cfg, key, c=None):
    """Fill in the defaults of one locale entry. Works for a key the config does not list (a pseudo locale)."""
    c = c if c is not None else {}
    c.setdefault('lang', key.replace('_', '-'))
    c.setdefault('dir', 'rtl' if c['lang'].split('-')[0].lower() in RTL_LANGS or c['lang'] == 'qpr' else 'ltr')
    c.setdefault('path', '' if key == cfg['source'] else key.lower().replace('_', '-'))
    c['path'] = c['path'].strip('/')
    c.setdefault('name', key)
    c.setdefault('published', key == cfg['source'])
    c.setdefault('pseudo', False)
    c.setdefault('values', {})
    c.setdefault('layout', {})
    c.setdefault('forbidden', [])
    c['key'] = key
    return c


def load_config(path):
    """Read the locale config and fill in defaults. See references/locale-config.md."""
    with open(path, encoding='utf-8') as f:
        cfg = json.load(f)
    cfg.setdefault('site_url', 'https://www.example.com')
    cfg['site_url'] = cfg['site_url'].rstrip('/')
    cfg.setdefault('source', 'en')
    cfg.setdefault('dnt', [])
    cfg.setdefault('strings', [])
    cfg.setdefault('exclude', [])
    cfg.setdefault('locales', {})
    cfg['locales'].setdefault(cfg['source'], {})
    for key, c in cfg['locales'].items():
        locale_defaults(cfg, key, c)
    return cfg


def list_pages(src_dir, cfg):
    """Source pages, relative paths with forward slashes. Uses "pages" of the config or finds every *.html."""
    if cfg.get('pages'):
        return list(cfg['pages'])
    prefixes = [c['path'] + '/' for c in cfg['locales'].values() if c['path']]
    out = []
    for base, dirs, files in os.walk(src_dir):
        dirs[:] = sorted(d for d in dirs if not d.startswith(('.', '_')) and d != 'node_modules')
        for n in sorted(files):
            if not n.lower().endswith(('.html', '.htm')):
                continue
            rel = os.path.relpath(os.path.join(base, n), src_dir).replace(os.sep, '/')
            if rel.startswith(tuple(prefixes)) or any(re.search(x, rel) for x in cfg['exclude']):
                continue
            out.append(rel)
    return out


def read_strings(src_dir, cfg):
    """[(relative path, group, {id: text})] for every strings file of the config."""
    out = []
    for rel in cfg['strings']:
        with open(os.path.join(src_dir, rel), encoding='utf-8') as f:
            stem = slug(os.path.splitext(os.path.basename(rel))[0])
            out.append((rel, stem if stem.startswith('strings') else 'strings-' + stem, json.load(f)))
    return out


def all_units(src_dir, cfg):
    """Every unit of the source site: {page: [units]} in page order, then script strings under their file path."""
    dnt = dnt_regex(cfg['dnt'])
    out = {}
    for rel in list_pages(src_dir, cfg):
        with open(os.path.join(src_dir, rel), encoding='utf-8') as f:
            src = f.read()
        out[rel] = extract_units(src, rel, dnt, cfg.get('text_attrs'), cfg.get('meta_names'))[0]
    for rel, group, strings in read_strings(src_dir, cfg):
        out[rel] = string_units(strings, group, dnt, rel)
    return out
