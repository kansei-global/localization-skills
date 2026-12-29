---
name: brand-book-builder
description: Interviews a business owner and builds a complete brand book - brand core, logo system with clear space and misuse, a color system with semantic tokens and WCAG AA contrast pairs with computed ratios, gradients, a type scale with script coverage for every target language, imagery and icon direction, layout principles, do and do not pages and application examples - delivered as one Markdown brand book plus a tokens file (CSS variables and JSON). Includes a script that computes contrast ratios and flags failing pairs. Use when someone says "build a brand book", "create brand guidelines", "write a style guide for my company", "define our colors and fonts", "make design tokens from our brand", "check our palette for contrast", or when a designer, agency or AI tool needs one source of truth for how a brand looks.
license: MIT
---

# Brand Book Builder

## What This Skill Produces

1. `brand-book.md` - one Markdown document a designer, developer, agency or AI tool can follow without asking questions. It covers brand core, logo, color, gradients, typography, imagery, icons, layout, do and do not, and application examples.
2. `tokens.css` and `tokens.json` - the same decisions as machine-readable design tokens.
3. `palette.json` - the palette source file with declared text and background pairs.
4. A contrast report - every declared pair with its computed WCAG ratio and a pass or fail.

The brand book records decisions. It is not a mood board. Every rule in it must be specific enough that two people working apart would produce matching work.

## When To Use And When Not

Use it when:
- A company has a logo and a few habits but nothing written down.
- A rebrand is done and the result needs to become a usable reference.
- A team wants tokens for a website, slides and documents from one source.
- An existing palette has to be checked for contrast before a build.

Do not use it for:
- Designing a logo from nothing. This skill documents and systematizes a logo. It can describe a brief for one, but drawing a mark is a design job for a person.
- Verbal identity. Voice, vocabulary and claims belong in the `brand-language` skill.
- Positioning and messages. See the `positioning-pillars` skill.
- Fine typesetting across scripts. This skill sets the coverage requirement. The detail is in the `multi-script-typography` skill.

## What To Ask Or Find First

Collect what exists before asking anything. Look for: logo files, a current site or deck, any old guideline, fonts in use, colors in CSS or slide masters.

Then run the interview in `references/interview-questions.md`. Read that file before the first question. Ask in small batches, three to five questions at a time, and reflect each answer back in one line so the owner can correct it.

The minimum you need before writing anything:

| Input | Why it matters |
|---|---|
| What the company does and for whom | Drives every tone and density decision |
| Three to five personality words, each with an opposite | Turns taste into testable rules |
| Existing logo files and their formats | Decides what the logo chapter can state as fact |
| Colors already in use, with hex values | Starting palette, and what must be kept |
| Target languages and scripts | Font choice fails without this |
| Where the brand shows up most | Sets which application examples to write |
| Who will use the book | Sets depth: designer, developer, agency, AI tool |
| Hard constraints | Licensed fonts, print vendors, an accessibility level above AA |

If the owner cannot answer a question, propose two concrete options and let them pick. Never fill a gap silently. Mark every assumption in the book with "Assumed:" so it can be found and confirmed later.

## Workflow

### Step 1. Audit What Exists

List every color, font and logo variant you find, with where it is used. Note conflicts, for example three slightly different blues. The owner decides which one wins. Record the losers in a migration table (old value, new token) so existing files can be updated.

### Step 2. Write The Brand Core

One page, no more:
- Purpose: one sentence on why the company exists, in plain words.
- Audience: who the brand speaks to, and what they need to feel after ten seconds with it.
- Personality: three to five attributes, each written as "We are X, not Y" with one visual consequence. Example: "Calm, not sleepy: generous white space, one accent color, no more than one animation per screen."
- Design principle: one sentence that settles arguments, for example "When in doubt, remove."

Every later chapter must trace back to a personality attribute. If a rule cannot be tied to one, question the rule.

### Step 3. Document The Logo System

Work from the real files. For each variant record: name, file, what backgrounds it is for, and minimum size.

