# Optimization And Accessibility

## Contents

1. Decorative Or Informative
2. Writing Alt Text
3. Marking Up The SVG And The Page
4. Contrast
5. Motion
6. File Hygiene
7. Size Budget
8. Raster Fallbacks
9. Review Routine

## 1. Decorative Or Informative

| The image is | When | Treatment |
|---|---|---|
| Informative | It expresses the article's idea and a reader who cannot see it would miss something | Text alternative required |
| Decorative | The surrounding text already says everything and the image only sets tone | Hidden from assistive technology |

A hero image at the top of an article is usually informative in a light way: one short phrase is enough. A divider graphic between sections is decorative. Decide per placement. The same file can be informative in an article and decorative in a listing card that already shows the title.

## 2. Writing Alt Text

- Say what the image means, not what it is made of. "Many options narrowing to one chosen path", not "circles connected by lines to an orange circle".
- One phrase or sentence, usually under 125 characters.
- No "image of" or "graphic showing".
- Do not repeat the headline word for word. If the alt text would only repeat the headline, the image is decorative in that placement.
- Translate alt text along with the article. Add it to the translation file.

## 3. Marking Up The SVG And The Page

Inline SVG or SVG file, informative:

```
<svg viewBox="0 0 1200 675" role="img" aria-labelledby="t">
  <title id="t">Many options narrowing to one chosen path</title>
  ...
</svg>
```

Referenced from a page:

```
<img src="hero.svg" alt="Many options narrowing to one chosen path" width="1200" height="675">
```

Decorative:

```
<svg viewBox="0 0 1200 675" aria-hidden="true"> ... </svg>
<img src="divider.svg" alt="" width="1200" height="200">
```

Always give `width` and `height` on the `img` element so the page does not jump while loading. When the SVG is used through `img`, the page's `alt` attribute is what assistive technology reads. The `title` inside the file is a backup for when the file is opened directly.

If several inline SVGs sit on one page, make their internal `id` values unique (gradients, patterns, titles). Duplicate ids make one image borrow another's gradient.

## 4. Contrast

- Shapes that carry meaning: at least 3 to 1 against the background behind them (the WCAG threshold for graphical objects).
- Check against both ends of a background gradient.
- Supportive elements such as grid dots and soft lines may be fainter. The image must still make sense without them.
- Do not rely on the accent hue alone. Give the accent element a different size or position too, so the image works in grayscale and for readers with color vision differences.

## 5. Motion

Static by default. If animation is added later:
- Keep it slow and small, and stop it after a few seconds or on user request.
- Respect the reader's reduced-motion setting and show the static image in that case.
- Nothing may flash.

## 6. File Hygiene

Hand-written SVG is already small. Keep it that way:

- One `viewBox`. No fixed size on the root.
- Coordinates with at most one decimal.
- Shared attributes on a `g`, not repeated on every child.
- Use a `pattern` for the dot grid, not hundreds of circles.
- Basic shapes (`circle`, `rect`, `line`, `path`). No embedded fonts, no raster images, no filters with large blur.
- No editor metadata, no hidden layers, no unused `defs`.
- Short, meaningful ids.
- No scripts and no links to other files.

If a file came out of a drawing program, clean it with an SVG optimizer and then read the result by eye. Optimizers can remove `title` elements and `viewBox` under some settings. Check both are still there.

## 7. Size Budget

| File | Typical | Investigate above |
|---|---|---|
| One image in this style | 1 to 5 KB | 30 KB |
| A set of three | Under 15 KB | 60 KB |

On the server, SVG compresses well with standard text compression. Make sure it is served with the SVG content type.

## 8. Raster Fallbacks

Some places do not render SVG: most email clients, several social networks, some messaging previews, and link preview images.

- Render to PNG at twice the display size. For a 1200 x 675 slot, render 2400 x 1350.
- Social link previews commonly use about 1200 x 630. Leave the outer part of the canvas free of important elements so cropping does not cut the idea.
- Keep the SVG as the source. Regenerate the PNG when the SVG changes.
- A headless browser screenshot or any SVG rasterizer works. Look at the PNG afterward: gradients and patterns occasionally render differently.

## 9. Review Routine

For each set, in this order:

1. Run `svg_check.py`. Zero errors.
2. Open each file directly in a browser. Nothing missing, nothing clipped.
3. View at 300 px wide. The idea still reads.
4. View in grayscale. The focal point is still clear.
5. Place the three images in a row. They are one family.
6. Place the hero next to the last five published heroes. No two alike.
7. Read the alt text aloud without looking at the image. It matches the article's argument.
8. Check the cliche list.
9. A second person looks and says in their own words what the image means. If their sentence is far from the argument, revise.
