---
name: rtl-ltr-bidi
description: Makes a web interface, HTML email or document work in both reading directions, left-to-right and right-to-left, including mixed-direction (bidirectional) text. Covers dir and lang on the root, CSS logical properties, what mirrors and what never mirrors, icons and arrows, the Unicode bidi algorithm in practice (isolates, bdi, dir=auto, direction marks), forms, tables, animations, canvas and SVG, RTL email and PDF, a bug-and-fix catalog and a test routine. Includes a script that scans CSS and HTML for physical properties and suggests the logical replacement. Use when the user says "add RTL support", "make the site work in Hebrew or Arabic", "the layout is broken in RTL", "punctuation jumps to the wrong side", "numbers or brand names flip inside Arabic text", "convert to logical properties", "mirror the layout", or "bidi bug".
license: MIT
---

# RTL, LTR and Bidirectional Text

## What This Skill Produces

- An interface that renders correctly in both directions from one codebase, with direction set
  in one place (the `dir` attribute on the root element).
- CSS that uses logical properties, with a short list of deliberate direction overrides.
- Mixed-direction text (an RTL sentence with a brand name, a number, a URL or code inside it)
  that reads in the right order.
- A findings report from `scripts/scan_direction.py`, and a test record that says what was
  checked at which widths in which direction.

## When To Use It

Use it when a product gains its first right-to-left language (Arabic, Hebrew, Persian, Urdu and
others), when an RTL-first product gains a left-to-right language, when an existing RTL version
has layout or punctuation bugs, or when new components must be direction-safe from the start.

Do not use it for translation quality, for font choice (see the `multi-script-typography`
skill), or for string extraction (see the `i18n-foundation` skill). Vertical writing modes are
out of scope, although logical properties are also the right base for them.

## What To Find First

Ask or inspect before changing anything:

1. Which languages and which direction each one has. Which one is the source.
2. The stack: plain CSS, a preprocessor, a utility framework, CSS-in-JS, a component library.
   Check which browsers must be supported. Logical properties are available in all current
   browsers. Very old browsers need a build step that outputs physical fallbacks.
3. Where direction can be set: is there one template for `<html>`, or many.
4. Surfaces beyond web pages: HTML email, PDF, canvas or SVG charts, embedded third-party
   widgets, maps, video players, rich text editors.
5. What user-generated or data-driven text appears (names, addresses, search terms, file
   names). This text can be in any direction regardless of the page language.
6. Whether a native reader of an RTL language is available for review. If not, say so in the
   final report. Automated checks cannot judge whether a line reads correctly.

## Workflow

### Step 1. Set Direction In One Place

- Put `lang` and `dir` on `<html>`: `<html lang="ar" dir="rtl">`. Derive `dir` from the
  language in a single lookup, never from scattered conditions.
- Do not set `direction` in CSS for page layout. The attribute is semantic, works without CSS,
  and drives form controls, scrollbars and the bidi algorithm.
- Style direction differences with `[dir="rtl"]` or `:dir(rtl)` selectors, never with a
  language selector. Several languages share one direction.
- When a fragment in another direction is embedded (an English quote on an Arabic page), put
  `lang` and `dir` on that fragment's element.

### Step 2. Scan The Code

Run the scanner over the styles and templates:

```
python3 scripts/scan_direction.py src/ --ext css,scss,html,jsx
python3 scripts/scan_direction.py styles/ templates/ --json > findings.json
python3 scripts/scan_direction.py src/ --only replace --fail
```

It reports two levels:

- `replace`: a physical property or value with a direct logical equivalent
  (`margin-left` to `margin-inline-start`, `text-align: left` to `text-align: start`,
  utility classes such as `ml-4` to `ms-4`, `align="left"` attributes).
- `review`: direction may be baked in and a person must decide (horizontal translate,
  gradient direction, shadow offset, asymmetric 4-value shorthands, asymmetric radius,
  background position, CSS `direction`, `letter-spacing`, missing `dir` or `lang` on `<html>`).

