# What Never Gets Translated

Decide this list before the first export and put it in the config. Three classes: protected, swapped, left out.

## Protected: Stays Exactly As Written

Goes into `dnt` in the config, or is protected by pattern. Shown to translators inside a protection span.

| Item | How it is protected |
|---|---|
| Company name, product names, model names | `dnt` list |
| Model and order codes, SKUs | `dnt` list, or `<code>` in the page |
| Placeholders and merge fields (`{name}`, `{{first_name}}`, `%s`) | built-in pattern |
| URLs and email addresses | built-in pattern |
| Trademark lines and legal entity names | `dnt` list |
| Code samples, commands, file names | `<code>`, `<pre>`, `<kbd>` are skipped |
| Names of languages in the language menu | `translate="no"` on the menu |
| Text a third party owns (a review quoted word for word, a certification name) | `translate="no"`, decide case by case |

A protected term may still need grammar around it. In languages with cases or attached prepositions the translator rewrites the sentence so the name can stay unchanged. That is a translation decision, not a reason to unprotect the name.

Some names do have local forms (a product sold under another name in one market, a name written in another script). Then the name is not protected for that locale. Handle it as a `values` swap or leave it out of `dnt` and brief the translator. Ask the owner, do not guess.

## Swapped: A Market Fact, Not A Translation

Goes into `values` of the locale entry. Translators see the source value inside a protection span and leave it.

| Item | Note |
|---|---|
| Prices and currency | The local price is a business decision. Never convert by exchange rate without approval. |
| Phone numbers | Local number where one exists. Update the `tel:` link too. |
| Addresses and opening hours | Time zone and working week differ. |
| Tax wording ("excl. VAT") | Text, but with legal meaning. Have it reviewed. |
| Dates of offers | Format belongs to the locale, the date itself to the market. |
| Legal page links | A market may have its own terms. |

Numbers, dates and currency amounts produced by scripts are formatted with the `Intl` API for the page language. They are not strings in the kit.

## Left Out: Not In The Kit At All

| Item | How |
|---|---|
| Pages a market does not get | `pages` or `exclude` in the config |
| Sections a market does not show | `layout.remove` for that locale |
| Draft and test pages | `exclude` |
| Tracking snippets, structured data keys, CSS class names, ids | Skipped by the extractor (scripts, styles, attributes that are not text) |
| Form field `name` and `value` attributes that the backend reads | Not text attributes. Never translate them. Translate labels only. |

Structured data (JSON-LD) holds text that search engines read. The extractor skips scripts, so it stays in the source language. If it matters for the locale, generate it per locale from strings in the strings file.

## Checks

- A text that is only a protected term produces no unit. If a name shows up as a unit, it is missing from `dnt`.
- After the build, protected terms must appear on a locale page as often as on the source page. The `localization-verify` skill checks this.
- Value sent by a form must be the same in every language (the backend should not need to know the page language). Translate what is shown, not what is sent.
