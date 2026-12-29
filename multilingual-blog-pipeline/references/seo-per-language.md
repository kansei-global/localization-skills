# Metadata And URLs Per Language

## Head Template For One Article Version

Example: the Hebrew version of an article that also exists in English. German does not exist for this article. Blog languages are `en` (source and default), `he`, `de`.

```html
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<title>[translated title] | [site name]</title>
<meta name="description" content="[translated meta description]">

<link rel="canonical" href="https://example.com/he/blog/choose-a-cordless-drill">

<link rel="alternate" hreflang="en" href="https://example.com/blog/choose-a-cordless-drill">
<link rel="alternate" hreflang="he" href="https://example.com/he/blog/choose-a-cordless-drill">
<link rel="alternate" hreflang="x-default" href="https://example.com/blog/choose-a-cordless-drill">

<meta property="og:type" content="article">
<meta property="og:locale" content="he_IL">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:title" content="[translated title]">
<meta property="og:description" content="[translated meta description]">
<meta property="og:url" content="https://example.com/he/blog/choose-a-cordless-drill">
<meta property="og:image" content="https://example.com/img/blog/drill-bench.jpg">
<meta property="og:image:alt" content="[translated alt]">

<link rel="alternate" type="application/rss+xml" title="[feed title in Hebrew]" href="https://example.com/he/blog/feed.xml">

<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Article","inLanguage":"he",
 "headline":"[translated title]","description":"[translated meta description]",
 "datePublished":"2027-02-01","dateModified":"2027-03-10",
 "mainEntityOfPage":"https://example.com/he/blog/choose-a-cordless-drill"}
</script>
</head>
```

There is no `hreflang="de"` line, because this article has no German version.

## Canonical Rules

1. Every language version is canonical to itself.
2. Absolute URL, one consistent host and protocol, one trailing-slash convention.
3. A translated page that points its canonical at the source article tells search engines to ignore the translation.
4. If the same article is reachable at two addresses in one language, pick one, redirect the other.

## Hreflang Rules

1. Each version lists all existing versions of the same article, itself included.
2. The set is identical on every version (reciprocal). A one-way reference is ignored.
3. Values are language codes, optionally with region: `he`, `de`, `en-GB`, `pt-BR`. Use a region only when you have different pages per region.
4. `x-default` points to the version for everyone else. Usually the source language.
5. Only real, indexable, 200-status URLs. No redirects, no missing versions.
6. Generate the set from the translation files at build time. Never by hand.
7. Hreflang is a hint for choosing between your own versions. It does not make a page rank, and it does not replace a visible language switcher.

Listing pages get the same treatment: `/blog` and `/he/blog` reference each other. Category listing pages reference each other only where the category has articles in both.

## URL Patterns

| Pattern | Example | Notes |
|---|---|---|
| Language folder | `example.com/he/blog/slug` | Simple, one domain, most common |
| Language subdomain | `he.example.com/blog/slug` | Separate hosting possible, more setup |
| Country domain | `example.co.il/blog/slug` | Strong country signal, highest cost |
| Query parameter | `example.com/blog/slug?lang=he` | Avoid. Weak for indexing and sharing |

Follow the pattern the site already uses for its pages.

### Same Slug Or Translated Slug

| | Same slug in all languages | Translated slug |
|---|---|---|
| Pairing versions | By slug, trivial | Needs a slug map per article |
| Risk of broken links | Low | Higher: redirects when a slug is corrected |
| Readability in the target language | Latin slug in a non-Latin market | Native |
| Sharing in chats and email | Clean | Non-Latin slugs become long percent-encoded strings when copied in some apps |

Default to the same slug. Move to translated slugs only as a deliberate project.

## Rendering Requirement

The translated title, description, canonical, hreflang and body must be in the HTML that the server returns for the URL. Ways to meet this:

- Static generation: write one HTML file per article per language at build time.
- Server rendering: render per request from the translation data.

A page that loads the source HTML and replaces text in the browser does not meet it, even if readers see the right text.

To verify, fetch the URL without running scripts (view source, or a command-line fetch of your own site) and look for the translated title and first paragraph.

## Sitemap

- Include every language version of every article.
- Either annotate each URL with `xhtml:link rel="alternate" hreflang` entries (same set as in the head), or rely on the head tags. Do not let the two disagree: generate both from the same data.
- `lastmod` per version: the later of the source's update date and the translation's review date.
- Drafts that are not published are not in the sitemap.

## Feeds

- One feed per blog language, at a per-language URL, with the language declared in the feed.
- Items link to the same-language article URL.
- A language with no feed readers does not need a feed. Then do not link one in the head.

## Listing Page Titles And Descriptions

Listing, category and tag pages need translated titles and descriptions too. They come from the shared label file, not from articles. A category page with no articles in a language should not exist in that language (no URL, no sitemap entry, no filter button).

## Common Faults And How They Show

| Fault | How it shows |
|---|---|
| Canonical to the source article | Translated pages not indexed |
| Hreflang lists missing versions | Search console reports errors for alternate pages, or links lead to 404 |
| Hreflang not reciprocal | The annotation is ignored. Wrong language version shows in results |
| Same title and description as the source | Translated page shows a source-language snippet |
| `lang` attribute not changed | Screen readers use the wrong pronunciation. Browser offers to translate the page |
| Client-side translation | "View source" shows the source language |
| Link preview in the source language | Open Graph tags not translated |
