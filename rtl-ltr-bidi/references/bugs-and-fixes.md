# Common Bugs And Their Fixes

One fix per bug. Each entry gives the symptom, the usual cause and the change to make.

## Layout

| # | Symptom in RTL | Cause | Fix |
|---|---|---|---|
| 1 | Horizontal scrollbar appears, blank space on the left | An element positioned or translated off-screen to the right in LTR now extends the scroll area, or a negative physical margin | Use `inset-inline-*`, the `--dir` multiplier, and `overflow-x: clip` on the wrapper only after finding the element |
| 2 | Spacing on the wrong side of icons and labels | `margin-left` or `padding-right` | Logical properties, or `gap` on a flex parent |
| 3 | Order was right, now it is reversed twice | `flex-direction: row-reverse` or a manual `order` added "for RTL" | Remove it. Flex follows `dir` |
| 4 | One rounded corner on the wrong side, a tab or tag looks cut | `border-radius` 4-value form or physical corner longhands | `border-start-start-radius` and friends |
| 5 | Accent border on the wrong edge of a callout | `border-left` | `border-inline-start` |
| 6 | Close button overlaps the title | `right: 12px` with text padding that was converted, or the reverse | Convert both to logical |
| 7 | Dropdown or tooltip opens off-screen | JavaScript positioning uses `left` from `getBoundingClientRect` | Compute from the inline-start edge. Use `inset-inline-start`, or branch on direction |
| 8 | Sticky first table column sticks to the wrong side | `left: 0` | `inset-inline-start: 0` |
| 9 | Background icon in a select or input sits on the text | `background-position: right 12px center` | Override under `[dir="rtl"]` with `left 12px center`, and swap the paddings logically |
| 10 | Fade at the edge of a scroller is on the wrong side | `linear-gradient(to right, ...)` | Override under `[dir="rtl"]` with `to left` |
| 11 | Text in a narrow column overflows only in RTL | A fixed width tuned to the source language, or a Latin word that cannot break | Let the box size to content, add `overflow-wrap: anywhere` for long tokens |
| 12 | Grid item spans start from the wrong side | Named areas written as a picture of LTR | Nothing to change if lines are logical. If the template was mirrored by hand, undo that |
| 13 | A full-width section has a gap on one side | `left: 50%; margin-left: -50vw` breakout trick | `inset-inline-start: 50%; margin-inline-start: -50vw`, or a grid-based breakout |
| 14 | Columns in a multi-column email are in LTR order | `dir` missing on the table | `dir="rtl"` on each layout table |

## Motion And Scripts

| # | Symptom in RTL | Cause | Fix |
|---|---|---|---|
| 15 | Drawer slides in from the wrong side or flashes | `translateX(-100%)` | `translateX(calc(var(--dir) * -100%))` |
| 16 | Carousel shows blank slides or moves the wrong way | Positive `scrollLeft` assumed, or translate offsets | Use `scrollIntoView` or `scrollBy({ left: dir * step })`. Read direction from computed style |
| 17 | Arrow keys move the wrong way in tabs or sliders | Key handling is hard-coded | In RTL, ArrowLeft goes forward and ArrowRight goes back |
| 18 | Swipe to dismiss or drag handles go the wrong way | Pointer delta sign | Multiply the delta by the direction |
| 19 | Progress bar fills from the left | Width animation anchored with `left: 0` or `transform-origin: left` | `inset-inline-start: 0`, and `transform-origin` override under `[dir="rtl"]` |
| 20 | Marquee or ticker runs the wrong way or shows a gap | Keyframes translate in one fixed direction | A second keyframe set under `[dir="rtl"]`, or the multiplier |
| 21 | Skeleton shimmer moves against reading direction | Same as above | Same as above. Low priority |
| 22 | A chart tooltip follows the pointer on the wrong side | Offset in physical pixels | Offset multiplied by direction |

## Text

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 23 | Period or question mark at the right end of an RTL sentence | Block has LTR base direction | `dir="rtl"` on the block or root |
| 24 | Punctuation moves when a sentence ends with a Latin name | Neutral after an opposite-direction run | `<bdi>` around the name, or a `dir` span including the punctuation that belongs to it |
| 25 | Phone number reads backward in groups | Weak and neutral characters reordered | `<span dir="ltr">` |
| 26 | "(%1)" style suffixes scramble counts in tabs: "(3) Messages" | Concatenated parts | One message with a placeholder, placeholder isolated |
| 27 | Letters of Arabic words are disconnected | `letter-spacing`, or a font without the script, or text split into per-letter spans for animation | Remove spacing for the script, fix the font stack, animate words not letters |
| 28 | Uppercase headings look unchanged or odd | `text-transform: uppercase` has no effect on scripts without case, and tracking tuned for capitals hurts them | Scope case and tracking styles to languages that have case |
| 29 | Italic emphasis looks slanted and wrong | The script has no italic tradition, the browser synthesizes a slant | Use weight or color for emphasis in those scripts |
| 30 | Truncated text shows the ellipsis on the wrong side | The box has LTR direction, or the text is opposite to the box | Correct `dir` on the box. For values, `<bdi>` inside |
| 31 | Text clipped at top or bottom in buttons | Tight `line-height` tuned for Latin | Raise line height for the script. See the `multi-script-typography` skill |
| 32 | Numbers show in the wrong digit set | Locale formatting picks native digits, or the reverse | Decide per locale (for example `ar` with Latin digits via the `-u-nu-latn` extension) and format in one helper |
| 33 | List numbers or bullets on the wrong side or overlapping | `padding-left` on lists | `padding-inline-start` |
| 34 | A quoted English sentence inside RTL text has its period at the start | Embedded opposite-direction sentence without its own direction | `<q lang="en" dir="ltr">` |
| 35 | Search results highlight splits a word and breaks joining | `<mark>` inserted inside a joined word is fine, but added padding or margin breaks the join | No horizontal padding or margin on inline highlights in joined scripts |

## Forms

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 36 | Email or URL typed in an RTL form looks scrambled while typing | Field has RTL base direction | `dir="ltr"` on the field |
| 37 | Cursor jumps when typing mixed text | Normal bidi cursor behavior with the wrong base direction | `dir="auto"` on free-text fields |
| 38 | Validation icon covers the text | Icon positioned with `right` | `inset-inline-end`, padding logical |
| 39 | Password reveal button on the same side as the browser's own control | Fixed side | Logical side, and test in each browser |
| 40 | Number steppers or currency prefix on the wrong side | Prefix placed by layout | Let locale formatting decide the symbol position. Keep the input LTR |
| 41 | Date picker weeks start on the wrong day or run left to right | Library locale not set | Pass locale and direction to the library |
| 42 | Range slider thumb and fill disagree | Custom fill uses `left` | Logical inset, or compute from direction |

## Process

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 43 | RTL fixes keep coming back | Overrides live in a separate RTL stylesheet | Convert base styles to logical. Add the scanner to CI with `--fail` |
| 44 | A bug is "fixed" in the translation file with odd characters | Direction marks pasted into strings | Remove them, fix the markup, document any mark that must stay |
| 45 | LTR layout changed after RTL work | A physical rule was deleted instead of converted, or an override leaked outside its selector | Compare LTR screenshots per batch |
