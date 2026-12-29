# Right-To-Left Version

For Hebrew, Arabic, Persian, Urdu and other right-to-left languages. The `rtl-ltr-bidi` skill covers bidirectional text in depth. This file covers what matters for a print one-pager.

## Contents

1. Who Writes The Text
2. Switching The Layout
3. What Mirrors And What Does Not
4. Bidirectional Text Inside Lines
5. Typography
6. Verifying The Result

## 1. Who Writes The Text

The translated copy comes from a professional translator or a native writer, working from the approved source copy deck. Give them the block names and budgets. Ask for natural copy, not a word-for-word match.

A useful round trip:
1. Export the source text as a table with one row per `data-block` id.
2. The translator fills the target column, in a CAT tool or a spreadsheet.
3. Place the target text by id. Numbers, names and links stay from the source unless the translator changed them on purpose.
4. A native reader reviews the rendered PDF, not the table.

Machine or AI translation can produce a first draft. It reads as translated more often than its fluency suggests, and it must not be published without native review.

## 2. Switching The Layout

On the `html` element set `dir="rtl"` and the language code, for example `lang="he"` or `lang="ar"`.

The template uses CSS logical properties (`padding-inline`, `margin-inline-start`, `border-inline-start`, `inset-inline-end`) and grid or flex rows. With `dir="rtl"` these mirror on their own: the logo moves to the right, card 01 sits on the right, the callout border moves to the other edge.

If you add your own CSS, never write `left`, `right`, `margin-left` or `text-align: left`. Use `start` and `end` forms.

## 3. What Mirrors And What Does Not

| Mirrors | Does not mirror |
|---|---|
| Column and card order | The logo |
| Arrows that mean "next" or "go" | Photos of real things |
| Line art that implies direction or progress | Clocks, check marks, media play icons |
| Progress bars and step sequences | Numbers and their internal order |
| Callout borders and quote marks position | Latin brand names |

In the template, add `class="mirror-rtl"` to any inline SVG that should flip. Absolutely positioned art should be positioned with `inset-inline-*` so it moves to the other side.

Charts: a time axis in a right-to-left context is a judgment call. Many business readers expect time to run left to right even in Hebrew or Arabic documents. Ask the native reviewer.

## 4. Bidirectional Text Inside Lines

Most layout bugs in right-to-left documents are here. A line of right-to-left text that contains numbers, Latin words or punctuation is reordered by the Unicode bidirectional algorithm, and the result is not always what the writer meant.

| Case | Risk | Fix |
|---|---|---|
| Number with a sign or unit: `90+`, `25%`, `-5`, `7:00` | The sign jumps to the other side of the number | Wrap the whole token in `<bdi>` |
| Latin brand or product name | Neighboring punctuation attaches to the wrong side | Wrap the name in `<bdi>` |
| Email address, URL, phone number | Parts reorder around dots, slashes and spaces | Wrap in `<bdi>`. For phone numbers also add `class="ltr"` |
| A line that begins with a Latin word, such as a footnote starting with a source name | The whole line may be laid out left to right, with the period at the wrong end | Wrap the line in `<bdi dir="rtl">` or give the element `dir="rtl"` explicitly |
| A prefix letter attached to a number or Latin word (common in Hebrew) | Line breaks between prefix and number | Wrap the pair in a `class="nowrap"` span |
| Range such as `10-20` | Order of the two numbers flips | Wrap in `<bdi>`, or write it with words |
| Parentheses around Latin text | Brackets appear reversed | Wrap bracket and content together in `<bdi>` |
| Step numbers `01 02 03` | Fine in a grid. Avoid `1.` style inline markers, which reorder | Use plain two-digit labels |

`<bdi>` isolates its content and picks direction from the first strong character. If markup alone does not hold in the PDF export, add Unicode marks: a left-to-right mark (U+200E, `&lrm;`) on both sides of the token. Test again after adding them.

A footnote sign such as an asterisk belongs outside the `<bdi>` that wraps a number, so it follows the number in reading order.

## 5. Typography

- Letter-spacing: none. Hebrew labels look broken when tracked, and Arabic letters must join. The stylesheet removes tracking for these languages.
- Uppercase: does not exist. The stylesheet removes `text-transform`. Kickers need another cue: color and weight carry it.
- Italics: avoid. Use weight.
- Line height: Arabic and similar scripts need more. The stylesheet raises body line height for Arabic, Persian and Urdu.
- Font: make sure the font stack names a font with the script. If the brand font has no Hebrew or Arabic, pick a partner font and adjust its size so both look equal (see the `multi-script-typography` skill).
- Numerals: decide between Western digits (0 to 9) and Eastern Arabic digits for Arabic markets. Ask the reviewer. Keep one system across the piece.
- Text length differs from the source. Recheck the alignment of the three cards.

## 6. Verifying The Result

Check the exported PDF, not the browser view and not the source file.

1. Search the PDF for every token with a digit, a percent sign, a plus sign or Latin letters. Read each in place.
2. Check the first and last character of every footnote and every line that mixes scripts.
3. Check that the logo is not mirrored and that arrows point the way reading goes.
4. Copy a few lines from the PDF and paste them into a text editor. If the pasted order is scrambled, screen readers and search will have trouble too. Report it.
5. Have a native reader go through the whole PDF once, reading aloud.
6. Where precision matters, read text positions from the PDF with a PDF library and confirm the order of characters by their coordinates. Judging by eye misses sign flips in small type.

Record what was verified and by whom. If no native reader was available, say so in the handover.
