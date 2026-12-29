# Locale Config Reference

One JSON file, by default `l10n/locales.json`. The kit folders sit next to it, one per locale key. Template: `assets/locales.example.json`.

## Top Level Keys

| Key | Default | Meaning |
|---|---|---|
| `site_url` | `https://www.example.com` | Origin used for canonical, hreflang and sitemap URLs. No trailing slash. |
| `base_path` | `/` | Set when the site is served from a subfolder, for example `/docs/`. |
| `source` | `en` | Key of the source locale. |
| `pages` | all `*.html` under the source folder | Optional list of page paths to localize, relative to the source folder. |
| `exclude` | `[]` | Regular expressions. Pages whose path matches are left out. |
| `strings` | `[]` | Flat JSON strings files used by scripts, relative to the source folder. |
| `dnt` | `[]` | Terms never translated: company, product and model names. An entry starting with `re:` is a regular expression, for example a price pattern. |
| `text_attrs` | built-in list | Attribute names that hold visible or spoken text. Add custom ones such as `data-tooltip`. |
| `meta_names` | built-in list | Meta `name` or `property` values whose `content` is translated. |
| `forbidden` | `[]` | Text that must not appear in any locale. Read by the checker of the `localization-verify` skill. |
| `locales` | source only | One entry per locale, see below. The order is the order of hreflang and sitemap lines. |

## Keys Of A Locale Entry

| Key | Default | Meaning |
|---|---|---|
| `lang` | the locale key | BCP 47 tag written to `<html lang>` and hreflang: `de`, `pt-BR`, `zh-Hans`. |
| `dir` | `rtl` for Arabic, Hebrew, Persian, Urdu and other right-to-left languages, else `ltr` | Written to `<html dir>`. |
| `path` | empty for the source, the lowercase key for others | URL path prefix without slashes. |
| `name` | the locale key | The language named in itself ("Deutsch", "العربية"). For the language menu. The build does not print it. |
| `published` | `true` for the source, else `false` | Published locales are built by default and listed in hreflang and the sitemap. Others are built only when named with `--locale`, get `noindex`, and are listed nowhere. |
| `values` | `{}` | Fixed values swapped after translation: `{"$49": "45 €", "+1 555 0100": "+49 30 5550100"}`. Matched as whole values, longest first, outside scripts and styles. |
| `layout` | `{}` | What this locale shows differently, see below. |
| `forbidden` | `[]` | Text that must not appear in this locale (a banned word, a wrong brand spelling). |

### `layout`

| Key | Form | Use |
|---|---|---|
| `remove` | list of regular expressions | Cut an element that this market does not show: an offer, a phone line, a testimonial. |
| `replace` | list of `[pattern, replacement]` pairs | Swap markup: another image, a class, `<bdi>` around a value. `\1` refers to a group. |
| `css` | string | Rules added in a `<style data-l10n-layout>` tag at the end of `<head>`: line height for a script, a width for longer labels. |

The patterns run on the built page, after translation and after `values`. Keep them narrow and anchor them on an `id` or class. Each entry is a decision someone made for a market. Note the reason in your project docs, JSON has no comments.

## Markers In Source Pages

| Marker | Effect |
|---|---|
| `data-l10n-id="hero.title"` | Explicit id for the element's text. Attribute units get `hero.title@alt`. |
| `data-l10n-group="pricing-table"` | Units inside go to their own kit file `<page>-pricing-table`. A name starting with `shared` gives one file and one set of ids for all pages. |
| `data-l10n-note="Shown on the order button, max 18 characters"` | Context for translators, added to the unit note. |
| `translate="no"`, class `notranslate`, `data-l10n-skip` | The element and everything inside is left alone. |
| `<a hreflang="de" href="...">` | A language link. The build points it at the same page in that language and never rewrites it to stay inside the locale. |
| `<!-- l10n:head -->` | Optional. Place in `<head>` where the build should write canonical, hreflang, strings and layout CSS. Without it they go before `</head>`. |

## What The Build Writes Per Page

1. `<html lang="..." dir="...">`
2. `<link rel="canonical">` to the page's own URL in its own locale (existing canonical and `og:url` are updated).
3. For published locales with at least two published: one `<link rel="alternate" hreflang>` per published locale and one `x-default` pointing at the source locale. Existing hreflang links are removed first, so the set is always fresh.
4. For unpublished locales: `<meta name="robots" content="noindex">`.
5. `<script>window.L10N_STRINGS={...}</script>` when the config lists strings files. The same strings are written as JSON under the locale folder.
6. Internal links: a link to a localized page gets the locale prefix. A link to anything else (stylesheet, image, script) becomes root-absolute, so the locale folder needs no copy of the assets.

## URL Plans

| Plan | Example | Notes |
|---|---|---|
| Path prefix (default of this skill) | `example.com/de/` | One domain, one deploy, simplest to operate. |
| Subdomain | `de.example.com` | Needs DNS and separate hosting rules. Set `site_url` per build or post-process URLs. Not automated here. |
| Country domain | `example.de` | Strong local signal, highest cost. Not automated here. |
| Query parameter or cookie only | `?lang=de` | Avoid. Each language needs its own URL to be indexed and shared. |

Do not redirect visitors by IP address or browser language without a way back. Offer the language, let the visitor choose, remember the choice.