- Variants: primary, reversed (for dark surfaces), single color, and an icon-only mark if one exists.
- Clear space: define it with a unit taken from the logo itself, such as the height of one letter, so it scales. State the multiple, for example "one x-height on all sides".
- Minimum size: give one value for screen in pixels and one for print in millimeters. Test by rendering at that size and looking at it.
- Placement: where it sits on a cover, a header, a footer, a social image.
- Misuse list: stretch, rotate, recolor outside the palette, add effects, place on a busy image without a solid or tinted panel, rebuild the wordmark in another font, crowd the clear space.

If files are missing, for example no reversed version, say so in the book as an open item. Do not invent a variant and present it as approved.

### Step 4. Build The Color System

Read `references/color-system-method.md` for the full method. In short:

1. Fix the primitives: one primary, zero to two secondary colors, a neutral ramp of five to nine steps from near-white to near-black, and four status colors (success, warning, danger, info).
2. Name roles, not looks. Create semantic tokens such as `text`, `text-muted`, `surface`, `surface-raised`, `border`, `accent`, `accent-contrast`, `focus`. Components use semantic tokens only.
3. Declare every text and background pair that is allowed, with its use: `body`, `large` or `ui`.
4. Write the palette to `palette.json` and run the contrast script:

```
python3 scripts/contrast_check.py palette.json --format md
```

5. Fix every failing pair. Either change the shade (run with `--suggest` to get the nearest passing shade) or remove the pair from the allowed list. Never keep a failing pair with a note.
6. Paste the final table, with ratios, into the book.

Thresholds (WCAG 2.x, level AA): 4.5 to 1 for body text, 3 to 1 for large text (24 px regular or about 18.66 px bold and above) and for user interface parts and meaningful graphics. If the owner wants AAA, run with `--level AAA`.

State usage proportions as guidance, for example about 70 percent neutrals, 20 percent primary, 10 percent accent. State which color is reserved for the main action so it stays meaningful.

### Step 5. Define Gradients

Only if the brand uses them. For each gradient give: name, exact stops, angle, where it may be used, and the text color that sits on it. Check text contrast against both the lightest and the darkest stop the text can touch. Set a cap on gradients per page or screen so they stay special. If the brand does not use gradients, say "No gradients" in the book. That is also a rule.

### Step 6. Set Typography

Read `references/typography-and-scripts.md`.

1. List every target language and its script first.
2. Choose a typeface for headings and one for body, or one family for both. Check that the files cover every script on the list. If one family does not cover all, define a pairing per script and say how weights and sizes match up.
3. Confirm the license covers web, desktop and embedding in documents. Record the license type in the book. If unknown, mark it as an open item.
4. Build the scale from one base size and one ratio. Default: 16 px base, ratio 1.25, seven steps. Give size, line height, weight and tracking for each step.
5. Set floors: smallest body size for screen and print, and a maximum line length of about 60 to 75 characters for Latin text.
6. Write fallback stacks, including a system font for each script.

### Step 7. Give Imagery And Icon Direction

Write rules a non-designer can apply:
- Imagery: subject matter, framing, light, color treatment, and what never appears. If the brand uses abstract graphics, describe the shapes and density (the `brand-abstract-visuals` skill covers this in depth).
- Icons: one style (outline or solid), one stroke weight, one corner style, one grid size. Name the source set or state that icons are drawn to these rules.
- Always include three "never" items, for example staged handshake photos.

### Step 8. Set Layout Principles

- Spacing scale from one base unit, for example 4 px: 4, 8, 12, 16, 24, 32, 48, 64.
- Grid: columns and gutters for web, margins for A4 or Letter, safe areas for slides and social images.
- Corner radius, border weight, shadow levels. Two or three values each, not ten.
- Alignment and density rules, with direction-neutral wording ("start" and "end", not "left" and "right") if any target language is right-to-left. See the `rtl-ltr-bidi` skill for the details.

### Step 9. Write Do And Do Not Pages

Pairs only. Each "do" has a matching "do not" and a one-line reason. Aim for eight to twelve pairs taken from real mistakes found in the audit. Generic advice does not belong here.

### Step 10. Write Application Examples

One short specification each for web, slides, social image and documents: canvas size, which logo variant, which tokens for background, text and accent, type steps for title and body, and one thing to avoid. Add other surfaces the owner named in the interview, such as email, packaging or signage.

### Step 11. Generate The Tokens

Add `semantic`, `gradients`, `fonts`, `type`, `space` and `radius` sections to `palette.json`, then run:

