---
name: brand-abstract-visuals
description: Produces coherent abstract images for articles and page sections as hand-written SVG built from brand tokens, in place of generic stock or AI imagery. Defines a visual grammar (a few shapes, a grid, rules for density and color), maps an article's idea to a composition, and makes hero, mid and closing variants that belong together. Covers alt text, contrast, decorative versus informative images, file size, cliches to avoid and a review routine. Includes three example SVGs, a deterministic generator for first drafts and a checker for palette and structure rules. Use when someone says "make a hero image for this article", "blog images that match our brand", "our article images look like stock", "abstract illustration from our colors", "SVG header for this post", or when a set of articles needs images that are distinct from each other yet clearly from one brand.
license: MIT
---

# Brand Abstract Visuals

## What This Skill Produces

1. A one-page visual grammar for the brand: shapes, grid, line weights, color roles, density limits.
2. For each article or section, a set of SVG files that belong together:
   - `hero.svg` (1200 x 675): the whole idea.
   - `mid.svg` (1200 x 800): the mechanism, placed after the first main section.
   - `closing.svg` (1200 x 675): the resolution, usually on the dark background.
3. Alt text for each image, or a decision that it is decorative.
4. A passed check from `scripts/svg_check.py`.

The images are abstract diagrams of an idea. They carry no words, no photos and no stock icons. They are small text files that scale to any size and can be edited by hand.

## When To Use And When Not

Use it when:
- Articles, guides or landing page sections need images and the brand has no illustration budget.
- Existing images are generic stock or look machine-made and unrelated to each other.
- A site needs dozens of images that are each different yet plainly one family.

Do not use it for:
- Charts of real data. Those need a charting approach with axes, labels and a data table.
- Product screenshots, portraits or anything that must show a real thing.
- Logos and icons.
- Brands whose identity is photographic or hand-drawn. An abstract line system would fight it. Say so and stop.

## What To Ask Or Find First

| Input | Why |
|---|---|
| Brand tokens: two light surfaces, two dark surfaces, a strong line color, a soft line color, one accent | The only colors allowed. See the `brand-book-builder` skill |
| Any shapes already in the brand: logo geometry, patterns on the site | The grammar should grow from these |
| Where the images appear and at what sizes | Sets detail level. A card thumbnail cannot hold fine detail |
| The article: title, summary, and the argument in one sentence | The composition comes from the argument, not the topic |
| Other images already published | New images must not be confusable with them |
| Whether the page adds its own caption or overlay | Decides alt text and how much empty space to leave |

If the article's argument cannot be stated in one sentence, ask the author. Do not illustrate the topic label. "An article about pricing" gives nothing to draw. "Raise prices in small steps, not one jump" does.

## Workflow

### Step 1. Define The Visual Grammar Once

Read `references/visual-grammar.md`. Decide and write down:

- Primitives: three or four from the list (dot, ring, straight line, arc, bar, square). No more.
- Grid: one unit, for example 75 px on a 1200 px canvas, giving 16 columns. Every center and endpoint sits on the grid.
- Line weights: two. A fine one (1.5) and a strong one (3).
- Node sizes: two or three fixed radii.
- Color roles: background gradient, grid dots, soft lines, strong lines, one accent.
- Accent rule: one accent element per image. It marks the point of the image.
- Density: a ceiling on elements per image, for example 40.
- Backgrounds: a light one for most images, a dark one used sparingly.

Save this as `visual-grammar.md` next to the images. Every later image follows it. If the brand already has a geometric motif, base the primitives on it so the images look native to the site.

### Step 2. Reduce The Article To One Idea

Write three lines:

1. The argument in one sentence.
2. The relation at its heart, as a verb: narrow, split, repeat, compare, stack, connect, grow, block.
3. What changes between the start and the end of the article.

### Step 3. Choose A Composition

Read `references/idea-to-composition.md`. Match the verb to a composition:

| Relation | Composition |
|---|---|
| Many become one, focus, choosing | Converge |
| One becomes many, reach, distribution | Diverge |
| Steps in order, process, timeline | Sequence |
| Selection, criteria, quality gates | Filter |
| Relationships, ecosystem, partners | Network |
| Depth, foundations, architecture | Layers |
| Two approaches side by side | Compare |
| Feedback, iteration, routine | Cycle |

Check the published images. If the last two articles used the same composition, either pick the second-best match or change count, position and direction enough that the two cannot be confused in a listing.

### Step 4. Plan The Three Variants As One Story

| Variant | Shows | Typical treatment |
|---|---|---|
| Hero | The whole idea at a glance | Light background, widest view, accent at the focal point |
| Mid | How it works: the mechanism or the turning point | Light background, closer view of one part, taller canvas |
| Closing | The state after: the result or the next step | Dark background, fewest elements |

The three share grid unit, line weights, node sizes, palette and the accent element. A reader who sees them apart should still pair them. Carry one element through all three, for example the accent node, so they read as a sequence.

### Step 5. Draft

Either write the SVG by hand, starting from the closest file in `assets/`, or generate a first draft:

```
python3 scripts/generate_visual.py --tokens tokens.json --slug my-article \
  --composition converge --variant hero --out hero.svg \
  --title "Many options narrowing to one chosen path"
```

The generator is deterministic. The same slug, composition and variant always give the same file, and a different slug changes counts and positions. Treat its output as a sketch.

### Step 6. Edit By Hand Until It Says The Idea

This step is the skill. Open the SVG and change it so the picture matches the argument:

- Set counts to mean something. If the article names three criteria, draw three gates.
- Move the accent to where the point of the article lands.
- Remove anything that does not carry meaning. Empty space is part of the composition.
- Keep every coordinate on the grid.
- Order the layers: background, grid, soft lines, strong lines, nodes, accent on top.

