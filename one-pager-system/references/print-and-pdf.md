# Print And PDF

## Contents

1. Page Setup In CSS
2. Exporting From The Browser
3. Exporting From A Command Line
4. Checks On The PDF
5. Fonts
6. Images And Graphics
7. Working With A Commercial Printer
8. Accessibility Of The PDF

## 1. Page Setup In CSS

The template sets:

- `@page` rules with zero margin and an explicit size, one named page for A4 and one for Letter.
- Each side as a `.page` element with a fixed width and height equal to the sheet, `overflow: hidden`, and a page break after it.
- `print-color-adjust: exact` so background colors and bands print.
- Sizes in millimeters and points, not pixels, so the layout is the same at any zoom.

The fixed height is deliberate. Content that does not fit is clipped, not pushed to a third page, and the on-screen check flags it.

## 2. Exporting From The Browser

In a Chromium-based browser such as Chrome or Edge:

1. Open the HTML file.
2. Confirm there is no red outline or warning bar.
3. Print, destination "Save as PDF".
4. Paper size: match the template (A4 or Letter).
5. Margins: None.
6. Options: Background graphics on. Headers and footers off.
7. Scale: 100 percent.

Other browsers handle named pages, logical properties and color printing differently. If the output differs, use a Chromium-based browser for export.

## 3. Exporting From A Command Line

Chromium-based browsers have a headless print mode. The usual shape is:

```
<browser> --headless --no-pdf-header-footer --print-to-pdf=one-pager.pdf file:///absolute/path/one-pager.html
```

Use an absolute `file:///` URL. Flag names vary between versions, so check the help output of the installed browser. Automation libraries that drive a browser can do the same and can also take page screenshots for review.

## 4. Checks On The PDF

| Check | How |
|---|---|
| Page count is 2 | PDF viewer, or any PDF library |
| Page size | Document properties: 210 by 297 mm or 8.5 by 11 in |
| Nothing clipped | Look at all four edges of both pages at 200 percent |
| Links | Click every link and the button. Check `mailto:` too |
| Text is text | Select a line. If nothing selects, the text was turned into an image |
| Fonts | Document properties list the brand font as embedded. No unexpected fallback |
| Colors | Bands and buttons are filled, not white |
| File size | Under about 2 MB for email. Large files usually mean large images |
| Title | The PDF title comes from the HTML `title`. Make it meaningful |

Look at the PDF itself, every time. A layout that is right in the browser can still break at export.

## 5. Fonts

- Load brand fonts with `@font-face` from local files (WOFF2). Then the file works offline and the export embeds the font.
- Check the font license allows embedding in PDFs.
- Give every script its own fallback in the stack.
- Avoid characters the font lacks, such as arrows or unusual symbols. Draw arrows as inline SVG so they do not fall back to another font.

## 6. Images And Graphics

- Prefer inline SVG for logos, icons and line art. It stays sharp at any size.
- For photos, use at least 300 pixels per inch at the printed size. A photo 60 mm wide needs about 700 pixels.
- Do not depend on remote images. Embed or reference local files.
- Every meaningful image needs alternative text. Decorative art gets `aria-hidden="true"`.

## 7. Working With A Commercial Printer

A browser export is right for screen, email and office printers. For offset or professional digital print, ask the printer first. They may need:

- Bleed (usually 3 mm) and crop marks. The template has neither. A band that touches the page edge will show a thin white border on an office printer, which cannot print to the edge.
- CMYK or spot colors. A browser exports RGB. The printer or a designer converts and proofs.
- A specific PDF standard such as PDF/X.
- Minimum line weights and type sizes for reversed text on dark bands.

Tell the owner plainly: the browser PDF is a proof and a digital deliverable. A print-ready file for a press is a separate step, usually done in a layout tool by a designer.

## 8. Accessibility Of The PDF

- Keep a logical source order in the HTML: it becomes the reading order.
- Use real headings (`h1`, `h2`, `h3`) and real links.
- Set `lang` on the `html` element.
- Browser exports produce limited tagging. If the PDF must meet a formal accessibility standard, it needs checking and repair in a dedicated tool by someone who knows PDF accessibility. Offer the HTML version as an accessible alternative.
