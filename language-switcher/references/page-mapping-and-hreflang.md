# Page Mapping, Fallbacks And Hreflang

The switcher and the `hreflang` tags answer the same question: where is this page in the
other languages. Generate both from one page map.

## The Page Map

A table that gives, for each logical page, its URL in each language.

```json
{
  "home":             { "en": "/",                         "de": "/de/",                      "ar": "/ar/" },
  "pricing":          { "en": "/pricing/",                 "de": "/de/preise/",               "ar": "/ar/pricing/" },
  "guides":           { "en": "/guides/",                  "de": "/de/ratgeber/" },
  "guides/choosing-a-drill": { "en": "/guides/choosing-a-drill/" },
  "legal/terms":      { "en": "/terms/",                   "de": "/de/agb/",                  "ar": "/ar/terms/" }
}
```

Where it comes from:

| Site type | Source of the map |
|---|---|
| CMS with translation relations | Query the relation: each entry knows its translations |
| Static site with files per language | A shared key in front matter or parallel file paths |
| Same slugs in every language | The map is implicit: swap the prefix. Still verify that the target exists at build time |
| Application routes | The router's named routes plus per-language path patterns |
| Translated slugs | An explicit slug table per language. Required, since prefixes cannot be swapped |

Rules:

- A missing entry means the page does not exist in that language. Do not fill gaps with
  another language's URL.
- Only published pages in published languages enter the map.
- Build or check the map at build time and fail the build when an entry points to a URL that
  does not exist.
- Dynamic pages (search results, filtered lists, user content) map by pattern: same route,
  language prefix swapped, parameters kept when they are language-neutral.

## Resolving A Target

For the current page key and a target language:

1. If the map has the page in the target language, link there.
2. Otherwise walk up: the parent section's index in the target language (`guides/x` to
   `guides`), repeating until something exists.
3. Otherwise the target language's home page.
4. Mark the result as a fallback when step 1 failed, so the switcher can show a note, or so
   the option can be hidden, according to the site's rule.

```js
function resolve(map, key, lang) {
  let k = key, exact = true;
  while (k) {
    if (map[k] && map[k][lang]) return { href: map[k][lang], exact };
    exact = false;
    k = k.includes("/") ? k.slice(0, k.lastIndexOf("/")) : "";
  }
  return { href: map.home[lang], exact: false };
}
```

Do not probe the server from the browser to find out whether a page exists. Decide at build
or render time, where the map is known.

## The Fallback Note

When the option leads somewhere other than the same page, say so inside the link:

- Short text naming the destination: "Home page", "All guides", in the target language where
  a translation exists.
- For a labeled cross-language link, name the language: "Guides (English)".
- The note is real text, so screen readers announce it.

## Sections With Fewer Languages

Define the section's language list once:

```json
{ "sections": { "guides": ["en", "de"] } }
```

- Pages under the section show only those languages in the switcher.
- The site-wide navigation in other languages either omits the section or labels the link
  with the language it opens in.
- New site languages do not appear in the section until someone adds them to this list.
- If the current page's language is not in the list (a labeled cross-language visit), the
  switcher still shows the page's actual language as current.

## Query Strings And Fragments

| Part | Keep when switching | Drop |
|---|---|---|
| Filters, sort order, page number | Yes, if the same values are valid in the target | If values are language-specific slugs |
| Search terms | Usually drop. A term in one language rarely works in another | |
| Tracking parameters | Drop | |
| Fragments (`#section`) | Keep when ids are the same across languages. Prefer language-neutral ids | Translated ids |

## Hreflang Rules

Each page lists every language version of itself, including itself.

```html
<link rel="alternate" hreflang="en" href="https://www.example.com/pricing/">
<link rel="alternate" hreflang="de" href="https://www.example.com/de/preise/">
<link rel="alternate" hreflang="ar" href="https://www.example.com/ar/pricing/">
<link rel="alternate" hreflang="x-default" href="https://www.example.com/pricing/">
```

| Rule | Detail |
|---|---|
| Same source | Generate from the page map. Only exact matches, never fallbacks |
| Self-reference | Each page includes its own language |
| Reciprocal | If A lists B, B lists A. One-way references are ignored by search engines |
| Absolute URLs | Full URL with scheme and host |
| Valid codes | Language, optionally script and region: `en`, `en-GB`, `zh-Hant`, `pt-BR`. A region alone is not valid. Use `en-GB`, not `en-UK` |
| `x-default` | Points to the version for users whose language is not covered, usually the default language or a language chooser page |
| Canonical | Each language version is canonical to itself. Do not canonicalize translations to the source language |
| Indexable targets | Do not list pages that redirect, are blocked or are marked noindex |
| One method | Tags in the head, HTTP headers or the XML sitemap. Do not maintain two by hand |
| Limited sections | A page that exists in two languages lists two, plus `x-default` |

The switcher's `hreflang` attribute on each `<a>` uses the same code as the tag for that
language. On a fallback link, `hreflang` still describes the language of the destination,
which is correct, but no `<link rel="alternate">` is emitted for it.

## Consistency Checks

Run at build time or in CI:

- Every switcher link target exists and returns success.
- Every exact switcher target has a matching `hreflang` tag, and the reverse.
- Every `hreflang` set is reciprocal across its pages.
- The `lang` attribute of each target page matches the language the link claims.
- No draft language appears in any switcher, tag or sitemap.
