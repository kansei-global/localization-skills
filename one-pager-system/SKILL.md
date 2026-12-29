---
name: one-pager-system
description: A reusable blueprint for a two-sided A4 or Letter sales one-pager - the job of each side, a fixed section order, word budgets per block, hierarchy and grid, where proof goes, one call to action, print and PDF requirements, a version for a right-to-left language and a review checklist. Ships an HTML and CSS print template that produces a clean two-page PDF from the browser, a right-to-left sample, and a script that checks copy against the word budgets. Use when someone says "make a one-pager", "I need a sell sheet", "create a leave-behind for sales", "two-page PDF about our service", "turn this deck into a one-pager", "our one-pager is too crowded", "make the one-pager in Hebrew or Arabic", or when a short print or PDF piece has to carry a promise, the proof and one next step.
license: MIT
---

# One-Pager System

## What This Skill Produces

1. A copy deck: every block of the one-pager written to a word budget, with sources for every number.
2. `one-pager.html` plus `one-pager.css`: a two-page layout that prints to PDF from a Chromium-based browser at A4 or US Letter size.
3. A PDF with exactly two pages and working links.
4. Optionally a right-to-left version built from the same structure.
5. A completed review checklist.

"One-pager" here means one sheet, two sides. A single-sided version is the first side plus the call to action band.

## When To Use And When Not

Use it when:
- Sales needs one document to send after a first call or leave after a meeting.
- A buyer will forward something to a colleague who was not in the room.
- A deck or a long web page has to be reduced to its core.

Do not use it for:
- Working out the message. If nobody can state the position and the three pillars, run the `positioning-pillars` skill first.
- A brochure, a case study or a price list. Each has a different job.
- Email. Clients strip modern CSS. See the `multilingual-email-kit` skill.
- Producing a translation. This skill prepares the layout for another language. The words come from a translator and a native reviewer.

## What To Ask Or Find First

| Input | Why |
|---|---|
| Who reads it, and where (screen, print, forwarded PDF) | Sets density and type size |
| The one thing the reader should do next | There is exactly one primary call to action |
| Position sentence and three pillars or offers | Side 1 is built from these |
| Proof: three to five numbers with source and year, a quote with permission, client names with permission | Side 2 is built from these |
| How a client starts: three or four steps | The "getting started" block |
| Brand tokens: colors, fonts, logo file | From the brand book. See the `brand-book-builder` skill |
| Paper size: A4, Letter or both | Changes the available height by about 18 mm |
| Languages, including any right-to-left language | Decides whether the RTL routine is needed |
| Legal lines that must appear | Footnotes take real space |

If proof is thin, say so before designing. A one-pager with two honest numbers is better than one with four borrowed ones. Do not invent figures, quotes or client names to fill a block. Remove the block and let the layout breathe.

## Workflow

### Step 1. Fix The Job Of Each Side

| Side | Job | The reader should think |
|---|---|---|
| 1 | The promise: what changes for the buyer, and what is offered | "This is for someone like me, and I understand what they do." |
| 2 | The proof and the next step: evidence, how to get started, one action | "Others like me did this. Starting is easy. I know what to do." |

Readers scan before they read. Side 1 must work when only the headline, subhead, proof line and three card titles are read. Side 2 must work when only the numbers and the button are read.

### Step 2. Follow The Section Order

Side 1:
1. Hero band: logo, kicker, headline, subhead, a proof line with one or two figures.
2. Context: the buyer's situation in one short paragraph, next to a callout that states the shift the company offers.
3. Offers: a section title and three cards. Each card has a name, the outcome in one line, and a short body. The middle card may be featured.
4. Footer strip: name and "1 / 2".

Side 2:
1. Results: a section title and three or four figures, each with a label and one line of context.
2. Getting started: three or four numbered steps.
3. Trust: one quote with attribution, and client names or logos if permitted.
4. Call to action band: kicker, title, one button, one quieter secondary link, contact row.
5. Footnotes and footer strip.

