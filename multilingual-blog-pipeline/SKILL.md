---
name: multilingual-blog-pipeline
description: Runs a blog or knowledge base in more than one language from a single source article format. Covers AI first-draft translation held to a glossary and style rules, a hash of the source that detects stale translations, a human review round that can overwrite only content fields, one real URL per article per language, title, description, canonical and hreflang per language, image alt text, listing pages and filters, what stays untranslated, a blog language set that may be smaller than the site's, fallback when an article has no translation, and publishing checks. Includes a standard-library status script. Use when the user says "translate our blog", "run the blog in two languages", "which articles are missing a translation", "the English article changed, is the German one outdated", "hreflang for blog posts", "reviewer edited the translated article", or "our knowledge base needs Spanish".
license: MIT
---

# Multilingual Blog Pipeline

## What This Skill Produces

A repeatable process, and the files that support it, for publishing each article in each blog language:

- One source format for articles, with a clear split between content fields (translated) and structural fields (never translated).
- One translation file per article per language, stamped with a hash of the source it was made from and a review status.
- A translation prompt template tied to a glossary and style rules, for the AI first draft.
- A review intake step that accepts a reviewer's file and takes only content fields from it.
- One real, indexable URL per article per language, with its own title, description, canonical and hreflang set.
- Listing pages, category filters, feeds and sitemaps per language that show only what exists in that language.
- A status report: which articles are missing, stale, draft or reviewed in each language.

The script `scripts/blog_status.py` reports status and handles hash stamping and review intake. It does not translate and calls no service. Translation is done by a person, or by a model using the prompt template under human review.

## When To Use, And When Not

Use it when:

- A blog, resource center, help center or knowledge base must be readable in two or more languages.
- Translated articles exist but nobody knows which ones are outdated.
- Reviewers return edited translations and their edits get lost or break the page.
- Search engines show the wrong language version, or translated articles are not indexed.

Do not use it for:

- Site interface strings (navigation, buttons, forms). See the `i18n-foundation` and `translation-kit-html` skills.
- A blog written separately per market by local authors with different topics. That is several blogs, each a single-language pipeline. Only the URL and hreflang rules here apply, and only where articles truly correspond.
- Legal, medical or regulated content where a draft must not be published before expert review. The pipeline works, but set the rule "reviewed only" in step 6 and keep it.

## What To Ask Or Find First

1. Where articles live now: files in a repository, a CMS, a data file. And what fields an article has.
2. The blog's source language and the languages the blog will have. Ask this separately from the site's languages. See step 1.
3. How many articles exist, and how many are published per month. This sets the cost of each choice.
4. Who reviews each language, how much time they have, and whether unreviewed drafts may be published.
5. The current URL pattern for articles and for the site's languages.
6. Whether a glossary and style rules exist per language. If not, build them first: see the `term-rules` and `brand-language` skills.
7. How pages are produced: static build, server-rendered, or client-rendered from data. The requirement in step 7 depends on it.
8. Analytics or search data on which articles get traffic, if a partial translation is planned.

## Workflow

### 1. Decide The Blog's Language Set

The blog does not have to exist in every site language. Articles are long, they change, and each language needs a reviewer. A common, sound decision: the site has six languages, the blog has two.

Write the decision down in one place that the build reads (a config value such as `blog_languages`), and apply it everywhere:

- The blog's language switcher offers only the blog languages.
- Site pages in a language without a blog either hide the blog link or link to the blog in a stated fallback language. Decide which, per language.
- hreflang on blog pages lists only blog languages.
- When the site later gains a language, the blog does not gain it by accident.

Within the blog languages, also decide scope: translate everything, or a chosen subset (evergreen guides, top-traffic articles). A subset is fine if step 9 handles the gaps.

### 2. Define One Source Article Format

Every article is one record with the same fields. Split them into two groups and never mix them:

| Content fields (translated) | Structural fields (never translated, shared by all languages) |
|---|---|
| `title` | `slug` or `id` |
| `summary` | `date`, `updated` |
| `meta_description` | `author` id |
| `image_alt` (one per image) | `category` id, `tag` ids |
| `body_html` | image URLs and dimensions |
| optional: `seo_title`, `faq` items | `read_time`, `status`, canonical source |

Categories, tags and author names are translated once in a shared label file, not per article. The article stores ids.

Read `references/article-format.md` for the full field list, the translation file format and rules for `body_html`.

### 3. Fix The Rules Before Translating

Per language, prepare and version three things:

- Glossary: term pairs, forbidden words with replacements, names that stay untranslated.
- Style rules: form of address, tone, sentence length, punctuation, how to treat numbers, units and currencies, how to write headings.
- Do-not-translate rules for the body: code, product names, quoted source-language UI labels (keep, and add a translation in brackets on first use), URLs.

Keep these in a file the prompt includes. When the rules change, record a rules version. Do not mark every article stale because a rule changed. Instead, decide which articles to re-check for that rule and scan for it. See the `term-rules` skill.

### 4. Draft The Translation

For each article that is `missing`:

1. Give the translator or the model the content fields only, the glossary and the style rules. The prompt template is in `references/translation-prompt.md`.
2. Require the same fields back, with the same HTML tags in `body_html` in the same order.
3. Save the result as `translations/<lang>/<slug>.json` with status `draft`.
4. Stamp it: `python3 scripts/blog_status.py stamp --source <dir> --translations <dir> --lang <lang> --slug <slug>`. This records the hash of the source the draft was made from.
5. Run mechanical checks before a person reads it: no empty field, tag sequence equal to the source, no forbidden terms, links localized (step 8), length of title and description within limits.

Translate the title and the meta description as writing tasks. A literal title is often longer and weaker. Tell the translator the search intent of the article if you know it. Keyword research in the target language is a separate task and needs someone who knows that market.

### 5. Detect Stale Translations With A Hash

The hash is computed from the source content fields only. Changing a date, an image URL or a category does not make a translation stale. Changing a sentence in the body does.

```
python3 scripts/blog_status.py status --source <dir> --translations <dir> --langs he,de
```

| Status | Meaning | Next action |
|---|---|---|
| `missing` | No translation file | Draft it, or accept the gap (step 9) |
| `stale` | Source content changed after translation | Update the translation, then stamp |
| `draft` | Up to date, not reviewed | Review, or publish as draft if policy allows |
| `reviewed` | Up to date and reviewed by a person | Publish |
| `orphan` | Translation without a source article | Source was removed or renamed. Remove or redirect |
| `excluded` | Source has `"translate": false` | Nothing. Not meant for translation |

When updating a stale translation that was already reviewed, start from the reviewed text and change only what the source change requires. Do not regenerate the whole article, because that discards the reviewer's work. Give the translator the old source, the new source and the current translation.

A source edit that does not change meaning (a typo fix) still changes the hash. Check the diff, confirm the translation needs no change, and stamp again. Record that this was a no-change stamp.

### 6. Run The Human Review Round

Decide the policy per language and write it down: "reviewed only" or "draft may be published, review follows". The second is a business choice with a quality risk. Make it the owner's decision, not a default.

Reviewers get the translation in a form they can edit (a document, a CAT tool, the JSON itself) and return a file. Take from that file only the content fields:

```
python3 scripts/blog_status.py apply-review --source <dir> --translations <dir> \
    --lang he --slug <slug> --reviewed <file.json> --reviewer "Name"
```

This is a dry run. It shows which fields the reviewer changed and which fields in their file were ignored. Add `--write` to save and mark the translation `reviewed`.

The intake refuses when:

- The translation is stale. Review of text for an old source is wasted. Update first.
- A content field came back empty.
- The HTML tag sequence of the body no longer equals the source.

The intake never takes structural fields from a reviewer's file. Reviewers work in tools that may change image links, dates or slugs without their knowing. Hash, slug, dates, images and categories always come from the source.

If a reviewer changes wording that is a term or a style rule, add it to the glossary or rules so the next draft follows it.

### 7. Give Each Article A Real URL Per Language

