# Fonts: Coverage, Fallback Stacks, Subsetting And Loading

## Checking Coverage

A font "supports" a language when it has every character the language needs, the layout
rules to shape them, and the weights and styles the design uses.

Ways to check:

- Inspect the character map of the file with a font tool. Examples: fontTools
  (`ttx -t cmap Font.ttf`, or a few lines of Python with `TTFont`), `fc-query` on systems
  with fontconfig, or a desktop font viewer.
- Compare against the characters that actually appear in your translation files. Collect the
  set of code points per language from the string files and test each against the font.
- Check OpenType layout tables (GSUB and GPOS) exist for shaping scripts.
- Render the specimen with only the font under test in the stack, followed by a clearly
  different fallback such as `serif` or `monospace`. Any glyph in the wrong style is a gap.

Do not rely on the browser showing "something". Silent fallback is the usual failure.

## How Fallback Works

- The browser walks the `font-family` list for each character and uses the first font that
  has a glyph for it.
- If none has it, it uses a system fallback chosen by script and by the element's `lang`.
- So one line can be drawn by three fonts. Their metrics differ, which affects line height,
  baseline and apparent weight.
- `system-ui` resolves to the platform UI font, which on current systems covers many scripts
  through the system's own cascade. It is a strong fallback and differs per platform.

## Fallback Stacks By Script

Platform font names change over time. Verify on the systems you support. Each stack lists
the web font first, then common fonts on Windows, Apple systems and Android or Linux, then a
generic family.

| Script | Stack after your own font |
|---|---|
| Latin, Cyrillic, Greek | `system-ui, "Segoe UI", Roboto, "Helvetica Neue", "Noto Sans", Arial, sans-serif` |
| Hebrew | `"Segoe UI", "Arial Hebrew", "Noto Sans Hebrew", Arial, sans-serif` |
| Arabic | `"Segoe UI", "Geeza Pro", "Noto Sans Arabic", "Noto Naskh Arabic", Tahoma, sans-serif` |
| Persian, Urdu | Arabic stack with a font that has the extra letters first. Urdu: a Nastaliq font such as `"Noto Nastaliq Urdu"` |
| Devanagari | `"Nirmala UI", "Kohinoor Devanagari", "Noto Sans Devanagari", sans-serif` |
| Bengali, Tamil and other Indic | `"Nirmala UI"`, the Apple system font for the script, the matching `"Noto Sans ..."` family, `sans-serif` |
| Thai | `"Leelawadee UI", Thonburi, "Noto Sans Thai", sans-serif` |
| Japanese | `"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", "Yu Gothic", Meiryo, "Noto Sans JP", sans-serif` |
| Korean | `"Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", sans-serif` |
| Chinese (Simplified) | `"PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif` |
| Chinese (Traditional) | `"PingFang TC", "Microsoft JhengHei", "Noto Sans TC", sans-serif` |
| Serif variants | Use the platform serif fonts for the script, ending in `serif` |
| Emoji | Append `"Apple Color Emoji", "Segoe UI Emoji", "Noto Color Emoji"` |

Set them by language:

```css
:root            { --font-sans: "Brand Sans", system-ui, "Segoe UI", Roboto, "Noto Sans", sans-serif; }
:lang(he)        { --font-sans: "Brand Hebrew", "Segoe UI", "Arial Hebrew", "Noto Sans Hebrew", sans-serif; }
:lang(ar)        { --font-sans: "Brand Arabic", "Segoe UI", "Geeza Pro", "Noto Sans Arabic", Tahoma, sans-serif; }
:lang(ja)        { --font-sans: "Brand Sans", "Hiragino Sans", "Yu Gothic UI", "Noto Sans JP", Meiryo, sans-serif; }
:lang(ko)        { --font-sans: "Brand Sans", "Apple SD Gothic Neo", "Malgun Gothic", "Noto Sans KR", sans-serif; }
:lang(zh-Hans)   { --font-sans: "Brand Sans", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif; }
:lang(zh-Hant)   { --font-sans: "Brand Sans", "PingFang TC", "Microsoft JhengHei", "Noto Sans TC", sans-serif; }
```

## Who Draws The Shared Characters

Digits, spaces, periods, commas, brackets and quotes exist in almost every font. The first
font in the stack draws them.

| Choice | Effect | When |
|---|---|---|
| Latin brand font first | Latin words, digits and common punctuation use the brand font inside the other script | CJK pages, where Latin and digits are frequent and CJK fonts have plain Latin glyphs |
| Script font first | Digits and punctuation match the script's weight and baseline | Arabic, Hebrew, Indic and Thai pages, where mismatched punctuation is visible in every sentence |
| Latin font limited with `unicode-range` to letters only | Letters from the brand font, digits and punctuation from the script font | When both matter. Needs testing |

Example of limiting a Latin font to letters:

```css
@font-face {
  font-family: "Brand Latin Letters";
  src: url("/fonts/brand-latin.woff2") format("woff2");
  unicode-range: U+0041-005A, U+0061-007A, U+00C0-024F;  /* A-Z, a-z, accented Latin */
}
:lang(ar) { --font-sans: "Brand Latin Letters", "Brand Arabic", "Noto Sans Arabic", sans-serif; }
```

## `unicode-range` Subsets

Declare one `@font-face` per script subset under the same family name. The browser downloads
a file only if the page contains a character in its range.

