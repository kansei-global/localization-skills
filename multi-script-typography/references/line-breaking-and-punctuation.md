# Line Breaking, Hyphenation, Truncation, Numerals And Punctuation

## First Rule: Set `lang`

Browsers choose line-break rules, hyphenation dictionaries, quotation marks, glyph variants
and case mapping from the `lang` attribute. A page with the wrong `lang`, or an embedded
fragment in another language without its own `lang`, gets the wrong behavior even when the
CSS is right.

## CSS Properties And What They Do

| Property | Use |
|---|---|
| `overflow-wrap: break-word` | Break a long word only when it would overflow. Safe default for body text |
| `overflow-wrap: anywhere` | Same, and also lets the long word shrink the min-content size. Use for URLs, tokens, table cells |
| `word-break: normal` | Default rules per script |
| `word-break: keep-all` | No breaks inside CJK words. Use for Korean. For Chinese and Japanese it creates very long unbreakable runs, so avoid it there |
| `word-break: break-all` | Breaks any word anywhere. Do not use for prose in any language |
| `word-break: auto-phrase` | Phrase-aware breaks for Japanese where supported. Useful for headings |
| `line-break: strict` / `normal` / `loose` | How strictly CJK punctuation rules apply. `strict` for Japanese body text |
| `hyphens: auto` | Dictionary hyphenation. Needs correct `lang` and a dictionary in the browser for that language |
| `hyphens: manual` | Break only at soft hyphens (`&shy;`) |
| `hyphenate-limit-chars` | Minimum word length and characters before and after the break, where supported |
| `text-wrap: balance` | Even line lengths for short headings. Limited to a few lines |
| `text-wrap: pretty` | Avoids single-word last lines where supported |
| `white-space: nowrap` | Avoid on translated text unless overflow is handled |

## By Script

### Languages With Spaces And Long Words

German, Dutch, Finnish, Swedish, Hungarian, Turkish and others.

```css
:lang(de), :lang(nl), :lang(fi), :lang(sv), :lang(hu) {
  hyphens: auto;
  overflow-wrap: break-word;
}
h1, h2, h3, button, .label { hyphens: manual; }   /* no automatic hyphens in headings and controls */
```

- For known long words in headings and buttons, insert soft hyphens (`&shy;` or U+00AD) at
  sensible break points. Ask the translator to mark them.
- Check that the browser has a hyphenation dictionary for the language. If not, soft hyphens
  are the only reliable way.
- Do not hyphenate brand names.

### Chinese And Japanese

```css
:lang(ja) { line-break: strict; overflow-wrap: anywhere; }
:lang(zh) { line-break: normal; overflow-wrap: anywhere; }
```

- Lines break between most characters. Certain characters may not start a line (closing
  brackets, periods, commas, small kana, the long-vowel mark) or end a line (opening brackets).
- Do not insert spaces or `<br>` in the middle of sentences to shape lines. Use `<wbr>` or
  phrase-aware breaking for headings when a reader of the language has marked the phrases.
- Latin words inside CJK text break like Latin words. A long URL needs `overflow-wrap`.
- Avoid orphaned single characters on the last line of headings. `text-wrap: balance` helps.

### Korean

```css
:lang(ko) { word-break: keep-all; overflow-wrap: anywhere; }
```

Korean uses spaces. Breaking inside a word is allowed by default rules but reads poorly.

### Thai, Lao, Khmer, Burmese

- No spaces between words. The browser segments with a dictionary. Quality differs by
  browser and operating system, and names and new words break badly.
- For fixed UI strings and headings, ask a native reader to mark allowed break points and
  insert zero-width spaces (U+200B) or `<wbr>`.
- For dynamic text, `Intl.Segmenter(locale, { granularity: "word" })` can find boundaries.
- Never use `word-break: break-all`. It splits a base letter from its marks visually.

### Arabic, Hebrew, Indic Scripts

- These use spaces. Default breaking works.
- No hyphenation in Arabic and Hebrew. Do not set `hyphens: auto` globally. Scope it.
- Long unbroken tokens are usually Latin (URLs, emails). Give them `overflow-wrap: anywhere`.

## Non-Breaking Characters

| Character | Code point | Use |
|---|---|---|
| No-break space | U+00A0 | Between a number and its unit, in names, before some French punctuation |
| Narrow no-break space | U+202F | French punctuation spacing, thousands separator in some locales |
| Word joiner | U+2060 | Forbid a break without adding space |
| Zero-width space | U+200B | Allow a break without visible space |
| Soft hyphen | U+00AD | Allow a hyphenated break |
| Non-breaking hyphen | U+2011 | A hyphen that must not break (part numbers, phone parts) |

Locale formatters output some of these. A formatted number or date may contain U+00A0 or
U+202F. Do not compare such strings with hand-typed spaces in tests.

## Truncation

Order of preference:

1. Do not truncate. Let the text wrap.
2. CSS single line: `overflow: hidden; text-overflow: ellipsis; white-space: nowrap`. The
   ellipsis appears at the reading end for the element's direction.
3. CSS multi-line: `line-clamp` (with the prefixed form where needed).
4. In code, by grapheme:

```js
function truncate(text, max, locale) {
  const seg = new Intl.Segmenter(locale, { granularity: "grapheme" });
  const parts = Array.from(seg.segment(text), (s) => s.segment);
  return parts.length <= max ? text : parts.slice(0, max - 1).join("") + "\u2026";
}
```