Structure rules for the file:
- `viewBox` only, no fixed `width` or `height`.
- Colors as token hex values. No named colors.
- No `text` elements, no raster images, no external references, no scripts.
- Group similar elements in `g` with shared attributes. It keeps files small and editable.
- One short comment per group saying what it stands for.

### Step 7. Write Alt Text Or Mark As Decorative

Decide per placement:

- Informative: the image adds meaning. Use `role="img"` and a `title`, and give the page's `img` element alt text that states the idea, for example "Many options narrowing to one chosen path". Describe the meaning, not the shapes.
- Decorative: the image only sets mood next to text that already says everything. Use `aria-hidden="true"` in the SVG and an empty `alt=""` on the `img` element.

Contrast: lines and nodes that carry meaning must reach 3 to 1 against the background. Soft lines and grid dots may be fainter because they are supportive. Check the accent against both ends of the background gradient.

### Step 8. Check And Optimize

```
python3 scripts/svg_check.py hero.svg mid.svg closing.svg --tokens tokens.json
```

Fix every error. Then check size: a hand-written image in this style is usually 1 to 5 KB. Above 30 KB something is wrong, most often too many elements or exported editor data. Read `references/optimization-and-accessibility.md` for the details.

### Step 9. Review At Real Size

Render the three images and look at them:

1. At full article width.
2. At listing thumbnail size, about 300 px wide. The idea should still read.
3. Side by side with the last five published heroes. No two should be mistaken for each other.
4. In grayscale. The accent should still stand out by size or position.
5. Against the cliche list in `references/cliches-to-avoid.md`.

Ask one question last: if the title were hidden, would someone who has read the article say "yes, that is the idea"? If not, return to Step 2. A person should make this call. It is a judgment about meaning.

## Rules That Must Hold

1. Only token colors.
2. One accent element per image. Two at most when the idea is a pair.
3. Three or four primitives across the whole brand, two line weights.
4. Everything on the grid.
5. No text, photos, stock icons or emoji inside the image.
6. The composition follows the article's argument, not its category.
7. Hero, mid and closing share grid, weights, sizes and one carried element.
8. Each image is either labeled (role and title) or hidden from assistive technology. Never neither.
9. Meaning-carrying strokes reach 3 to 1 contrast.
10. Files are self-contained and load nothing from the network.

## Scripts

| Script | What it does | Command |
|---|---|---|
| `scripts/generate_visual.py` | Writes a deterministic first-draft SVG from tokens, a slug, a composition and a variant. Eight compositions: converge, diverge, sequence, filter, network, layers, compare, cycle. | `python3 scripts/generate_visual.py --tokens TOKENS.json --slug SLUG --composition NAME --variant hero\|mid\|closing --out FILE.svg (--title "Alt text" \| --decorative) [--dark\|--light] [--unit 75]` |
| `scripts/svg_check.py` | Checks SVG files: palette only, accent count, no text, no raster, no external references, viewBox, accessibility labeling, file size, duplicate ids. Notes when files in a set use different stroke widths. Exit code 1 on any error. | `python3 scripts/svg_check.py FILE.svg [...] --tokens TOKENS.json [--max-kb 30] [--max-accent 2] [--allow-text] [--format text\|json]` |

Both use the Python 3 standard library only and never touch the network. `assets/tokens.example.json` shows the token file.

## Output Format

```
images/<article-slug>/
  hero.svg
  mid.svg
  closing.svg
  alt.md        (one line of alt text per image, or "decorative")
visual-grammar.md   (once per brand)
tokens.json         (once per brand)
```

Some channels do not render SVG, for example most email clients and several social networks. For those, render the SVG to PNG at twice the display size and ship the PNG.

## Reference Files

- `references/visual-grammar.md` - read at Step 1. How to choose primitives, grid, weights and density, with a template.
- `references/idea-to-composition.md` - read at Steps 2 to 4. Each composition, what it says, how to vary it, and a worked example for a fictional article.
- `references/cliches-to-avoid.md` - read at Step 9. The list, by industry, and what to draw in place of each.
- `references/optimization-and-accessibility.md` - read at Steps 7 and 8. Alt text patterns, contrast, file hygiene, raster fallbacks.
- `assets/example-hero.svg`, `assets/example-mid.svg`, `assets/example-closing.svg` - one finished set in an invented palette.
- `assets/tokens.example.json` - the invented palette as a token file.

## Final Checklist

- [ ] `visual-grammar.md` exists and this image follows it.
- [ ] The argument is written in one sentence and the composition matches its verb.
- [ ] Counts and positions in the image correspond to something in the article.
- [ ] One accent element, placed at the point of the idea.
- [ ] All coordinates on the grid. Two line weights.
- [ ] Hero, mid and closing share one carried element.
- [ ] `svg_check.py` reports no errors.
- [ ] Alt text written, or image marked decorative.
- [ ] Reads at 300 px wide and in grayscale.
- [ ] Not confusable with the last five published heroes.
- [ ] Nothing from the cliche list.
- [ ] PNG fallback rendered for channels that need it.

## Common Mistakes

- Illustrating the category ("an article about growth, so an arrow going up").
- Recoloring one composition for every article. Readers stop seeing the images.
- Decorating. Extra rings and dots that mean nothing dilute the one that does.
- Three accent colors. The eye then has no place to land.
- Off-grid placement by eye. Small misalignments read as carelessness.
- Putting the headline inside the image. It cannot be translated, read by assistive technology or reflowed.
- Shipping the generator output unedited.
- Exporting from a drawing tool with editor metadata and long decimal coordinates.
- Giving alt text that lists shapes ("circles and lines") when the image stands for an idea.
- Using the dark background for every image. It loses its role as the closing note.
