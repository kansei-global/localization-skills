# Worked Example: Northwind Tools

Northwind Tools is an invented seller of cordless tools at example.com. The site is in English, Hebrew, German, French and Spanish. The blog has 42 English articles.

## Decisions

| Question | Decision |
|---|---|
| Blog languages | English (source), Hebrew, German. Not French or Spanish, whatever the site has |
| Scope | Hebrew: all articles. German: the 20 guides with the most traffic |
| Review policy | Hebrew: reviewed only. German: drafts may be published, review within two weeks (owner's decision, written in the project notes) |
| URLs | `/blog/<slug>`, `/he/blog/<slug>`, `/de/blog/<slug>`, same slug everywhere |
| French and Spanish site pages | The blog link is hidden in those languages |
| Fallback | Switching language on an untranslated article goes to the listing in that language |

`blog_languages = ["en", "he", "de"]` is one config value. The switcher, hreflang, listings and sitemap all read it.

## A New Article

1. The author publishes `choose-a-cordless-drill` in English. The source file has the five content fields and the structural fields.

2. Status:

```
slug                     lang  status
choose-a-cordless-drill  he    missing
choose-a-cordless-drill  de    missing
```

3. Drafts are made with the prompt template, the Hebrew and German rules files and the glossary. Each result is saved as `translations/<lang>/choose-a-cordless-drill.json` with status `draft`, then stamped:

```
python3 scripts/blog_status.py stamp --source articles --translations translations --lang he --slug choose-a-cordless-drill
```

4. Status now shows `draft` for Hebrew. For German it shows `draft` with a note: `problem: summary is empty; body_html: tags differ from the source`. The German draft dropped a heading. It is drafted again, not sent to review.

5. German passes and is published as a draft under the German policy. Hebrew waits.

6. The Hebrew reviewer edits the text in a document tool and returns a JSON export. The export also contains a changed `hero_image` link and a `date`, which the tool added.

```
python3 scripts/blog_status.py apply-review --source articles --translations translations \
    --lang he --slug choose-a-cordless-drill --reviewed returned/he.json --reviewer "Dana Levi"
```

Dry run output:

```
fields changed by the reviewer: title
fields in the reviewed file that were NOT taken (not content fields): date, hero_image
dry run: nothing written. Add --write to save and mark as reviewed.
```

With `--write` the title is saved and the status becomes `reviewed`. The image link and date in the reviewer's file never reach the site.

7. The reviewer had replaced one term throughout. It is added to the Hebrew glossary so the next draft uses it.

8. The Hebrew page is built at `/he/blog/choose-a-cordless-drill` with `lang="he" dir="rtl"`, its own canonical, and hreflang entries for `en`, `he`, `de` and `x-default`.

## A Later Source Edit

Three weeks later the author adds a paragraph about battery size to the English article.

```
slug                     lang  status  notes
choose-a-cordless-drill  he    stale   translated from source a33e..., source is now 7c1f...; was reviewed by Dana Levi: keep that text as the base for the update
choose-a-cordless-drill  de    stale   translated from source a33e..., source is now 7c1f...
```

- Hebrew: the translator receives the old English, the new English and the reviewed Hebrew, and translates only the new paragraph into the reviewed text. The file is stamped as `draft`, and the reviewer reads the new paragraph only. After `apply-review --write` it is `reviewed` again.
- German: same update. It stays `draft`.

The release gate `--fail-on stale,problem` blocked publishing until both were updated, so the English and translated versions never disagreed in public.

## An Article Not For Translation

`spring-fair-2027` announces a local trade fair. Its source has `"translate": false`. The build skips it for Hebrew and German, and the status report shows it as `excluded` instead of `missing`.

## What Was Not Automated

- Choosing the Hebrew and German titles with local search habits in mind.
- The reviewer's reading.
- Looking at the Hebrew page on a phone.
- The owner's decision that German drafts may be public.
