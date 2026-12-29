# Check Catalog

For each check of `verify_static.py`: what it compares, usual causes of a failure, the fix, known false alarms. The last section shows how to make each check fail on purpose.

## Kit Checks

Run when the folder given by `--l10n` (default: the folder of the config) holds a kit folder for the source locale and for the checked locale.

| Check | Compares | Usual cause | Fix |
|---|---|---|---|
| Every unit is translated | Ids of the source kit against the locale kit. A unit marked `data-l10n-state="new"` counts as missing. | Source changed after the last translation round. A file was not returned. | Send the missing units out, apply the return, build. |
| No translation of a source text that changed since | `data-l10n-hash` of the translation against the current source hash. | A unit with an explicit id was reworded. A returned file was translated from an old export. | Review the unit against the new source and apply it again. `--allow-stale` turns this into a warning for a preview. |
| No ids that the source no longer has (warning) | Ids in the locale kit that the source kit lacks. Extra plural forms are exempt. | The target kit was not re-synced after a source change. | Re-sync the target kit with its apply step. |
| No empty translation | Visible text of each translated unit. | A unit was cleared by mistake. | Translate it. |
| Placeholders intact | The list of placeholders in source and translation. For plural forms the translation may have fewer, never others. | Translator dropped or retyped `{name}`. A space was put inside braces. A percent sign format was changed. | Restore the placeholder exactly. |
| Do-not-translate spans intact | The texts inside protection spans. | A product name was translated or respelled. A span was deleted with its text. | Restore the protected text. If the name really has a local form, that is a decision for the owner and a config change. |
| Inline graphic markers intact | The numbers of `data-ph` markers. | An icon marker was deleted or pasted twice. | Restore each marker once. |
| No script or frame tags | `script`, `iframe`, `object`, `embed` in a translation. | Pasted content from a web page. A hostile or careless edit. | Remove. Treat the file as untrusted and look at the rest of it. |
| No unit identical to the source text | Visible text of source and translation, for units with at least `--min-words` translatable words. | The unit was skipped. A tool copied source to target. | Translate, or add the id to the allow file if it is meant to stay. |

False alarms: identical text is legitimate for international terms and for closely related languages. Short units are exempt by the word limit. Raise `--min-words` rather than allowing dozens of entries.

## Site Checks

Run on the built folder. They compare each locale page with the source page of the same path.

| Check | Compares | Usual cause | Fix |
|---|---|---|---|
| Every page exists | Source pages against files under the locale prefix. | A new source page was added and the locale not rebuilt. The page list of the build is out of date. | Rebuild. Add the page to the build. |
| `lang` and `dir` | `<html lang>` and `<html dir>` against the config. A missing `dir` counts as `ltr`. | Page copied by hand. Template without the attributes. | Let the build set both from the config. |
| Canonical | The canonical link against the page's own URL in its locale. | Canonical copied from the source page, which tells search engines the translation is a duplicate. | Generate it per locale. |
| Hreflang | The set of `hreflang` links against the published locales plus `x-default`, on the locale page and on the source page. | A locale was published without rebuilding the others. Links typed by hand. | Generate the set from the config on every version, rebuild all locales together. |
| Unpublished locale is noindex | `meta robots` on pages of a locale with `"published": false`. | Preview build served without protection. | Add `noindex` in the build for unpublished locales. |
| Links stay inside the locale | Internal `a`, `area` and `form` targets. Fails when the target is outside the locale prefix and the same path exists inside it. | A hardcoded absolute link in a translated unit. A link added by script. A link the build does not rewrite. | Fix the link in the source or the kit, or extend the rewrite. |
| No broken internal links | Every internal `href`, `src`, `action`, `poster` against files in the build. | Relative asset paths that no longer resolve under the locale prefix. A language link to a locale that was not built. | Use root-absolute asset paths. Build all linked locales into the same folder. |
| No source-language text left | Each text node and text attribute of the source page against those of the locale page. Fails on an exact match with at least `--min-words` translatable words. | A unit was not extracted (new element type, new attribute). A string was added to the page after the export. | Export again, translate, build. Or allow the text. |
| Do-not-translate terms still present | Count of each literal `dnt` term in visible text, source page against locale page. Zero in the locale is a failure, fewer is a warning. | The name was translated or transliterated. A section holding it was removed for the market (then the warning is expected). | Restore the name. Accept the warning when the removal is intended. |
| Placeholders still present | Placeholders visible on the source page against the locale page. | A merge field was translated or lost in a template. | Restore it. |
| Forbidden text absent | Each entry of `forbidden` (config, per locale, and `--forbid`), case-insensitive, in visible text and text attributes. | A banned word came back from an old translation memory. A wrong brand spelling. | Fix in the kit, and in the translator's memory, or it returns with the next delivery. |
| No kit markup left | `l10n-dnt` or `l10n-ph` classes and state marks in built pages. | The build did not unwrap the protection markup. | Fix the build step. |
| Built pages are newer than source and kit | File times, when `--src` is given. | The build was not run after an edit. | Build. |
| Sitemap lists the locale pages | `<loc>` entries of `sitemap.xml` against indexable pages of published locales. | The sitemap is written by hand or by a step that does not know the new locale. | Generate the sitemap from the locale list. |

False alarms and limits:

- "No source text left" compares text nodes. A sentence that is translated but contains an untranslated sub-phrase in its own tag is caught only if that phrase has enough words. Text inserted by scripts after load is not seen here. The browser check sees it.
- Text inside `translate="no"`, `code` and `pre` is ignored on purpose.
- File times are unreliable after a fresh checkout or a copy. If the freshness check fails right after a clone, rebuild and run again.
- The link checks treat a path as existing when the file, or an `index.html` in a folder of that name, is in the build. Server-side redirects are not known to the checker.
- Terms given as regular expressions in `dnt` are not counted on pages.

## Self Test: Make Each Check Fail

Work on a copy of the build and of the kits. Never break the real ones.

| To prove this check | Do this to the copy |
|---|---|
| Every unit is translated | Add `data-l10n-state="new"` to one unit of the locale kit. |
| Changed source | Change one `data-l10n-hash` in the locale kit. |
| Empty translation | Delete the content of one unit. |
| Placeholders intact | Remove `{n}` from one translated string. |
| Do-not-translate spans | Change the text inside one protection span. |
| Page exists | Delete one page under the locale prefix. |
| `lang` and `dir` | Remove `dir="rtl"` from one page. |
| Canonical | Point one canonical at the source URL. |
| Hreflang | Delete one `hreflang` line from one page. |
| Links stay inside | Change one `/xx/pricing/` link to `/pricing/`. |
| Broken links | Add a link to `/xx/missing/`. |
| Source text left | Put one source sentence back into a locale page. |
| Do-not-translate terms | Replace a product name on a locale page with a translation. |
| Forbidden text | Add one forbidden term to a locale page. |
| Sitemap | Delete one locale URL from the sitemap. |
| Overflow (browser) | Add `<p style="white-space:nowrap;width:900px">` with long text to a locale page. |

Run the checker on the copy. Each change must produce its FAIL line and exit code 1. If one does not, the check is not looking at your site the way you think: wrong folder, wrong prefix, pages excluded by the config.
