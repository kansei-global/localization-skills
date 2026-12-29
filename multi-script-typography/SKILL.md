---
name: multi-script-typography
description: Sets up typography that works across writing systems, including Latin, Cyrillic, Greek, Hebrew, Arabic, Devanagari, Thai, Chinese, Japanese and Korean. Covers fonts with real glyph coverage, fallback stacks per script, unicode-range and subsetting, size and line-height adjustments per script, text expansion by language, where letter-spacing, uppercase, italic and bold do not apply, line breaking and hyphenation, truncation, numerals, punctuation and quotes per locale, mixed-script lines, clipped marks, and font loading. Includes an HTML specimen page to test every target language side by side. Use when the user says "our font does not support Arabic", "text looks wrong in Japanese", "choose fonts for these languages", "letters are cut off in Thai", "German text overflows the buttons", "set up font fallbacks", "tofu boxes", or "typography for a multilingual site".
license: MIT
---

# Multi-Script Typography

## What This Skill Produces

- A font plan: for each target language, the font used, what it covers, and the fallback stack.
- CSS: `@font-face` rules with `unicode-range`, per-script stacks, and per-language adjustments
  for size, line height, emphasis, spacing and line breaking.
- A filled-in specimen page (`assets/specimen.html`) that shows every target language with
  headings, body text, controls, truncation, numerals and mixed-script lines.
- A list of design rules that change per script, and the items that need a native reader.

## When To Use It

Use it when a product adds a language in a new script, when a brand font lacks coverage, when
translated text overflows, clips or wraps badly, or when a design system needs typography
tokens that hold for all its languages.

Do not use it for layout mirroring (see the `rtl-ltr-bidi` skill) or for date, number and
currency rules as business logic (see the `locale-commerce-rules` skill). This skill assumes
horizontal text on the web. Print and vertical text need extra work that is not covered here.

## What To Find First

1. Target languages with region and script, as language tags: `sr-Latn` and `sr-Cyrl` differ,
   `zh-Hans` and `zh-Hant` differ, `ur` and `ar` share a script but not a preferred style.
2. The current fonts: families, weights and styles in use, file formats, and the license.
   Check that the license allows web embedding and subsetting.
3. What each font file really covers. Do not trust a marketing page. Inspect the file, for
   example with a font inspection tool such as fontTools (`ttx`, `pyftsubset`) or `fc-query`.
4. Where text appears: body copy, headings, dense tables, buttons with fixed sizes, inputs,
   emails, generated images, PDFs.
5. Design constraints that assume Latin: uppercase labels, letter-spaced headings, italic
   emphasis, fixed heights, single-line truncation, justified text.
6. Performance budget and the browsers and operating systems the audience uses.
7. Whether native readers are available to judge each script. Typography quality in a script
   you cannot read cannot be verified by looking at it.

## Workflow

### Step 1. List Scripts, Not Only Languages

Group the target languages by script and note the special needs of each language inside the
group. Read `references/script-profiles.md` for the per-script rules and typical pitfalls.

### Step 2. Check Real Coverage

For each font and each language, confirm:

- Every letter of the language, including the less common ones (Romanian comma-below letters,
  Turkish dotted and dotless i, Vietnamese stacked diacritics, Polish and Czech accents).
- Punctuation and symbols used in that locale: quotes, the currency sign, the percent sign,
  the list separator, script-specific punctuation (Arabic comma and question mark, CJK
  full-width punctuation, the Devanagari danda).
- Digits, if the locale uses its own digit set.
- Shaping tables for scripts that need them (Arabic, Devanagari, Thai and others). A font can
  hold the characters and still lack the rules that join or position them.
- The weights and styles the design uses. One missing weight means a synthesized one.

Missing glyphs show as empty boxes ("tofu") or silently come from another font, which makes
single letters look heavier or lighter than their neighbors. Both count as failures.

### Step 3. Choose A Font Per Script

Defaults:

- Keep the brand font for the scripts it truly covers.
- For other scripts choose a companion by matching apparent size, stroke weight, contrast and
  tone next to the brand font at body size. A shared family name is no guarantee of a match,
  and a different family can match well.
- Prefer families designed for the script by people who read it. Large multi-script families
  (for example Noto or IBM Plex) are a safe baseline.
- For Chinese, Japanese and Korean body text, default to system fonts. Web fonts for these
  scripts are very large. Use a web font only for short headings, or with a sliced delivery
  setup.
- Record the decision per language in the font plan table (see Output Format).

### Step 4. Build Fallback Stacks Per Script

Read `references/fonts-fallback-and-loading.md` for stacks by platform, `unicode-range`
recipes, subsetting rules and loading strategy.

