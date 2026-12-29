# Typography And Scripts

## Contents

1. Start From The Language List
2. Choosing And Pairing Typefaces
3. The Scale
4. Line Height, Tracking And Measure
5. Size Floors
6. Fallback Stacks
7. What To Record In The Book

## 1. Start From The Language List

Write the list of languages before looking at fonts. Then map each to a script.

| Script | Example languages | Things that change |
|---|---|---|
| Latin | English, Spanish, German, Vietnamese, Turkish | Check extended characters: Vietnamese stacks accents, Turkish has dotted and dotless i |
| Cyrillic | Ukrainian, Bulgarian, Serbian | Wider text, check bold weights |
| Greek | Greek | Check that the font has polytonic marks if needed |
| Hebrew | Hebrew | Right-to-left, no capitals, no italics by tradition, no letter-spacing |
| Arabic | Arabic, Persian, Urdu | Right-to-left, joined letters, never add letter-spacing, needs taller line height |
| Devanagari | Hindi, Marathi | Marks above and below, needs taller line height |
| Thai | Thai | No spaces between words, tall marks, needs taller line height |
| Han, Kana, Hangul | Chinese, Japanese, Korean | Large font files, no italics, square proportions, different emphasis habits |

A font "supports" a language only if the file contains the glyphs. Check the font's published character set or test with a real paragraph from a native speaker. A pangram is not enough.

## 2. Choosing And Pairing Typefaces

- One family for everything is the safe default. Two families is the practical maximum.
- If the main family lacks a script, choose a partner for that script. Match by: stroke contrast (low with low), apparent size (adjust the partner by a few percent until the two look equal side by side), and weight (a "600" in one family may look like a "500" in another).
- Scripts without capitals or italics need another way to show emphasis and hierarchy: weight, size or color. Write that rule down.
- A native reader should confirm that the partner font looks current and appropriate. A font can be technically complete and still look dated or odd to locals. This judgment cannot be automated.

## 3. The Scale

Pick a base and a ratio. Size at step n = base x ratio to the power n. Round to whole pixels.

| Ratio | Character |
|---|---|
| 1.125 | Compact, good for dense products |
| 1.2 | Calm, general purpose |
| 1.25 | Clear hierarchy, default for marketing sites |
| 1.333 | Dramatic, for editorial and landing pages |

Example with base 16 and ratio 1.25:

| Step | Role | Size | Line height | Weight |
|---|---|---|---|---|
| -1 | Caption, legal | 13 | 1.5 | 400 |
| 0 | Body | 16 | 1.6 | 400 |
| 1 | Lead, large body | 20 | 1.5 | 400 |
| 2 | H4 | 25 | 1.35 | 600 |
| 3 | H3 | 31 | 1.25 | 600 |
| 4 | H2 | 39 | 1.2 | 700 |
| 5 | H1 | 49 | 1.1 | 700 |
| 6 | Display | 61 | 1.05 | 700 |

Give a smaller set for phones: either cap the top steps or use a lower ratio under a breakpoint.

## 4. Line Height, Tracking And Measure

- Body line height 1.5 to 1.7 for Latin. Add about 0.1 to 0.2 for Arabic, Devanagari and Thai.
- Headings tighter: 1.05 to 1.3.
- Tracking: slight negative on large Latin headings is fine. Uppercase Latin labels take positive tracking. Scripts that join letters or have no case take none.
- Measure: 60 to 75 characters per line for Latin body text. For Han and Kana aim for 25 to 40 characters.

## 5. Size Floors

State a minimum for each medium. Reasonable defaults: 16 px body on web, 14 px for secondary text, 12 px only for legal lines; 9 to 10 pt body in print; 24 pt on slides that will be projected. Graphics made for social feeds are viewed small, so set a floor relative to the canvas, for example no text under 3 percent of the canvas height.

## 6. Fallback Stacks

Write one stack per script group. Example pattern:

```
--font-body: "Brand Sans", "Brand Sans Arabic", system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
```

Decide the office-document fallback too. People without the brand font installed will open slides and documents. Name one common system font as the approved stand-in.

## 7. What To Record In The Book

- Family names, weights in use, where the files live.
- License type and what it covers (web, desktop, app, embedding).
- Script coverage table: language, script, font, confirmed by whom.
- The scale table for desktop and for phone.
- Emphasis rules per script.
- Fallback stacks and the approved office stand-in.