Rules:

- Never cut with `substring` or `slice` on the raw string. It splits surrogate pairs,
  combining marks, Indic clusters, Thai marks and emoji sequences.
- Character limits are not width limits. Twenty CJK characters are about as wide as forty
  Latin letters.
- When truncating, keep the full text reachable (title, tooltip, expanded view) and in the
  accessible name.
- Prefer truncating in the middle for file names and identifiers, by grapheme, with the
  result isolated for direction.
- Do not truncate inside a word in Thai or CJK headings where a phrase boundary is near.

## Numerals

| Locale group | Digits | Note |
|---|---|---|
| Most locales | Western digits 0 to 9 | |
| Arabic, by region | Western or Arabic-Indic | Gulf and Egypt often Arabic-Indic in formal text, North Africa Western. Products often choose Western digits everywhere. Decide per market |
| Persian, Urdu | Extended Arabic-Indic | Shapes of 4, 5 and 6 differ from Arabic |
| Hindi, Marathi, Bengali, others | Western in most digital products | Native digits appear in formal or traditional contexts |
| Thai | Western in most products | Thai digits in official documents |
| Chinese, Japanese | Western in UI | Han numerals in dates, prices and formal text by convention |

- Set the numbering system explicitly: `new Intl.NumberFormat("ar-SA-u-nu-latn")` or
  `"ar-SA-u-nu-arab"`. Defaults differ between locales and can change between data versions.
- Grouping and decimal separators differ: `1,234.56`, `1.234,56`, `1 234,56`, and the Indian
  grouping `12,34,567`. Never build them by hand.
- Use `font-variant-numeric: tabular-nums` in tables and timers, and check the font has them
  in every script font.
- Check that digits from the Latin font and the script font match in height when both can
  appear on a line.

## Quotation Marks By Locale

Common primary and secondary marks. Publishers vary. Translators decide in running text.

| Locale | Primary | Secondary |
|---|---|---|
| English (US) | “ ” | ‘ ’ |
| English (UK) | ‘ ’ | “ ” |
| German | „ “ | ‚ ‘ |
| French | « » with inner no-break spaces | “ ” |
| Spanish, Italian, Portuguese (Portugal) | « » | “ ” |
| Portuguese (Brazil) | “ ” | ‘ ’ |
| Dutch | “ ” or ‘ ’ | ‘ ’ |
| Polish, Czech | „ ” (Polish), „ “ (Czech) | varies |
| Russian, Ukrainian | « » | „ “ |
| Swedish, Finnish | ” ” | ’ ’ |
| Greek | « » | “ ” |
| Hebrew | “ ” or „ ” | ‘ ’ |
| Arabic | « » or “ ” | ‘ ’ |
| Japanese | 「 」 | 『 』 |
| Chinese (Simplified) | “ ” | ‘ ’ |
| Chinese (Traditional) | 「 」 | 『 』 |
| Korean | “ ” | ‘ ’ |

In HTML, `<q>` with a correct `lang` and `quotes: auto` uses the locale's marks in current
browsers. For generated quotes in CSS use `content: open-quote`.

## Punctuation Differences That Affect UI

| Locale | Difference |
|---|---|
| French | A narrow no-break space before the colon, semicolon, question mark and exclamation mark, and inside guillemets. A label such as "Name:" gains a space |
| Spanish | Inverted question and exclamation marks open the sentence |
| Greek | The question mark looks like a semicolon. The raised dot serves as a semicolon |
| Arabic, Persian, Urdu | Own comma, semicolon and question mark. Percent sign may differ |
| Hindi and related | The danda ends a sentence |
| Thai | Usually no period at the end of a sentence. A space separates sentences |
| Chinese, Japanese | Full-width comma, period, colon, brackets. The ideographic comma separates list items. No space after punctuation |
| Armenian, Ethiopic and others | Own sentence punctuation |
| Many European locales | Decimal comma. A list of numbers then needs semicolons |
| German, Russian and others | Range and sentence dashes follow local rules (the characters U+2013 and U+2014, with or without spaces). Leave them to the translator |

Rules for UI code:

- Do not append punctuation in code ("label" + ":"). Put the full string, punctuation
  included, in the translation.
- Do not build lists with ", " in code. Use `Intl.ListFormat`.
- Do not add an ellipsis as three periods in code. Use the string from the translation, which
  can carry the single ellipsis character or the CJK form.
- Do not strip or normalize "unusual" spaces in translated strings.
- Capitalization rules belong to the language. German capitalizes nouns. Many languages use
  sentence case for headings. Do not apply title case with code or CSS.

## Mixed-Script Lines

- Give the block one explicit unitless `line-height`. An inline run in a font with taller
  metrics otherwise pushes its line apart from the others.
- For inline elements with a different font (code, a quoted foreign phrase), set
  `line-height: 0` on small inline boxes or keep `vertical-align: baseline` and equalize with
  `font-size-adjust` where supported.
- Scripts sit on different baselines (Latin on the alphabetic baseline, Devanagari hangs from
  a headline, Han is centered in its cell). Fonts handle this in running text. Problems show
  in single-line components: vertically centered text in buttons and badges may look off
  center in one script. Check and correct with padding per language, not with fixed heights.
- Mark foreign phrases with `lang` so they get the right font, quotes and breaking.
- Keep a number and its unit together with a no-break space, and isolate them for direction
  when the surrounding text is RTL.
