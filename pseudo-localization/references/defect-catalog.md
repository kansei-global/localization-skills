# Defect Catalog: Symptom, Cause, Fix

Fix every defect in the source. Then generate the pseudo locale again.

## Strings

| Symptom in the pseudo build | Cause | Fix |
|---|---|---|
| Plain source text in the page body | Text is not in a translatable element, or sits in an excluded or `translate="no"` block by mistake | Give it its own element. Remove the wrong exclusion. |
| Plain source text after a click or an error | String literal in script | Move it to the strings file with an id. Call it through the translate helper. |
| Plain source text in a tooltip, placeholder or image description | Attribute not extracted | Add the attribute name to the list of text attributes of your extractor. |
| Plain source text from the server (validation, emails) | Server-side string | Give the server its own message catalog, or send error codes and translate them in the page. |
| Plain source text inside a widget | Third-party component with its own language setting | Set its locale option per page language. List it as outside the kit. |
| Text drawn in an image or canvas | Not text for the browser | Use real text over the image, or draw from strings. |
| `[Ýöû ĥåṽé] 3 [ñéŵ ḿéššåĝéš]` | Sentence joined from pieces | One string with a placeholder: `You have {n} new messages`, with plural forms. |
| `[Ţöţåļ:] $49` where the value should be inside | Label and value joined in code | One string: `Total: {amount}`. |
| A word order that only works in the source language, for example adjective pieces glued to nouns | Reused fragments ("New" + " " + type) | Full strings per combination. |
| Raw `{name}` on screen | The pseudo string is shown without substitution, or the placeholder syntax differs from what the code fills | Use one placeholder syntax. Fill through the helper. |
| Missing closing `]` | Text cut by code (`substring`, a character limit) or by a database field length | Cut by CSS, not by code. Raise field lengths. Count characters, not bytes. |
| Mojibake or boxes instead of accented letters | Wrong encoding on the way, or font without the glyphs | UTF-8 everywhere: files, headers, database. Pick a font with the needed coverage. |
| Sorting or search behaves oddly with accented text | Byte-wise comparison | Locale-aware comparison (`Intl.Collator`). |
| Same pseudo string where two different meanings are expected | One id reused for two meanings | Two ids. |

## Layout, Length

| Symptom | Cause | Fix |
|---|---|---|
| Page scrolls sideways | An element with a fixed width or `white-space: nowrap` holds longer text | Remove the fixed width. Allow wrapping. Use `min-width: 0` on flex children and `overflow-wrap: anywhere` for long words. |
| Button label clipped | Fixed width or height on the control | Size by padding. Use `min-width` if a floor is needed. |
| Menu items overlap | Row that cannot wrap | Allow `flex-wrap`, or collapse into a menu at a wider breakpoint. |
| Text cut at the bottom of a card | Fixed `height` | `min-height`, or let the content set the height. |
| Heading covers the next element | Absolute positioning over text of assumed length | Lay out in normal flow. |
| Table breaks the page | Cells cannot shrink | Wrap the table in a container that scrolls on its own, or stack rows on narrow screens. |
| Accents clipped | `line-height` near 1 with `overflow: hidden` | Raise the line height. Drop the clipping. |
| Layout fine in the pseudo build but a designer says "German will be longer" | Expansion set too low for short labels | Run with `--length-aware`. |

## Layout, Direction

| Symptom in the right-to-left build | Cause | Fix |
|---|---|---|
| Text still aligned left | `text-align: left` in CSS | `text-align: start`. |
| Spacing on the wrong side | `margin-left`, `padding-right`, `left`, `right` | Logical properties: `margin-inline-start`, `padding-inline-end`, `inset-inline-start`. |
| Columns not mirrored | Order set by `float: left` or absolute positions | Flexbox or grid, which follow `dir`. |
| Arrow points the wrong way | Directional icon not flipped | Flip with a `[dir="rtl"]` rule, or use a mirrored icon. |
| Logo or photo flipped | A blanket mirror transform on a container | Flip single icons only. |
| A price or phone number reads in the wrong order | Bidirectional text without isolation | Wrap the value in `<bdi>` or give it `dir="ltr"`. |
| Full stop at the wrong end of a mixed sentence | Latin text at the edge of a right-to-left sentence | Isolate the Latin run with `<bdi>`. |
| Panel slides in from the old side | Animation uses physical `translateX` values | Read the direction and invert, or use logical positioning. |
| Horizontal scroll appears only in right-to-left | An element positioned off-screen with `left: -9999px` | Use a clipping pattern that does not depend on a side. |

See the `rtl-ltr-bidi` skill for the full rules.

## Layout, Wide Characters

| Symptom | Cause | Fix |
|---|---|---|
| A long line does not wrap | `word-break` or `white-space` rules written for spaced text | Let the browser break: remove `nowrap`, keep default line breaking for the language (`lang` must be set). |
| Glyphs clipped vertically | Tight line height | Raise it for those scripts. |
| Mixed fonts in one line | No font with coverage in the stack | Add a planned font for the script to the stack. |

## When The Pseudo Build Itself Looks Wrong

| Symptom | Cause | Fix |
|---|---|---|
| A product name was changed | It is not protected | Add it to the protected terms of the kit, or pass `--protect`. |
| A JSON value that is data was changed (a slug, a color, an enum) | Text and data share one file | `--skip-keys` for those keys. Better: keep data out of message files. |
| A link or tag is broken | Should not happen. Tags are never changed. | Check that the input itself was valid. Report the string. |
| Nothing changed on a page | The page does not load the pseudo locale | Check how locales are loaded. That path is what a real language will use too. |