A line that contains `rtl:ignore` in a comment is skipped. Rules inside a selector that already
targets a direction are downgraded to `review`. The script reads files only. It is a regex
scanner, not a full parser, so treat its output as a work list, not as proof of absence.
Use `--fail` in CI to stop new physical properties from entering the codebase.

### Step 3. Convert To Logical Properties

Read `references/logical-properties-map.md` for the full physical to logical table, the
shorthand rules and utility-class equivalents.

Defaults:

- Inline axis: `left` and `right` become `inline-start` and `inline-end`. Block axis: `top` and
  `bottom` may stay, or become `block-start` and `block-end` for consistency.
- Replace asymmetric 4-value shorthands (`padding: 4px 8px 4px 24px`) with
  `padding-block` and `padding-inline`. The 4-value form is always top, right, bottom, left.
- Prefer flexbox and grid with `gap`. They follow direction on their own. Do not add
  `flex-direction: row-reverse` for RTL. That reverses an order that was already reversed.
- `text-align: start` is the default. Use it rather than `left`. Keep `center` as is.
- Convert in small batches by component, and compare LTR screenshots before and after. A
  correct conversion changes nothing in LTR.

### Step 4. Decide What Mirrors

Read `references/mirroring-guide.md` for the full lists and the reasoning.

Short version:

- Mirror: layout order, navigation, alignment, back and forward arrows, chevrons that mean
  "next" or "open", progress that follows reading order, breadcrumbs, carousels, step
  indicators, side panels, icons that show text direction or movement along the reading line.
- Never mirror: media playback controls and timelines, clocks and circular progress, charts
  with a numeric or time axis (unless the local convention says otherwise), logos, photos,
  maps, phone numbers, code, check marks, the slash in "no entry" signs, product screenshots,
  brand or third-party icons, physical-world objects (a right-handed tool).
- Decide case by case: sliders and volume, icons with a question mark, icons with a hand,
  illustrations that imply reading direction.

Flip an icon with one class scoped to direction, and keep the list of flipped icons explicit:

```css
[dir="rtl"] .icon-directional { transform: scaleX(-1); }
```

### Step 5. Fix Bidirectional Text

Read `references/bidi-text.md` before touching any mixed-direction string. It explains the
algorithm in working terms and gives a fix for each symptom.

Rules of thumb:

- Give every block the right base direction. Most "jumping punctuation" bugs are an RTL
  sentence shown in an LTR paragraph, or the reverse.
- Wrap any inserted value whose direction is unknown or opposite (user name, product name,
  file name, search term) in `<bdi>` or an element with `dir="auto"`. In plain text contexts
  use the isolate characters FSI (U+2068) and PDI (U+2069).
- Wrap opposite-direction runs that end in punctuation or contain spaces and numbers
  (a phone number, a version string, a date range, a path, a formula) in an element with an
  explicit `dir`.
- Use `dir="auto"` on inputs and text areas that accept free text in any language.
- Use LRM (U+200E) and RLM (U+200F) as a last resort where markup is not possible, for
  example in a page title or an attribute value. Never paste invisible marks into source
  strings without a comment or an escaped form such as `&lrm;`.
- Never use `unicode-bidi: bidi-override` to "fix" order. It reverses characters.

### Step 6. Forms, Tables And Data

- Inputs follow the page direction by default. Force LTR for values that are always LTR:
  email, URL, phone, card number, verification code, user name with Latin rules.
  Use `dir="ltr"` on the input, and `text-align: end` only if the design asks for the value to
  sit at the reading start in RTL. Decide once and apply the same rule to every such field.
- Placeholders follow the input's direction. A translated RTL placeholder inside an LTR input
  sits at the left edge. If the design wants it at the reading start, switch direction only
  while the placeholder shows: `input[dir="ltr"]:placeholder-shown { direction: rtl; }` inside
  an RTL scope. Test it with a typed value.
- Labels, help text and errors follow the page direction. Icons inside inputs (search, clear,
  show password) move to the opposite inline side through logical properties.