Key rules:

- A font stack is resolved per character. The first font that has the glyph wins. Order
  decides which font draws shared characters such as digits, spaces, periods and brackets.
- For an RTL or Indic language, decide deliberately whether Latin letters and digits come
  from the brand Latin font or from the script font. Mixed sources for punctuation in one
  sentence look uneven.
- Set stacks per language with `:lang()`, not one global list. This matters most for Han
  characters: Japanese, Simplified Chinese, Traditional Chinese and Korean share code points
  but need different glyph shapes. The right `lang` attribute plus a language-specific stack
  selects them.
- End every stack with a generic family.

```css
:root            { --font-body: "Brand Sans", system-ui, "Segoe UI", Roboto, sans-serif; }
:lang(ar)        { --font-body: "Brand Arabic", "Segoe UI", "Geeza Pro", "Noto Sans Arabic", Tahoma, sans-serif; }
:lang(ja)        { --font-body: "Brand Sans", "Hiragino Sans", "Yu Gothic UI", "Noto Sans JP", Meiryo, sans-serif; }
:lang(zh-Hans)   { --font-body: "Brand Sans", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; }
body             { font-family: var(--font-body); }
```

### Step 5. Adjust Size And Line Height Per Script

The same pixel size does not look the same across scripts. Start from these defaults, then
tune on the specimen with a native reader.

| Script | Body size vs Latin | Body line height | Heading line height |
|---|---|---|---|
| Latin, Cyrillic, Greek | 100% | 1.4 to 1.6 | 1.1 to 1.25 |
| Vietnamese (Latin with stacked marks) | 100% | 1.5 to 1.7 | 1.25 to 1.4 |
| Hebrew | 100 to 110% | 1.5 to 1.7 | 1.2 to 1.35 |
| Arabic, Persian, Urdu | 105 to 120% | 1.6 to 1.9 | 1.35 to 1.6 |
| Devanagari and other Indic scripts | 100 to 115% | 1.6 to 1.9 | 1.35 to 1.6 |
| Thai, Lao, Khmer, Burmese | 100 to 115% | 1.6 to 1.9 | 1.4 to 1.6 |
| Chinese, Japanese, Korean | 100% (avoid below 12px) | 1.6 to 1.8 | 1.3 to 1.5 |

Apply with tokens so components do not hard-code numbers:

```css
:root     { --text-scale: 1;   --lh-body: 1.5;  --lh-heading: 1.2; }
:lang(ar) { --text-scale: 1.1; --lh-body: 1.75; --lh-heading: 1.45; }
:lang(th) { --text-scale: 1.05; --lh-body: 1.8; --lh-heading: 1.5; }
:lang(ja) { --lh-body: 1.75; --lh-heading: 1.4; }
body      { font-size: calc(1rem * var(--text-scale)); line-height: var(--lh-body); }
h1, h2, h3 { line-height: var(--lh-heading); }
```

Line length: about 45 to 75 characters per line for alphabetic scripts, about 25 to 40 for
CJK.

### Step 6. Remove Latin-Only Styling Where It Does Not Apply

| Styling | Problem | What to do |
|---|---|---|
| `letter-spacing` | Breaks joins in Arabic script, splits the headline in Devanagari, misplaces marks in Thai | Reset to `normal` for those languages. Use it sparingly elsewhere |
| `text-transform: uppercase` | No effect in scripts without case. Wrong results without the right `lang` (Turkish i, German sharp s, Greek accents) | Scope to languages with case. Always set `lang` |
| Italic | No italic tradition in CJK, Hebrew, Arabic, Thai, Indic scripts. Browsers fake a slant | Use weight, color or a script-specific emphasis style. Set `font-synthesis: none` or `font-synthesis-style: none` |
| Bold | Missing weights get a synthetic smear, worst on dense glyphs | Ship the real weight or choose another emphasis. Check small sizes |
| Underline | Cuts through descenders, Arabic dots, Thai and Indic marks below the line | `text-underline-offset`, `text-decoration-skip-ink: auto`, or another link style |
| Justified text | Rivers in languages with long words, poor results in Arabic and Thai in browsers | Use `text-align: start` unless tested per language |
| Small caps, all-caps tracking, drop caps | Latin conventions | Limit to languages with case |

```css
:lang(ar), :lang(fa), :lang(ur), :lang(hi), :lang(th) { letter-spacing: normal; }
:lang(ar), :lang(he), :lang(ja), :lang(zh), :lang(ko), :lang(th), :lang(hi) { font-synthesis: none; }
:lang(ja) em, :lang(zh) em, :lang(ko) em { font-style: normal; text-emphasis: filled dot; }
```