```css
@font-face { font-family: "Brand Sans"; src: url("brand-latin.woff2") format("woff2");
  unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+2000-206F, U+20AC, U+2122; font-display: swap; }
@font-face { font-family: "Brand Sans"; src: url("brand-latin-ext.woff2") format("woff2");
  unicode-range: U+0100-024F, U+1E00-1EFF, U+0300-036F; font-display: swap; }
@font-face { font-family: "Brand Sans"; src: url("brand-cyrillic.woff2") format("woff2");
  unicode-range: U+0400-052F, U+2116; font-display: swap; }
@font-face { font-family: "Brand Sans"; src: url("brand-greek.woff2") format("woff2");
  unicode-range: U+0370-03FF, U+1F00-1FFF; font-display: swap; }
```

Common ranges:

| Script | Ranges |
|---|---|
| Basic Latin and Latin-1 | U+0000-00FF |
| Latin Extended, Vietnamese | U+0100-024F, U+1E00-1EFF, combining marks U+0300-036F |
| Cyrillic | U+0400-052F |
| Greek | U+0370-03FF, polytonic U+1F00-1FFF |
| Hebrew | U+0590-05FF, presentation forms U+FB1D-FB4F |
| Arabic | U+0600-06FF, U+0750-077F, U+08A0-08FF, presentation forms U+FB50-FDFF and U+FE70-FEFF |
| Devanagari | U+0900-097F, U+A8E0-A8FF |
| Thai | U+0E00-0E7F |
| Hiragana, Katakana | U+3040-309F, U+30A0-30FF |
| CJK punctuation, full-width forms | U+3000-303F, U+FF00-FFEF |
| CJK Unified Ideographs | U+4E00-9FFF (plus extensions for rare characters) |
| Hangul syllables | U+AC00-D7AF, Jamo U+1100-11FF |
| General punctuation, currency | U+2000-206F, U+20A0-20CF |

## Subsetting Rules

- Subset by script block, with tools such as fontTools `pyftsubset` or a font build
  pipeline. Keep layout features: with `pyftsubset` pass `--layout-features='*'`.
- Shaping scripts (Arabic, all Indic scripts, Thai, Khmer, Burmese): keep the complete
  script block and all layout tables. Removing "unused" glyphs removes ligatures and
  positional forms that the shaper needs for text you have not seen yet.
- Chinese, Japanese, Korean: three workable options.
  1. System fonts for body text. Zero download. The default.
  2. Sliced delivery: the font split into many small `unicode-range` files grouped by usage
     frequency. Hosted font services do this. It can be self-built with tooling.
  3. Static subset for headings only: the exact characters used, rebuilt at each content
     change by the build. Never for user-generated or frequently edited text.
- Keep digits, basic punctuation and the space in every subset that will be listed first in
  a stack, or decide on purpose that another font draws them.
- Check the license. Some licenses forbid subsetting, format conversion or self-hosting.

## Loading Strategy

| Decision | Default |
|---|---|
| Format | WOFF2 only |
| Hosting | Self-host. Third-party font hosts add connections and can raise privacy questions in some markets |
| `font-display` | `swap` for text, `optional` for non-essential display fonts |
| Preload | The one or two files needed above the fold for this page's language. Generated per language by the template |
| Weights | Ship only what is used. A variable font can replace several files if its size is lower in total |
| Styles | No italic files for scripts without italic |
| Caching | Long cache lifetime with hashed file names |

Avoid:

- Preloading every language's fonts on every page. Preload bypasses `unicode-range`.
- A single font file that holds all scripts.
- Loading a multi-megabyte CJK font before first paint.
- Icon fonts mixed into text stacks. They can capture private-use characters.

## Reducing Layout Shift

Fallback and web font differ in width and vertical metrics, so text moves when the web font
arrives. Declare an adjusted fallback face:

```css
@font-face {
  font-family: "Brand Sans Fallback";
  src: local("Arial");
  size-adjust: 104%;
  ascent-override: 92%;
  descent-override: 24%;
  line-gap-override: 0%;
}
:root { --font-sans: "Brand Sans", "Brand Sans Fallback", system-ui, sans-serif; }
```

- Compute the values from the two fonts' metrics with a font tool, or tune by overlaying text
  in both fonts.
- Do this per script when a script web font replaces a system font of very different size.
- `font-size-adjust` can keep apparent size stable across fallbacks where supported.

## Vertical Metrics And Clipping

- Each font declares ascent and descent. Fonts for Arabic, Thai, Indic scripts and
  Vietnamese often declare more than Latin fonts. When they act as fallback inside a line,
  the line box grows unless `line-height` is set explicitly on the block.
- Some fonts have marks that extend beyond their declared metrics. These clip under
  `overflow: hidden` even with normal line height. Add block padding to the clipping box.
- Single-line controls: use padding and `min-block-size`, never `height` with
  `line-height` equal to the height.
- Headings with tight line height: set the tight value only for scripts that tolerate it.

## Budget Check

For each language, list the font files a first visit downloads and their total size. Compare
with the budget. Typical targets: under 100 KB of fonts for alphabetic scripts, under 200 KB
for Arabic or Indic scripts with two weights, and zero or sliced delivery for CJK. Adjust to
your own performance goals and measure on a real connection.