- Numbers: digits are always written left to right, even in RTL text. A phone number, a price
  or a range must not have its parts reordered. Isolate them.
- Tables: column order mirrors with `dir`. Align text with `text-align: start`, numbers with
  `text-align: end`. Keep numeric columns LTR internally. Sticky first columns use
  `inset-inline-start`.
- Sorting, pagination arrows and "previous or next" controls mirror. Keyboard arrow keys in
  sliders, tabs and carousels follow visual direction: in RTL the left arrow moves forward.

### Step 7. Motion, Transforms, Canvas And SVG

- `transform: translateX()` does not flip. Use a direction multiplier:
  `:root { --dir: 1 } [dir="rtl"] { --dir: -1 }` and
  `transform: translateX(calc(var(--dir) * 100%))`.
- Slide-in panels, toasts, carousels, marquees, skeleton shimmer and progress stripes all carry
  direction. Check each one.
- `scrollLeft` is zero at the start edge and goes negative in RTL in current browsers. Use
  `scrollIntoView` or `scrollBy` with a direction multiplier, and test.
- JavaScript geometry is physical. `getBoundingClientRect().left`, `offsetLeft`, pointer
  `clientX`, drag deltas and popover positioning need a direction-aware branch. Read the
  direction with `getComputedStyle(el).direction`.
- Canvas: set `ctx.direction` and `ctx.textAlign = "start"` and compute x positions from the
  right edge in RTL. Canvas does not inherit layout.
- SVG: text follows `direction` and `text-anchor: start`, but coordinates are physical.
  Either draw directional SVGs twice, or flip a group with `transform="scale(-1,1)"` and
  un-flip the text inside it.
- Charts: by default keep the numeric axis and time axis as they are in LTR and move only
  legends, labels and the surrounding layout. Confirm the convention with a native reviewer
  for the target market.

### Step 8. Email, PDF And Other Surfaces

Read `references/email-pdf-canvas.md` when the work includes HTML email, PDF generation,
canvas or third-party embeds. Email clients ignore much of modern CSS, so RTL email needs
`dir` attributes on tables and cells and explicit `align` values written per direction.

### Step 9. Test In Both Directions

Follow the routine in `references/test-routine.md`. Minimum:

1. Run the scanner. Zero `replace` findings, every `review` finding decided.
2. Open every page type in RTL and LTR at a wide and a narrow width. Check for horizontal
   overflow, clipped text, wrong-side icons and unflipped arrows.
3. Click through interactive parts: menus, dialogs, carousels, sliders, date pickers, forms
   with validation errors, toasts.
4. Read mixed strings: sentences that end with a Latin word, a number or a bracket.
5. Compare LTR before and after. No change is the pass condition.
6. Ask a native reader to look at the result. State clearly in the report if this did not
   happen.

When no translation exists yet, flip the source language with `dir="rtl"` on the root, or use
pseudo-localization with an RTL pseudo-locale (see the `pseudo-localization` skill). This
finds layout bugs but not text-order bugs.

## Rules That Must Hold

1. Direction is set by the `dir` attribute on the root element, from one lookup keyed by
   language.
2. No physical inline properties in new code. Every exception is scoped to a direction
   selector or marked `rtl:ignore` with a reason.
3. Direction never depends on a language selector or on a body class named after a language.
4. Never reverse strings, reorder characters or use `bidi-override` to fix display order.
5. Digits, phone numbers, email addresses, URLs, code and file paths stay left-to-right and are
   isolated from the surrounding text.
6. Injected text of unknown direction is isolated with `<bdi>`, `dir="auto"` or isolate
   characters.
7. Logos, media controls, clocks and photos are not mirrored.
8. The LTR rendering is unchanged by the RTL work.
9. Translated strings are never edited to fix a display bug. Fix the markup around them.

## Output Format

Report back with:

- Direction setup: where `dir` and `lang` are set and from what source.
- Scanner summary: files scanned, findings by level before and after, and the list of
  `review` items with the decision for each (flip, keep, override).
