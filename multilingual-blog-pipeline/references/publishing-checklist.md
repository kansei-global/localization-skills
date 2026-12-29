# Publishing Checklist

Run in this order for each release that adds or changes translated articles. Items marked (person) cannot be done by a script.

## A. Status Gate

```
python3 scripts/blog_status.py status --source <dir> --translations <dir> --langs <a,b> \
    --fail-on stale,problem --json status.json
```

- [ ] Exit code 0.
- [ ] Every article to be published is `reviewed`, or `draft` in a language whose written policy allows drafts.
- [ ] `orphan` rows are handled: removed, or redirected.
- [ ] `missing` rows are known and accepted, or marked `translate: false` in the source.

## B. Content Checks Per New Or Changed Translation

- [ ] No forbidden terms (scan).
- [ ] Do-not-translate names intact.
- [ ] No leftover source-language text in headings, lists, captions, alt text, table cells.
- [ ] Title and meta description within length guides and not identical to each other.
- [ ] Numbers, dates, units and currency follow the language's rules.
- [ ] Internal links point to the same language or to the stated fallback with a language mark.
- [ ] (person) A native reader read the article, for a `reviewed` status.

## C. Page Checks Per Language Version

Fetch the built page without running scripts and check the HTML:

- [ ] `<html lang>` and `dir` correct.
- [ ] `<title>` and meta description translated.
- [ ] Canonical is the page's own absolute URL.
- [ ] hreflang set lists exactly the versions that exist, plus `x-default`, and the other versions list this one.
- [ ] Open Graph title, description, URL and locale are this language's.
- [ ] Structured data has `inLanguage` and the translated headline.
- [ ] Body text is in the HTML response.
- [ ] Image alt text translated.

## D. Listing And Navigation Checks Per Language

- [ ] The listing shows the new article with translated title and summary, and shows no article from another language.
- [ ] Category filters show only categories that have articles in this language, with translated labels.
- [ ] Pagination works with this language's article count.
- [ ] Related articles are from the same language.
- [ ] Language switcher on the article goes to the same article in the other language.
- [ ] Language switcher on an article with no version in the other language goes to that language's listing.
- [ ] Site pages in languages without a blog behave as decided (blog link hidden or pointing to the fallback language).

## E. Feed And Sitemap

- [ ] The language's feed contains the new article with the right URL.
- [ ] The sitemap contains every published version and no unpublished draft.

## F. Visual Read (person)

- [ ] Open the article on a phone and a desktop in each language.
- [ ] RTL languages: headings, lists, quotes, tables and code blocks align correctly. Code blocks stay left to right. Mixed-direction lines read correctly. See the `rtl-ltr-bidi` skill.
- [ ] Long words do not overflow cards or the title area (German, Finnish and similar).
- [ ] Fonts render the script, with no boxes or fallback mid-word.

## G. After Publishing

- [ ] Request the live URL of each new version and confirm status 200 and the translated title.
- [ ] Record what was published: slug, language, status (`reviewed` or `draft`), reviewer, date.
- [ ] If a reviewer changed terms or style, the glossary and rules files are updated.

## What To Say In The Release Note

State facts in three groups: published and reviewed, published as draft, and not checked. Example:

```
Published reviewed: he: choose-a-cordless-drill, battery-care
Published as draft (policy allows): de: choose-a-cordless-drill
Not published: de: battery-care (missing)
Not checked: phone rendering of the de pages
```