`:lang(zh)` matches `zh-Hans` and `zh-Hant`. `:lang(ar)` matches `ar-EG`.

### Step 7. Plan For Expansion And Contraction

Read `references/text-expansion.md` for the table by language and by string length.

Rules:

- Short strings grow the most. A one-word button can double. Design controls to grow: no
  fixed widths, allow wrapping, set `min-width` not `width`.
- Contraction also needs care. Chinese, Japanese and Korean strings are short in character
  count but each glyph is wide and tall, and a two-character button can look lost.
- Measure with the specimen. It reports the rendered width of each sample against the
  source language.
- Test early with pseudo-localization (see the `pseudo-localization` skill).

### Step 8. Line Breaking, Hyphenation And Truncation

Read `references/line-breaking-and-punctuation.md` for rules by script, CSS recipes and the
punctuation and quotes table by locale.

Defaults:

- Set `lang` correctly everywhere. Line breaking, hyphenation, quotes and font selection all
  key off it.
- Latin languages with long compounds (German, Dutch, Finnish, Swedish): `hyphens: auto` on
  body text plus `overflow-wrap: break-word` as a safety net. Never `word-break: break-all`.
- Chinese and Japanese: lines may break between most characters. Use `line-break: strict` to
  keep punctuation rules. Do not add spaces to force breaks.
- Korean: `word-break: keep-all` so lines break at spaces, with `overflow-wrap: anywhere`.
- Thai, Lao, Khmer, Burmese: no spaces between words. Browsers break with a dictionary.
  Check results with a native reader and add zero-width spaces or `<wbr>` where needed.
- Truncation: avoid it for translated text where possible. When needed, use CSS
  (`text-overflow: ellipsis`, `line-clamp`), which respects characters. In code, cut by
  grapheme with `Intl.Segmenter`, never by string index.

### Step 9. Numerals, Punctuation And Quotes

- Format numbers and dates with `Intl` and the locale, never by hand.
- Decide the digit set per locale on purpose. Arabic, Persian, Hindi, Bengali and Thai
  locales can use native digits or Western digits. The choice depends on the market and the
  content type. Set it explicitly with a numbering-system extension such as `ar-EG-u-nu-latn`.
- Use `font-variant-numeric: tabular-nums` for columns of numbers. Check that the script font
  and the Latin font have digits of matching height and weight.
- Use the locale's quotation marks and punctuation spacing. In HTML, `<q>` with the right
  `lang` picks quotes by locale in current browsers.
- Leave punctuation choices in running text to translators. Fix only what the UI adds.

### Step 10. Protect Vertical Metrics

Stacked marks need room above and below the line.

- No `line-height: 1` and no `overflow: hidden` on text containers that hold translated text.
- No fixed heights on buttons, inputs, tabs and table rows. Use padding and `min-height`.
- Give every text block an explicit unitless `line-height`. Fallback fonts with different
  metrics otherwise change line spacing from line to line in mixed-script text.
- Test with strings that stack marks: Vietnamese capitals with two accents, Thai with tone
  marks over vowels, Arabic with vowel marks, Devanagari with marks above and below.
- Use `ascent-override`, `descent-override` and `size-adjust` on fallback `@font-face` rules
  to reduce jumps when the web font loads.

### Step 11. Load Fonts Efficiently

- WOFF2, self-hosted where possible, one `@font-face` per script subset with `unicode-range`.
  The browser downloads a subset only when the page uses a character in its range.
- Preload only the one or two files needed for the current page language.
- `font-display: swap` for text fonts. `optional` for decorative ones.
- Never subset a shaping script by "characters used on the site". Keep the whole script
  block and its layout tables.
- Set a size budget per language and check it.

### Step 12. Build The Specimen And Review

1. Copy `assets/specimen.html`. Put the real stacks in `SPECIMEN.fonts`, the adjustments in
   `SPECIMEN.adjust`, and real product strings in `SPECIMEN.languages`.
2. Open it in each supported browser and operating system. Fallback fonts differ per system.
3. Use the toggles: line boxes, tight line height, adjustments off. Look for clipped marks,
   tofu, uneven weight inside a line, bad breaks, overflow in the narrow box, and controls
   whose width passes the layout limit.
4. Read the width table. Flag anything that the layout cannot absorb.
5. Ask a native reader per script to review and record their comments.
6. Fix, then repeat for the changed languages.

The specimen makes no network calls. Fonts named in the stacks must be installed or declared
with `@font-face` using local files.

## Rules That Must Hold

