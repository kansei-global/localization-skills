# Visual Grammar

A visual grammar is a short set of rules that makes every image look like it came from the same hand. Define it once per brand. Keep it to one page.

## Contents

1. Choosing Primitives
2. The Grid
3. Line Weights And Node Sizes
4. Color Roles
5. Backgrounds
6. Density
7. What The Grammar Forbids
8. Grammar Template

## 1. Choosing Primitives

Pick three or four. Fewer is better.

| Primitive | Reads as | Good for brands that are |
|---|---|---|
| Dot (small filled or open circle) | A thing, an option, a person, a market | Almost any |
| Ring (unfilled circle) | Scope, focus, reach | Calm, precise |
| Straight line | A path, a link, a rule | Direct, technical |
| Arc | Movement, a cycle, a soft boundary | Warm, fluid |
| Bar (short thick line) | A gate, a threshold, a quantity | Structured, practical |
| Square or rounded square | A unit, a block, a container | Solid, modular |

Start from what the brand already owns. If the logo is built from circles, use dots and rings. If the site uses angular panels, use lines and squares. A grammar that echoes existing geometry looks native. One that ignores it looks pasted on.

Do not copy another company's recognizable visual system. Shapes are common property. A distinctive arrangement that people associate with one brand is not yours to reuse.

## 2. The Grid

- Choose one unit that divides the canvas width evenly. On a 1200 px canvas, 75 px gives 16 columns and 9 rows at 675 px high.
- Elements sit on cell centers: x = (column + 0.5) x unit.
- Radii are simple fractions or multiples of the unit.
- Diagonals connect grid points. No free angles.
- A faint dot at each cell center, at low opacity, gives the surface texture and makes the grid part of the look. It is optional.

The grid is what makes two images by different people on different days match.

## 3. Line Weights And Node Sizes

| Element | Default | Role |
|---|---|---|
| Fine line | 1.5 | Supporting links, rings, alternatives |
| Strong line | 3 | The main path, the gate, the thing the article is about |
| Small node | radius 6 | An end point, a stop |
| Node | radius 9 | An option, an item |
| Accent node | radius 15 | The point of the image |

Values are in canvas units on a 1200 px wide viewBox. Because SVG scales, they stay in proportion at any display size. If images are mostly shown small, raise the fine line to 2.

## 4. Color Roles

Seven tokens are enough:

| Token | Role |
|---|---|
| `paper`, `paper_alt` | Two ends of the light background gradient |
| `ink`, `ink_alt` | Two ends of the dark background gradient |
| `line` | Strong lines and node outlines on light. Grid dots on dark |
| `line_soft` | Soft lines and grid dots on light. Lines on dark |
| `accent` | One element per image |

Rules:
- The accent is for meaning, never for decoration.
- Opacity may be used to step lines back (0.25 to 0.9). Do not introduce new hex values to get a lighter tone.
- Check contrast: `line` on both light surfaces and `line_soft` on both dark surfaces at 3 to 1 or more. The accent on every surface it sits on at 3 to 1 or more. `line_soft` on light is supportive and may be lower.

A narrow gap between two background tones keeps the gradient quiet. A wide gap makes the background compete with the drawing.

## 5. Backgrounds

- Light, the default: a soft gradient between two close light tones.
- Dark, used sparingly: for the closing image or for one image in a long article, as a change of pace.
- Avoid flat pure white and flat pure black unless the brand's surfaces are exactly that. An image that matches the page background has no edge and floats.
- No texture images, no blur filters with large radii. They inflate files and render unevenly.

## 6. Density

- Set a ceiling on drawn elements, for example 40 per image, not counting the grid pattern.
- Keep a clear zone: at least one grid unit free at every edge, except for a line that deliberately runs off the canvas to suggest continuation.
- If the page overlays a title on the image, keep that area empty and say where it is in the grammar.
- Roughly half the canvas should be empty.

## 7. What The Grammar Forbids

Write the list down so it is not argued each time. Typical entries:

- No text, numbers or letters.
- No photos or raster textures.
- No stock icons, no emoji.
- No drop shadows, bevels or 3D effects.
- No more than one accent element (two when the idea is a pair).
- No colors outside the tokens.
- No objects from the cliche list.

## 8. Grammar Template

```
# Visual Grammar: [Brand]

Version [0.1], [date], owner [role]

Primitives: [dot, ring, straight line]
Grid unit: [75] on a [1200] wide canvas
Line weights: fine [1.5], strong [3]
Node radii: [6, 9], accent [15]
Tokens: paper [#], paper_alt [#], ink [#], ink_alt [#], line [#], line_soft [#], accent [#]
Accent rule: [one element per image, marks the point of the idea]
Backgrounds: light for hero and mid, dark for closing
Density ceiling: [40] elements, [1] unit clear at edges
Overlay zone: [none / lower left third kept empty]
Canvas sizes: hero [1200 x 675], mid [1200 x 800], closing [1200 x 675]
Forbidden: [list]
Carried element across a set: [the accent node]
```