```
python3 scripts/build_tokens.py palette.json --out-dir . --prefix brand
```

This writes `tokens.css` (CSS custom properties) and `tokens.json`. Check that every value in the book matches the tokens. The palette file is the source. Edit it and rebuild, never edit the outputs by hand.

### Step 12. Assemble And Review

Fill `assets/brand-book-template.md`. Then run the final checklist below. Show the owner the book with the open items listed at the top, not buried.

## Rules That Must Hold

1. No color pair appears in the book without a computed ratio.
2. No failing pair is listed as allowed.
3. Components reference semantic tokens, never raw hex values.
4. Every font named has confirmed coverage for every target script, or a named partner font.
5. Nothing is presented as existing when it does not. Missing logo variants, unknown licenses and unconfirmed choices are listed as open items.
6. Rules are measurable. Replace "use plenty of white space" with a number.
7. Color is never the only carrier of meaning. Status messages also carry an icon or a word.
8. Contrast math checks legibility of flat colors. It does not judge taste, and it cannot check text on photos. A person must look at text over images and gradients.

## Scripts

| Script | What it does | Command |
|---|---|---|
| `scripts/contrast_check.py` | Reads a palette JSON, computes the WCAG contrast ratio for each declared pair, prints a table and exits with code 1 if any pair fails. `--matrix` checks every color against every other. `--suggest` proposes the nearest passing shade. | `python3 scripts/contrast_check.py palette.json [--level AA\|AAA] [--matrix] [--suggest] [--format text\|md\|json]` |
| `scripts/build_tokens.py` | Reads the same JSON and writes `tokens.css` and `tokens.json`. Fails if a semantic token points at a color that does not exist. | `python3 scripts/build_tokens.py palette.json --out-dir DIR [--prefix NAME]` |

Both use the Python 3 standard library only and never touch the network. `assets/palette-example.json` shows the input format.

## Output Format

```
brand/
  brand-book.md
  palette.json
  tokens.css
  tokens.json
  contrast-report.md
```

Section order of `brand-book.md` is fixed by `assets/brand-book-template.md`. Keep it, so that people who know one book made this way can find things in another.

## Reference Files

- `references/interview-questions.md` - read before the interview. The question bank, grouped, with the follow-up to use when an answer is vague.
- `references/color-system-method.md` - read at Step 4. How to build ramps, name tokens, pick pairs and handle dark mode.
- `references/typography-and-scripts.md` - read at Step 6. Scale math, script coverage table, pairing rules.
- `references/worked-example.md` - read when unsure how specific to be. A short example for the fictional company Northwind Tools.
- `assets/brand-book-template.md` - the template to fill.
- `assets/palette-example.json` - sample input for both scripts.

## Final Checklist

- [ ] Brand core fits on one page and each personality attribute has a visual consequence.
- [ ] Every logo variant listed exists as a file, or is listed as an open item.
- [ ] Clear space is defined with a unit from the logo. Minimum sizes are given for screen and print.
- [ ] `contrast_check.py` exits with code 0 on the final palette.
- [ ] The contrast table in the book matches the script output.
- [ ] Every target language has a font with confirmed coverage and a fallback stack.
- [ ] Font license is recorded or listed as an open item.
- [ ] Type scale gives size, line height and weight for each step.
- [ ] Do and do not pairs come from real cases.
- [ ] Application examples exist for web, slides, social and documents.
- [ ] `tokens.css` and `tokens.json` were rebuilt after the last palette change.
- [ ] Every assumption is marked "Assumed:" and all open items are listed at the top.

## Common Mistakes

- Writing adjectives instead of rules. "Modern and clean" guides nobody.
- Picking the palette by eye, then finding that the accent fails on white. Compute first.
- Naming tokens by look (`blue-500` used directly in components). A rebrand then touches every file.
- Choosing a font that lacks the scripts of a planned market. The fallback font then appears mid-sentence.
- Documenting a logo variant that nobody has as a file.
- Ten shadow levels and twelve radii. Small sets get followed, large sets get ignored.
- Checking contrast only for body text and forgetting placeholder text, disabled states, links and focus rings.
- Treating the book as finished. Add a version number, a date and an owner, and a short change log.
