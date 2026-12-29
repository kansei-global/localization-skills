# Article Format

## Source Article

One JSON object per article (the same fields work as front matter plus body in a file-based blog, or as CMS fields).

```json
{
  "slug": "choose-a-cordless-drill",
  "date": "2027-02-01",
  "updated": "2027-03-10",
  "author": "sam-rivera",
  "category": "guides",
  "tags": ["drills", "buying"],
  "hero_image": "/img/blog/drill-bench.jpg",
  "hero_image_width": 1600,
  "hero_image_height": 900,
  "read_time_minutes": 6,
  "translate": true,

  "title": "How To Choose A Cordless Drill",
  "summary": "Three questions to ask before you buy.",
  "meta_description": "Three questions to ask before buying a cordless drill: the job, the torque and the battery.",
  "image_alt": "A cordless drill on a workbench",
  "body_html": "<p>Start with the job.</p><h2>Torque</h2><p>See <a href=\"/blog/torque-guide\">our torque guide</a>.</p>"
}
```

### Content Fields

| Field | Notes | Typical limit |
|---|---|---|
| `title` | Shown as H1 and in listings | 60 to 70 characters as a guide. Languages differ in length |
| `summary` | Listing card and article intro | 1 to 2 sentences |
| `meta_description` | Search result snippet | About 150 characters as a guide |
| `image_alt` | One per image. With several images use `image_alt_1`, `image_alt_2` or an array, and name them in `--fields` | Short, describes the image |
| `body_html` | The article | No limit |
| `seo_title` (optional) | Only if the site uses a separate title tag | As for title |

Character limits are guides for the eye. Search engines cut by width, and widths differ by script.

### Structural Fields

Everything else. They exist once, in the source record. Templates read them from the source for every language. Translations never carry their own copy.

`translate: false` marks an article that is not meant for translation. The status script reports it as `excluded`, never as `missing`. Have the build skip it too.

## Translation File

`translations/<lang>/<slug>.json`:

```json
{
  "source_hash": "a33eec633d238c8b",
  "status": "draft",
  "reviewed_by": "",
  "reviewed_at": "",
  "translator": "model name or person",
  "rules_version": "2027-02",
  "fields": {
    "title": "...",
    "summary": "...",
    "meta_description": "...",
    "image_alt": "...",
    "body_html": "..."
  }
}
```

- `source_hash`: hash of the source content fields at the time of translation. Written by `blog_status.py stamp`.
- `status`: `draft` or `reviewed`. Set to `reviewed` only by `apply-review` or by `stamp --status reviewed` after a person confirmed a no-change update.
- `translator` and `rules_version` are for your records. The script ignores them.

## Body HTML Rules

The body is translated with its markup. To keep that safe:

1. Allow a small, fixed set of tags: `p`, `h2`, `h3`, `ul`, `ol`, `li`, `a`, `strong`, `em`, `blockquote`, `figure`, `img`, `figcaption`, `table` parts, `code`, `pre`, `br`.
2. The translation keeps every tag, in the same order. Inline tags may wrap different words, because word order changes. The count and order of tags stay equal. The script checks this.
3. If a language truly needs a different structure (a paragraph split in two), change the source structure or accept that this article is handled by hand. Do not weaken the check for all articles.
4. No inline styles or classes that encode direction (`text-align:left`, `float:right`). Direction comes from the page.
5. `href` values are the one attribute expected to change: internal links are localized. `src` of images changes only when a per-language image exists.
6. Text in attributes (`alt`, `title`) is content. Translate it.
7. `<code>` and `<pre>` content is not translated.
8. Entities: keep text as real characters in UTF-8. Avoid `&nbsp;` used for layout.

## Shared Label File

Strings that belong to the blog but not to one article, one file per language:

```json
{
  "categories": {"guides": "Guides", "tips": "Tips"},
  "tags": {"drills": "Drills", "buying": "Buying"},
  "authors": {"sam-rivera": {"name": "Sam Rivera", "title": "Product specialist"}},
  "ui": {
    "read_time": "{n} min read",
    "published": "Published",
    "updated": "Updated",
    "related": "Related articles",
    "all": "All",
    "in_language": "(in English)",
    "no_articles": "No articles in this category yet."
  }
}
```

Strings with numbers (`{n} min read`) need plural forms in many languages. Use the plural mechanism of your site. See the `i18n-foundation` skill.

## What The Hash Covers

The hash is SHA-256 over the listed content fields, in order, truncated to 16 hex characters. Consequences:

- Adding a field to `--fields` later changes every hash. Decide the field list once. If you must change it, re-stamp all up-to-date translations in the same commit, after checking status is clean.
- White space changes inside a field change the hash. Keep formatting of source files stable (one tool writes them).

## Migrating Existing Content

1. Export articles to the source format. Check that every article has a unique slug.
2. For existing translations, create translation files with status `draft` unless you have a record that a person reviewed them.
3. Run `status`. Everything shows `stale` because no hash was recorded.
4. For each existing translation, confirm it matches the current source. A quick way: compare heading counts and paragraph counts, then have a reader sample. Then `stamp`.
5. Do not mass-stamp without the comparison. A stamp is a claim that the translation matches this source.
