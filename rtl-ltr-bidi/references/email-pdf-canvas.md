# Email, PDF, Canvas, SVG And Embeds

Read this when the work reaches surfaces that do not behave like a modern browser page.

## HTML Email In RTL

Email clients strip or ignore much CSS. Logical properties, `:dir()` and often `<style>` blocks
cannot be relied on. Build a separate RTL variant of each template, generated from the same
source where the tooling allows.

Rules:

1. Put `dir="rtl"` and `lang` on `<html>`, on `<body>`, and on the outer wrapper table. Some
   clients drop the `<html>` and `<body>` tags and keep only inner markup.
2. Put `dir="rtl"` on every layout `<table>` and on text cells. Do not count on inheritance.
3. Use the `align` attribute and inline `text-align` together, written out per direction:
   `<td align="right" style="text-align:right;">` in the RTL template. `start` and `end`
   values are not safe in email.
4. Multi-column rows: a table with `dir="rtl"` lays its cells out right to left, so the first
   cell in source is the rightmost. Keep source order logical (first cell is first in reading)
   and let `dir` place it. Check clients that ignore `dir` on tables and, where needed, use the
   known column-stacking patterns for those clients.
5. Physical paddings and margins must be swapped by hand or by the build:
   `padding: 0 0 0 16px` becomes `padding: 0 16px 0 0`. Prefer symmetric padding to reduce
   the work.
6. Images with direction (arrows, ribbons, rounded corners on one side) need mirrored files.
7. Buttons: keep the button table centered or `align="right"`. An arrow in the label must
   point toward the reading end. Use a character that matches (`←` in RTL) or none.
8. Bulleted lists render inconsistently in RTL across clients. Table-based bullets with
   explicit `dir` are more predictable.
9. Mixed-direction text: `<bdi>` support varies. Use `<span dir="ltr">` for numbers, order
   codes, URLs, addresses in Latin script and email addresses. In subject lines and preheaders
   only direction marks are available: start an RTL subject that begins with a Latin word or a
   number with RLM (U+200F).
10. Merge fields (first name, company) can be in either direction. Wrap them in a `dir="auto"`
    span where supported, and test with a Latin and an RTL value.
11. The plain text part has no direction markup. Keep lines short, avoid mixing scripts on one
    line, and put numbers and links on their own lines.
12. Fonts: declare a stack that names fonts with the script on common platforms. A Latin-only
    web font falls back per character and mixes weights.

Test in the clients the audience uses, at least one webmail, one desktop client and one mobile
client, in both light and dark modes. Rendering test services help, but say which clients were
actually checked. See the `multilingual-email-kit` skill for the wider template system.

## PDF

- HTML to PDF engines based on a browser follow `dir` and logical properties like a page. Check
  the engine and its version, since older or non-browser engines may lack bidi or shaping.
- Arabic and other joined scripts need shaping (letters change form by position). If the PDF
  shows separated or reversed letters, the engine lacks shaping or the font lacks the glyphs.
  Change the engine or embed a font that covers the script.
- Embed fonts. A PDF that relies on viewer fonts will substitute and may lose RTL glyphs.
- Page-level items mirror: page number position, header and footer alignment, margins for
  binding (the binding edge is on the right for RTL books), table column order, list markers.
- Tables that break across pages: check that repeated headers keep the mirrored order.
- Text extraction and search: test copy and paste and search for an RTL word. Logical order
  must be preserved in the text layer.
- Tagged PDF for accessibility: set the document language and the reading order.
- Low-level PDF libraries that place text by coordinates do no bidi at all. You must run a
  bidi and shaping step first, or switch to an HTML-based route.

## Canvas

Canvas does not inherit layout direction for coordinates.

```js
const rtl = getComputedStyle(canvas).direction === "rtl";
ctx.direction = rtl ? "rtl" : "ltr";
ctx.textAlign = "start";
const x = rtl ? canvas.width - padding : padding;
ctx.fillText(label, x, y);
```

- `ctx.direction = "inherit"` takes the direction of the canvas element.
- `measureText` works on the shaped string. Do not measure character by character in joined
  scripts.
- Mixed-direction labels follow the bidi algorithm inside one `fillText` call. Splitting a
  string into several calls breaks order. Use isolate characters around inserted values.
- Mirror the drawing code for layout (legend side, axis label side), not the canvas bitmap.
- Canvas text is not accessible text. Provide the same information in the DOM.

## SVG

- `<text>` follows `direction` and bidi rules. Use `text-anchor="start"`, which is the reading
  start, and compute `x` from the mirrored edge in RTL.
- Coordinates are physical. For a directional graphic, wrap shapes in a group and flip it:

```html
<svg viewBox="0 0 200 40">
  <g transform="translate(200 0) scale(-1 1)">  <!-- only in RTL -->
    <path d="..."/>
  </g>
  <text x="..." y="...">not inside the flipped group</text>
</svg>
```

- Keep text out of flipped groups, or it becomes mirror writing.
- Inline SVG icons inherit `currentColor` and can be flipped with the icon class from the
  mirroring guide. SVG used as `background-image` needs a separate mirrored file or a flipped
  pseudo-element.

## Charts

- Default: keep value and time axes as in LTR. Move the y-axis labels and legend to follow
  layout only if the charting library supports it cleanly.
- Tooltips and labels contain mixed text and numbers. Isolate values.
- Set the library's locale and direction options before writing overrides. Many have them.
- Ask a native reviewer from the target market whether time should run right to left in that
  context. Conventions differ by country and by domain.

## Third-Party Embeds And Widgets

- Check each embed for a language and direction option: maps, video players, chat widgets,
  consent banners, payment fields, date pickers, rich text editors.
- An iframe does not inherit `dir`. Pass the locale through the embed URL or its configuration.
- If a widget has no RTL mode, contain it: give its wrapper `dir="ltr"` so it at least renders
  as designed, and note it in the report as a known gap.
- Rich text editors need per-paragraph direction controls for mixed content. Verify that saved
  HTML keeps `dir` attributes.

## Native Controls

- `<select>`, date and time inputs, range sliders, scrollbars and `<progress>` follow `dir`
  from the nearest ancestor. Custom replacements must be built to do the same.
- The scrollbar of a scrolling container moves to the left in RTL. Check sticky elements and
  shadows next to it.
