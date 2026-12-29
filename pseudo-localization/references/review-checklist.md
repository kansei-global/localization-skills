# Pseudo-Localization Review Checklist

Use one copy per pseudo locale. Review at two widths: about 390 CSS pixels (phone) and about 1366 (desktop). Add a tablet width if the layout has a third breakpoint.

## Before You Start

- [ ] The preview loads with the pseudo locale's `lang` on `<html>` (and `dir="rtl"` for the right-to-left mode).
- [ ] The source-language version is open next to it for comparison.
- [ ] You have the list of protected names, so you know what is meant to stay unchanged.

## All Modes: Every Screen And State

| # | Check | Pass when |
|---|---|---|
| 1 | Hardcoded text | No plain source-language text is visible except protected names, codes and addresses. |
| 2 | Hidden text | The same holds for tooltips, placeholders, image descriptions, the browser tab title, and text read by a screen reader. |
| 3 | Script text | Messages that appear after an action (errors, confirmations, counters, loading text) are pseudo text. |
| 4 | Whole strings | Every string starts with `[` and ends with `]` (accent mode). None is cut. |
| 5 | No joined strings | No sentence shows brackets in its middle. One sentence, one pair of brackets. |
| 6 | Placeholders filled | No raw `{name}` or `%s` on screen. Values appear inside the pseudo sentence. |
| 7 | Third-party text | Text from widgets you do not control (maps, chat, consent tools, payment forms) is listed. It needs its own language setting. |
| 8 | Images | Images that contain words are listed for separate handling. |

## Accent Mode: Length

| # | Check | Pass when |
|---|---|---|
| 9 | No horizontal scroll | The page is not wider than the viewport at either width. |
| 10 | Buttons and tabs | Labels fit or wrap cleanly. Nothing is clipped or runs out of its box. |
| 11 | Navigation | The menu wraps or collapses. Items do not overlap the logo or each other. |
| 12 | Headings | Long headings wrap without covering other content. |
| 13 | Tables | Columns grow or the table scrolls inside its own container. |
| 14 | Forms | Labels sit clear of fields. Long error messages do not push the layout apart. |
| 15 | Cards in a row | Cards with longer text grow together or align acceptably. |
| 16 | Fixed heights | No text is cut at the bottom of a box. |
| 17 | Ellipsis | Where text is cut on purpose with an ellipsis, the full text is reachable (tooltip, detail view). |
| 18 | Accents | No accent is clipped at the top or bottom of a line. Tight line heights and `overflow: hidden` on headings cause this. |
| 19 | Fonts | Accented letters render in the brand font, not in a fallback. If they fall back, the font lacks those glyphs. |

## Right-To-Left Mode

| # | Check | Pass when |
|---|---|---|
| 20 | Direction | Text starts at the right edge. Paragraphs, lists and form labels align right. |
| 21 | Layout mirrored | Logo, navigation, sidebars and columns are in mirrored positions. |
| 22 | Spacing mirrored | Indents, icon gaps and list bullets are on the correct side. |
| 23 | Directional icons | Arrows for "next", "back", breadcrumbs and carousels point the other way. |
| 24 | Not mirrored | Logos, photos, play buttons, clocks, check marks and charts with a time axis are unchanged. |
| 25 | Mixed text | Protected Latin names, numbers, prices and phone numbers inside right-to-left sentences read in the right order. Punctuation sits at the correct end. |
| 26 | Inputs | Text fields start typing from the right. Email, URL, phone and code fields stay left-to-right. |
| 27 | Motion | Slide-in panels, carousels and progress bars move from the mirrored side. |
| 28 | No overflow | No horizontal scroll, as in check 9. Overflow to the left is easy to miss, scroll both ways. |

Detailed rules for fixing these are in the `rtl-ltr-bidi` skill.

## Wide Character Mode

| # | Check | Pass when |
|---|---|---|
| 29 | Line breaks | Long runs without spaces wrap inside their container. |
| 30 | Line height | Tall glyphs are not clipped and lines do not touch. |
| 31 | Font fallback | Text renders in a planned font, not in mismatched system fallbacks. |
| 32 | Emphasis | Italic and letter-spacing styles are not applied where the script does not use them. |
| 33 | Short strings | Labels that became much shorter do not leave controls looking broken. |

Font and script details are in the `multi-script-typography` skill.

## Result Table

| Screen or state | Width | Check # | What is seen | Cause | Fix | Fixed |
|---|---|---|---|---|---|---|
| | | | | | | |

## Verdict

- [ ] Ready for translation: no open defect in checks 1 to 6, and no layout break in the modes that match the planned languages.
- [ ] Not ready. Blocking fixes: ...
- Not reviewed: ...