1. Every element with text has a correct `lang`, inherited or explicit.
2. No tofu and no unplanned fallback in any target language.
3. No synthesized bold or italic in scripts where the font lacks them.
4. No `letter-spacing` on joined scripts. No uppercase styling that depends on case in
   scripts without case.
5. No fixed heights or widths on containers of translated text.
6. Strings are never cut by index in code.
7. Shaping scripts are never subset below the full script block with layout tables.
8. Font licenses allow the planned use.
9. Per-script adjustments live in tokens keyed by language, not in component overrides.
10. A script nobody on the team can read is reviewed by a native reader before release, or
    the report says that it was not.

## Output Format

Deliver:

1. Font plan table:

| Language tag | Script | Font (weights) | Source | Fallback stack | Size scale | Line height body / heading | Notes |
|---|---|---|---|---|---|---|---|

2. CSS: `@font-face` rules, stack variables, `:lang()` adjustments.
3. Rules that change per script (emphasis, case, spacing, breaking), as a short list for
   designers and developers.
4. The filled specimen file and where it was opened (browser, operating system).
5. Review record: who read which language, findings, what remains open.

## Worked Example

Acme Health runs a patient portal in English and adds German, Arabic, Thai and Japanese. The
brand font covers Latin only.

- Coverage check: the brand font has the German letters. It has no Arabic, Thai or Japanese.
- Font plan: brand font for English and German. A companion Arabic family in two real
  weights, self-hosted, chosen with an Arabic-reading designer. A Thai family with looped
  letterforms for body text. System fonts for Japanese.
- Stacks set with `:lang()`. In Arabic the Arabic font is listed first, so digits and
  punctuation come from one font. In Japanese the brand font is first, so Latin product names
  keep the brand look.
- Adjustments: Arabic 110% size and line height 1.75. Thai 105% and 1.8. Japanese 1.75.
- Removed for Arabic and Thai: uppercase section labels and their letter-spacing. Italic
  quotes become regular weight with a border at the reading start.
- German: `hyphens: auto` on body text. The "Book appointment" button measured 190% of the
  English width in the specimen, so the button row was changed to wrap.
- Thai: one heading broke inside a word in one browser. A zero-width space was added after
  review by a Thai reader.
- Loading: one Latin file preloaded on English and German pages, one Arabic file on Arabic
  pages. Nothing preloaded for Japanese.
- Not verified: Thai rendering on older Android devices. The report says so.

## Final Checklist

- [ ] Languages listed as tags with script and region.
- [ ] Coverage confirmed from font files for letters, punctuation, digits, weights, shaping.
- [ ] License checked for embedding and subsetting.
- [ ] Stacks set per language with `:lang()`, ending in a generic family.
- [ ] Han variants handled with correct `lang` and language-specific stacks.
- [ ] Size and line-height tokens per script.
- [ ] Letter-spacing, uppercase, italic, synthetic bold and underline reviewed per script.
- [ ] Controls and containers grow with text. No fixed heights.
- [ ] Line breaking and hyphenation set per language. No `break-all`.
- [ ] Truncation by CSS or by grapheme.
- [ ] Numbers and dates through `Intl`, digit set decided per locale.
- [ ] Fonts subset by script with `unicode-range`, preload limited to the page language.
- [ ] Specimen reviewed on each platform, with real strings.
- [ ] Native reader review recorded per script, or reported as missing.

## Common Mistakes

- Declaring that a font "supports" a language after seeing a few letters render.
- One global font stack for all languages, so Japanese pages show Chinese glyph shapes.
- Putting a CJK or Arabic web font of several megabytes in the critical path.
- Keeping uppercase, tracked labels in Arabic. The words fall apart.
- Faux italic and faux bold in scripts that have no such style in the font.
- Fixing overflow by shrinking the font size for one language until it is hard to read.
- `word-break: break-all` to stop German overflow. It breaks every language badly.
- Cutting strings with `substring`, which splits accents, emoji and syllables.
- Fixed-height buttons that clip Thai tone marks and Vietnamese accents.
- Subsetting an Arabic font to the characters found in the current translation file. The next
  string shows tofu or unjoined letters.
- Testing on one operating system. Fallbacks differ on each.
- Judging a script by eye without a reader of that script.

## Files In This Skill

- `assets/specimen.html`: the specimen template described in Step 12. Self-contained.
- `references/script-profiles.md`: read when working on a specific script.
- `references/fonts-fallback-and-loading.md`: read when writing stacks, `@font-face`,
  subsets or loading rules.
- `references/text-expansion.md`: read when sizing components or reviewing overflow.
- `references/line-breaking-and-punctuation.md`: read when fixing wrapping, hyphenation,
  truncation, quotes or punctuation.