Keep the order. Change it only with a reason that can be said in one sentence. Read `references/section-blueprint.md` for the purpose, budget and rules of each block.

### Step 3. Write The Copy Deck To Budget

Write in a plain document first, not in the layout. Use `assets/copy-deck-template.md`. Budgets are ceilings, not targets. Full details are in `references/section-blueprint.md`. The main ones:

| Block | Budget (words) |
|---|---|
| Headline | 10 |
| Subhead | 22 |
| Hero proof line | 22 |
| Context paragraph | 45 |
| Callout | 8 title, 30 body |
| Each offer card | 4 name, 12 outcome, 28 body |
| Each result | 3 label, 14 context |
| Each step | 3 name, 18 text |
| Quote | 30 |
| Call to action title | 12 |
| Button | 5 |

Totals: about 300 to 450 words across both sides reads well. Above about 600 the piece stops being scanned.

Rules for the copy:
- Outcome first. Each card leads with what the buyer gets, then how.
- Positive framing. State the situation without mocking the reader or listing their failures.
- The hero figures and the results figures are different numbers. Do not repeat one fact to fill space.
- Every number has a source and year in a footnote, or is labeled as the company's own data.
- One primary action. The secondary link is for readers who are not ready, and it must look quieter.
- No promise of results the company does not control.

### Step 4. Set Up The Template

1. Copy `assets/one-pager-template.html` and `assets/one-pager.css` into the project. The template is filled with copy for a fictional company so the layout can be judged at once.
2. Set `lang` and `dir` on the `html` element. Add `class="letter"` for US Letter.
3. Replace the tokens in `:root` at the top of the CSS with the brand's colors and font stack. Check every text and background pair for contrast (4.5 to 1 for body text). The `brand-book-builder` skill has a script for this.
4. To use a brand font, add `@font-face` rules that load local font files. Do not link to a remote font service if the file must work offline or be archived.
5. Replace the logo with the brand's inline SVG. Replace the hero line art with a simple brand graphic or remove it.

### Step 5. Place The Copy And Check Budgets

Replace the text block by block. Keep the `data-block` and `data-max-words` attributes. Then run:

```
python3 scripts/word_budget.py one-pager.html
```

The script lists each block with its count and budget, and fails if a block is over or if there is not exactly one primary call to action target. For languages written without spaces, use `--count chars` and set character budgets.

### Step 6. Check Fit In The Browser

Open the HTML file in a Chromium-based browser. The template runs a small local check: a page whose content is taller than the sheet gets a red outline and a warning bar. If that happens, cut copy. Do not shrink type below the floors and do not reduce the margins to make text fit.

Type floors for print: body 9.5 pt, secondary 8.5 pt, footnotes 6.5 pt.

### Step 7. Review Hierarchy And Alignment

Look at each side at arm's length or at 50 percent zoom:
- Is there one clear entry point per side (headline on side 1, numbers on side 2)?
- Do the three cards line up: names, outcomes and bodies each on a shared line?
- Are there two dark zones at most (hero and call to action band)?
- Is the button the single most prominent interactive element on side 2?
- Is there white space between sections, or has every gap been filled?

### Step 8. Build The Right-To-Left Version

Only if needed. Read `references/rtl-version.md` first. Start from `assets/one-pager-rtl-sample.html`. In short: set `dir="rtl"` and the language, replace copy with text supplied by a translator, wrap numbers, Latin names and addresses in `bdi`, mirror directional art but never the logo, remove letter-spacing, and verify the rendered result with a native reader. Do not write the translated copy yourself and present it as final.

### Step 9. Export The PDF

Read `references/print-and-pdf.md`. Print from the browser with margins set to none and background graphics on. From a command line, a headless Chromium-based browser can do the same with its print-to-PDF option. Then confirm: two pages, correct page size, links work, fonts are embedded, nothing clipped at the edges.