Each language version is its own page with its own address, served as complete HTML:

- Pattern: `/blog/<slug>` for the source language and `/<lang>/blog/<slug>` for others, or the pattern the site already uses. One pattern, no exceptions.
- The translated page must not be the source page with text swapped by script after load. Crawlers and link previews need the translated title, description and body in the HTML response.
- Decide once whether slugs are translated. Default: keep the same slug in all languages. It keeps pairing simple and links stable. Translated slugs can help in non-Latin markets but need a slug map, redirects and more care. If you translate slugs, the slug becomes a content field with its own uniqueness check.
- Never change a published URL without a redirect.

### 8. Set Metadata, Links And Images Per Language

For every language version of every article:

- `<html lang>` and `dir` for the language.
- `<title>` and meta description from the translated fields.
- Canonical: self-referencing. The translated page's canonical is its own URL, not the source article.
- hreflang: one entry per existing language version of this article, including itself, plus `x-default`. Only versions that exist. Reciprocal on every version.
- Open Graph and other social tags in the page's language, with `og:locale`.
- Structured data (`Article`) with `inLanguage`, translated headline and description.
- Image alt text translated. Images that contain text need a per-language image or a text-free image.
- Internal links in the body point to the same-language version when it exists, otherwise to the fallback from step 9. External links: prefer a same-language source if a good one exists, else keep and it is fine.
- Dates formatted for the locale. Read-time label translated.

Read `references/seo-per-language.md` for the head template and the hreflang rules with examples.

### 9. Decide The Fallback For Missing Translations

An article that does not exist in a language needs a defined behavior. Choose one and apply it consistently:

| Situation | Recommended behavior |
|---|---|
| Listing page in language B | Show only articles that exist in B. Do not show source-language cards with translated chrome |
| Reader switches language on an article with no version in B | Go to the blog listing in B, not to a 404 and not to the home page |
| Internal link in a B article to an article with no B version | Link to the source-language article and mark the link's language, for example "(in English)" translated into B |
| URL of a non-existing version is requested | 404, or redirect to the listing in B. Never serve the source text at the B URL |
| hreflang | List only versions that exist |

Serving source-language content at a translated URL creates duplicate content and a poor experience. Avoid it.

### 10. Build Listings, Filters, Feeds And Sitemaps Per Language

- Listing and category pages are built from the translation files of that language.
- Category and tag labels come from the shared label file. Hide a category in a language where it has no articles.
- Search, if any, indexes per language.
- Pagination counts differ per language. Build it per language.
- One feed per language, with the feed's language declared.
- Sitemap entries for every language version, with hreflang annotations or one sitemap per language.
- "Related articles" picks only from the same language.

### 11. Know What Is Not Translated

State this list in the project notes so nobody "fixes" it:

- Slugs and ids (unless decided otherwise in step 7).
- Code samples, commands, file names, API fields. Comments inside code may be translated if the team wants.
- Product and feature names on the do-not-translate list.
- Quotes from sources in another language: keep the original where it matters, or translate and mark it as a translation.
- Author names. Titles and bios are translated in the shared label file. Transliteration of names into another script is the author's decision.
- Screenshots of a source-language interface: keep them, or retake them if the product exists in that language.
- Comments from readers.
- Articles that only make sense in one market (a local event, a law of one country). Mark them `translate: false` in the source so the status report does not list them as missing.

### 12. Run Publishing Checks

Before each release, run the status report as a gate and go through `references/publishing-checklist.md`:

```
python3 scripts/blog_status.py status --source <dir> --translations <dir> --langs he,de \
    --fail-on stale,problem --json status.json
```

`--fail-on` sets which statuses give exit code 1. Under a "reviewed only" policy, the build must also exclude drafts from publication.

## Script Reference

`scripts/blog_status.py`, Python 3, standard library only, local files only.

