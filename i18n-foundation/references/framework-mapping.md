# Mapping The Foundation To Frameworks

The scripts of this skill serve plain HTML sites. On a framework site, keep the same decisions and use the i18n layer of the framework. Library names below are common choices given as neutral examples. Check the current documentation of the library before writing code, APIs change between major versions.

## The Ideas And Where They Go

| Idea | Static HTML (this skill) | Framework site |
|---|---|---|
| Stable id per string | `data-l10n-id` or derived id | Message key in a catalog (`hero.title`). Never use the source sentence as the key if it will be reworded. |
| One locale config | `l10n/locales.json` | The i18n config of the router or library: list of locales, default locale, direction map. Keep extra facts (name, published, values) in one module that the config imports. |
| Kit per locale | `l10n/<locale>/*.html` | One message file per locale and namespace: JSON, YAML, PO or XLIFF. |
| Context note | `data-l10n-note` | Description field of the message format (ICU message descriptions, PO comments, XLIFF notes). |
| Protected terms | `l10n-dnt` spans | Placeholders in the message (`{product}`) filled from constants, so translators never see the name as text. |
| Inline tags in a sentence | Kept inside the unit | Rich text messages or component interpolation (`<link>terms</link>`). Never split the sentence around the tag. |
| Plurals | `.one`, `.other` ids | ICU plural syntax or the plural API of the library. |
| Language-prefixed URLs | Folders per locale | Locale segment in the router (`/[locale]/...`), source locale with or without prefix, decided once. |
| `lang` and `dir` | Written by the build | Set on the root layout from the active locale and the direction map. |
| Links stay inside the locale | Rewritten by the build | Use the locale-aware link component or helper everywhere. Lint for raw internal `href`. |
| Canonical and hreflang | Written by the build | Generated in the head or metadata function from the list of published locales. Same set on every version, plus `x-default`. |
| Sitemap | `--sitemap` | Sitemap route or plugin that loops over published locales. |
| Per-locale values | `values` | A typed table per locale (prices, phone) read by components. Not in message files. |
| Per-locale layout | `layout` | Feature flags per locale in the same config module. Components read the flag. No `if (locale === 'xx')` scattered in components. |
| Published flag | `published` | Filter the locale list for routing in production, hreflang, sitemap and the language menu from one flag. |
| Missing translation | Falls back to source, reported, `--strict` fails | Fallback locale configured, plus a build or test step that fails on missing keys. |
| Stale translation | Hash differs | Most catalogs do not track this. Use a translation platform that does, or store a source hash next to each message. |

## Typical Choices By Stack

| Stack | Common i18n layer (examples) | Notes |
|---|---|---|
| Next.js | built-in locale routing in the app router with a library such as next-intl or react-i18next | Locale segment in the route tree, messages loaded per request on the server. |
| React single page app | react-i18next, FormatJS (react-intl), Lingui | Needs its own answer for URLs and hreflang, since pages are rendered in the browser. Pre-render if search matters. |
| Vue, Nuxt | vue-i18n, the Nuxt i18n module | The module handles prefixes, hreflang and the switch helper. |
| SvelteKit | Paraglide, svelte-i18n | Locale in the route or handled in hooks. |
| Angular | the built-in localize package with XLIFF, or Transloco | The built-in way compiles one bundle per locale. |
| Astro | built-in i18n routing, content collections per locale | Close to the static model of this skill. |
| Hugo, Jekyll, Eleventy | built-in multilingual mode or data files per language | Content files per language. Guard against drift: track which source version each translation came from. |
| Django, Flask | gettext catalogs (PO files) | `makemessages` extracts, PO comments carry context. |
| Ruby on Rails | I18n with YAML files | Keys by view path. Tools exist to find missing and unused keys. |
| Laravel | PHP or JSON language files | Prefer keyed files over source-sentence keys for marketing text. |
| WordPress | gettext for themes and plugins, a multilingual plugin for content | Theme strings and post content travel by different routes. Plan both. |
| Hosted shop or site builder | The platform's locale files and markets settings | Prices and availability usually live in market settings, matching the `values` idea. |

## Steps For A Framework Site

1. Write down the same inputs as for a static site: locales, direction, URL plan, never-translate list, market values.
2. Create the locale config module with `lang`, `dir`, `path`, `name`, `published` per locale. Make routing, head tags, sitemap and the language menu read from it.
3. Extract strings to message files with keys. Start with one page end to end, then the shared layout, then the rest.
4. Replace concatenated sentences with single messages that take placeholders.
5. Replace raw internal links with the locale-aware helper.
6. Add a test that fails when a key is missing in a published locale.
7. Run a pseudo locale through the app before real translation (see the `pseudo-localization` skill, its script handles JSON message files).
8. Export message files to translators in the format their tools read. JSON, PO and XLIFF are widely supported by CAT tools. If rendered HTML context matters, the `translation-kit-html` skill describes an HTML kit.
9. Check the built output with the same list as for a static site: `lang`, `dir`, canonical, hreflang, links, leftovers, overflow.

## What To Watch For In Frameworks

- Text in places the extractor of the library does not see: constants files, validation messages from a schema library, emails, toast messages, metadata functions, error pages.
- Server and client rendering disagreeing on the locale, which shows a flash of the wrong language. Decide the locale on the server from the URL.
- Locale read from a cookie or header without a URL. Search engines then see one language only.
- Dates and numbers formatted on the server in the server's locale. Pass the locale explicitly.
- Direction hardcoded in CSS (`left`, `right`, `margin-left`). Use logical properties so `dir` does the work. See the `rtl-ltr-bidi` skill.