- Mirroring decisions: icons flipped, items deliberately not mirrored.
- Bidi fixes: each mixed-direction string pattern and the wrapper used.
- Test record: pages, widths, directions, interactions clicked, what was not tested.
- Open items that need a native reader or a design decision.

## Worked Example

Northwind Tools adds Arabic to an English store.

- The layout template gets `<html lang="{{ locale.lang }}" dir="{{ locale.dir }}">` from one
  locale table.
- The scanner reports 212 `replace` and 31 `review` findings. The team converts by component.
  LTR screenshots stay identical.
- Review decisions: the cart drawer slide (`translateX(100%)`) gets the `--dir` multiplier. The
  hero fade gradient gets an RTL override. The card shadow stays as it is, since it models light from above.
  The "play" icon on product videos stays unflipped. The "back to results" arrow flips.
- The order line "تم شحن الطلب رقم NT-48213 (3 منتجات)." showed the bracket on the wrong
  side when the order number came last. The number is wrapped in `<bdi>` and the paragraph gets
  `dir="rtl"` from the root.
- The phone field and email field get `dir="ltr"`. The search box gets `dir="auto"`.
- The order confirmation email is rebuilt with `dir="rtl"` on each table and `align="right"`
  on cells.
- Tests: 14 page types at 1280 and 375 in both directions, cart and checkout clicked through.
  Not tested: Outlook desktop rendering of the email. A native Arabic reader reviewed the
  storefront and reported two line-order issues, both fixed with `<bdi>`.

## Final Checklist

- [ ] `lang` and `dir` on `<html>` for every language, from one source of truth.
- [ ] Scanner: no `replace` findings left, every `review` finding decided and noted.
- [ ] No `row-reverse`, no CSS `direction`, no language-named classes used for direction.
- [ ] Directional icons flipped from an explicit list. Media controls, logos, clocks untouched.
- [ ] Dynamic values isolated with `<bdi>` or `dir="auto"`.
- [ ] Email, URL, phone, number and code fields forced LTR. Free-text fields `dir="auto"`.
- [ ] Transforms, slide animations, carousels and scroll code use a direction multiplier.
- [ ] Canvas, SVG, charts, maps and embeds checked one by one.
- [ ] Email and PDF templates carry explicit direction.
- [ ] Both directions tested at wide and narrow widths, with no horizontal overflow.
- [ ] LTR output unchanged.
- [ ] Native reader review done, or reported as not done.

## Common Mistakes

- Adding a second stylesheet full of `[dir="rtl"]` overrides. It drifts. Convert the base
  styles to logical properties and keep overrides for the few cases that need them.
- Flipping everything with `transform: scaleX(-1)` on the body. Text becomes mirror writing.
- Using `float: right` or `text-align: right` to "make it RTL". That is alignment, not
  direction. Punctuation and mixed text still break.
- Treating `margin: 0 8px 0 16px` as safe because it is a shorthand.
- Mirroring the play button, the clock or the logo.
- Fixing a wrong-side period by moving it inside the translated string. It breaks again in the
  next context. Fix the base direction.
- Forgetting `<bdi>` around user names. One Latin name at the end of an RTL sentence moves the
  final punctuation.
- Testing only static pages. Most RTL bugs live in drawers, carousels, tooltips and scroll code.
- Assuming `scrollLeft` is positive.
- Sending the LTR email template with translated text pasted in.
- Declaring it done without a native reader, and not saying so.

## Files In This Skill

- `scripts/scan_direction.py`: scanner described in Step 2. Python 3, standard library only.
- `references/logical-properties-map.md`: read when converting properties, shorthands or
  utility classes.
- `references/mirroring-guide.md`: read when deciding whether an element or icon flips.
- `references/bidi-text.md`: read before fixing any mixed-direction text.
- `references/email-pdf-canvas.md`: read for HTML email, PDF, canvas, SVG and embeds.
- `references/bugs-and-fixes.md`: read when a specific symptom shows up. One fix per bug.
- `references/test-routine.md`: read when planning or recording the test pass.