| Command | What it does |
|---|---|
| `status --source DIR --translations DIR --langs a,b [--json FILE] [--fail-on missing,stale,problem]` | Prints one row per article and language with status and notes |
| `hash --source DIR --slug SLUG` | Prints the hash of the article's content fields |
| `stamp --source DIR --translations DIR --lang L --slug SLUG [--status draft]` | Writes the current source hash into the translation file |
| `apply-review --source DIR --translations DIR --lang L --slug SLUG --reviewed FILE --reviewer NAME [--write]` | Takes only content fields from the reviewer's file, checks, marks reviewed. Dry run without `--write` |

All commands accept `--fields` (default `title,summary,meta_description,image_alt,body_html`) and `--html-field` (default `body_html`). Use the same `--fields` value in every command, because it defines the hash.

## Rules That Must Hold

1. One source article, one translation file per language, paired by slug or id.
2. Structural fields exist once, in the source. A translation file holds content fields, the source hash and review data only.
3. The hash covers content fields only, and every translation records the hash it was made from.
4. Review intake takes content fields only and refuses stale, empty or structurally changed text.
5. An updated source never silently overwrites a reviewed translation. The reviewed text is the base for the update.
6. Every language version has its own URL, served as complete HTML, with a self-referencing canonical.
7. hreflang lists only versions that exist, and is reciprocal.
8. A listing page shows only articles that exist in its language.
9. The blog's language set is an explicit configuration value, independent of the site's.
10. Whether drafts may be published is a written decision by the owner, per language.
11. A machine draft is not described as reviewed. Status in the file is the single record of that.

## Output Format

Report status to the user like this:

```
Blog languages: en (source), he, de        Site languages: en, he, de, fr, es
Articles: 42 source

            reviewed  draft  stale  missing  not for translation
he             30       6      2       3            1
de             12      10      0      19            1

Stale: battery-care (he), torque-guide (he). Both were reviewed: update from the reviewed text.
Problems: choose-a-drill (de): summary is empty, body tags differ from the source.
Policy: he reviewed only. de drafts may be published.
Not checked: target-language keyword fit of titles, rendering of the he pages on a phone.
```

## Final Checklist

- [ ] Blog language set written in config and used by switcher, hreflang, listings and sitemap.
- [ ] Article fields split into content and structural, and documented.
- [ ] Glossary and style rules exist per language and are included in every draft.
- [ ] Every translation file has a source hash and a status.
- [ ] Status report shows no `stale` and no `problem` for what is being published.
- [ ] Review policy per language decided by the owner.
- [ ] Each language version: own URL, full HTML, title, description, self canonical, reciprocal hreflang, `lang` and `dir`.
- [ ] Alt text translated. No untranslated text inside images.
- [ ] Internal links go to the same language or the stated fallback.
- [ ] Listing, category, feed and sitemap per language list only existing versions.
- [ ] Switching language on an untranslated article lands on the listing in that language.
- [ ] A native reader has read at least a sample of published articles per language.

## Common Mistakes

- Giving the blog every language the site has, then leaving most of it untranslated or unreviewed.
- Translating in the browser from a data file, so every language shares one URL and search engines see one language.
- Canonical of the translated page pointing to the source article. The translation then drops out of the index.
- hreflang entries for versions that do not exist.
- Regenerating a reviewed translation from scratch after a small source edit.
- Accepting a reviewer's whole file, including a changed image link or date.
- Including dates or image URLs in the hash, so cosmetic changes mark everything stale.
- Listing pages that mix languages.
- Translating slugs halfway: some articles yes, some no, no redirect map.
- Treating "translated" as "done". The states are missing, stale, draft and reviewed, and only the last has had a person read it.

## Reference Files

- `references/article-format.md`: read when defining or migrating the article format. Fields, translation file format, body HTML rules, label file.
- `references/translation-prompt.md`: read when drafting translations with a model or briefing a translator. Prompt template and post-draft checks.
- `references/seo-per-language.md`: read when building page templates. Head template, canonical and hreflang rules, sitemap and feed notes.
- `references/publishing-checklist.md`: read before each release. The checks in order, with what a person must do.
- `references/worked-example.md`: read to see the flow with a fictional company, from new article to published translation and a later source edit.