For commercial printing, ask the printer what they need. Bleed, crop marks and CMYK conversion are outside what a browser export gives. Say so to the owner.

### Step 10. Run The Review Checklist And Version The Files

Run the final checklist below with the PDF open, not the HTML. Save each approved version under a new version name. Never overwrite the last approved PDF.

## Rules That Must Hold

1. Exactly two pages. No overflow to a third.
2. One primary call to action, with one target.
3. Every figure has a source and year, or is labeled as own data. No invented numbers, quotes or client names.
4. Client names, logos and quotes appear only with permission.
5. No block exceeds its word budget. Fit is fixed by cutting words.
6. All text and background pairs meet 4.5 to 1 contrast, 3 to 1 for large text.
7. The file loads nothing from the network.
8. Translated copy is supplied or reviewed by a native speaker.
9. The exported PDF is looked at by a person before it is sent.

## Scripts

| Script | What it does | Command |
|---|---|---|
| `scripts/word_budget.py` | Reads the one-pager HTML, counts words in every element that has `data-block` and `data-max-words`, reports blocks over budget, counts primary call to action links. Exit code 1 if anything is over or the call to action rule fails. | `python3 scripts/word_budget.py FILE.html [--format text\|md\|json] [--total-max N] [--count words\|chars]` |

Python 3 standard library only. Reads one local file. No network access.

## Output Format

```
one-pager/
  copy-deck.md
  one-pager.html
  one-pager.css
  one-pager-v1.pdf
  (optional) one-pager-<lang>.html, one-pager-<lang>-v1.pdf
```

## Reference Files

- `references/section-blueprint.md` - read at Steps 2 and 3. Each block: purpose, budget, rules, what to cut first.
- `references/rtl-version.md` - read before Step 8. Layout mirroring, bidirectional text, what to verify.
- `references/print-and-pdf.md` - read at Step 9. Page setup, export settings, PDF checks, working with a printer.
- `references/worked-example.md` - read when unsure. The copy deck behind the sample template, with the reasoning.
- `assets/one-pager-template.html`, `assets/one-pager.css` - the layout.
- `assets/one-pager-rtl-sample.html` - the same layout in a right-to-left language, for layout testing.
- `assets/copy-deck-template.md` - the copy deck to fill before touching the layout.

## Final Checklist

- [ ] The PDF has exactly two pages at the intended size.
- [ ] Side 1 makes sense from headline, subhead, proof line and card names alone.
- [ ] Side 2 makes sense from the figures and the button alone.
- [ ] `word_budget.py` exits with code 0.
- [ ] No red outline in the browser at 100 percent zoom.
- [ ] Hero figures and results figures do not repeat each other.
- [ ] Every figure has a footnote with source and year, or an own-data label.
- [ ] Quote and client names have permission on file.
- [ ] One primary button. The secondary link is visually quieter.
- [ ] Every link in the PDF opens the right destination.
- [ ] Contact details are correct and current.
- [ ] Contrast checked for every text and background pair.
- [ ] Fonts are embedded in the PDF. No fallback font appears.
- [ ] For a right-to-left version: numbers, percentages, Latin names and footnotes verified in the rendered PDF by a native reader.
- [ ] Saved under a new version name. Previous approved version untouched.

## Common Mistakes

- Starting in the layout. Copy written into boxes grows until the boxes break.
- Shrinking type to fit. Cut words.
- Three calls to action of equal weight. The reader then takes none.
- A proof block with adjectives in place of figures.
- Repeating the same number on both sides.
- A named case study squeezed into a card. A one-pager shows the overall record. A case study is its own document.
- A list of what the reader is doing wrong. State the situation and move to the outcome.
- Checking the HTML and not the PDF. Page breaks, fonts and links can differ.
- Flipping the page to right-to-left and not checking where the percent signs and Latin names landed.
- Overwriting the approved file with a new draft.
