# Text Expansion And Contraction

Translated text is rarely the same length as the source. Use these figures for planning and
replace them with measurements from your own strings as soon as you have them. The specimen
page in `assets/specimen.html` reports rendered widths.

All figures are approximate and assume English as the source.

## By String Length

Short strings change the most, because one short English word often needs a longer word or
several words.

| English length (characters) | Plan for a width of |
|---|---|
| Up to 10 (button, tab, label) | 200 to 300% |
| 11 to 20 | 180 to 200% |
| 21 to 30 | 160 to 180% |
| 31 to 50 | 140 to 160% |
| 51 to 70 | 130 to 150% |
| Over 70 (sentences, paragraphs) | 130% |

## By Language

Typical change for running text. Width depends on the font as well as the character count.

| Language | Typical change vs English | Notes |
|---|---|---|
| German | +10 to +35% | Long compounds that do not wrap without hyphenation |
| Dutch | +15 to +35% | Compounds |
| French | +15 to +25% | Spaces before some punctuation add width |
| Spanish | +15 to +30% | |
| Italian | +10 to +25% | |
| Portuguese | +15 to +30% | |
| Polish, Czech | +20 to +30% | |
| Russian, Ukrainian | +15 to +30% | Wide letters, long words |
| Greek | +10 to +25% | |
| Finnish, Hungarian | -5 to +30% | Fewer but much longer words |
| Swedish, Danish, Norwegian | -10 to +15% | Compounds |
| Turkish | +5 to +25% | Long suffixed words |
| Hebrew | -10 to -30% in characters | Width is closer to English than the count suggests |
| Arabic | -10 to +25% | Short in characters. Needs larger type, so space use is similar or higher |
| Hindi | +15 to +35% | Taller lines as well |
| Thai | +10 to +25% | No word spaces. Taller lines |
| Vietnamese | +20 to +35% | Short words, many of them |
| Japanese | -10 to -50% in characters | Each character is about twice the width of a Latin letter |
| Chinese | -20 to -60% in characters | Same. Very short labels |
| Korean | -10 to -20% in characters | Wide syllable blocks |
| Indonesian, Malay | +10 to +25% | |

## What This Means For Design

| Element | Rule |
|---|---|
| Buttons | Width from content plus padding. Allow wrapping to two lines in tight places. Never a fixed width |
| Button groups | Allow wrap or stack. Do not assume two buttons fit side by side |
| Navigation | Plan for the longest language. Move overflow items into a menu |
| Tabs | Scrollable or wrapping tabs. No equal fixed widths |
| Form labels | Labels above fields, not beside them |
| Table headers | Allow wrapping. Avoid abbreviations invented by developers |
| Cards in a grid | Equal height by layout (grid or flex stretch), not by fixed height |
| Headings | Test the longest language at the narrowest width. Use `text-wrap: balance` where supported |
| Badges and tags | Allow growth. Set a `max-inline-size` with ellipsis only when the full text is available elsewhere |
| Tooltips and toasts | `max-inline-size` in `ch` or `rem`, free height |
| Images with text | Avoid. If needed, leave 40% spare room or produce per language |
| Fixed-size surfaces (ads, app store screenshots, slides) | Write length limits into the translation brief and review each language |

## Vertical Growth

Width is half of the story. Scripts with larger line height (Arabic, Thai, Indic, CJK) make
every text block taller. Plan for 15 to 40 percent more height in:

- Cards and list rows with several lines.
- Hero sections with a heading and two lines of text.
- Sticky headers and banners.
- Modal dialogs on small screens.

## Contraction

Very short translations create their own problems:

- A two-character CJK button looks undersized. Set `min-inline-size` on primary buttons.
- Justified or balanced headings with five characters look odd. Use start alignment.
- Columns sized by content collapse. Give table columns a sensible minimum.

## Giving Translators Limits

When space is truly limited, say so before translation:

- State the limit in characters or, better, in rendered width for the target font.
- Provide a screenshot of the context.
- Accept that some languages need an alternative phrasing or an approved abbreviation, and
  let the translator choose it.
- Never shorten a translation yourself in a language you do not read.

## Measuring

1. Put real source strings and their translations in the specimen.
2. Read the width table. Sort by the largest ratio per component type.
3. Compare the widest result with the space the layout gives at the narrowest breakpoint.
4. Change the layout first. Ask for shorter text only when the layout cannot change.
