# Color System Method

## Contents

1. Three Layers
2. Building The Neutral Ramp
3. Building Brand Ramps
4. Status Colors
5. Semantic Tokens
6. Declaring Pairs
7. Fixing A Failing Pair
8. Dark Mode
9. Print Values
10. The Palette File

## 1. Three Layers

| Layer | Example | Who uses it |
|---|---|---|
| Primitives | `indigo-600: #3D4C9E` | Only the token file |
| Semantic tokens | `accent: indigo-600` | Every component and document |
| Component tokens (optional) | `button-bg: accent` | Large design systems only |

Small brands need the first two layers. Do not add the third until there is a real reason.

## 2. Building The Neutral Ramp

- Five to nine steps from near-white to near-black.
- Tint the neutrals slightly toward the primary hue, or toward warm or cool, to match the personality. Pure gray is a choice too, so state it.
- Decide whether the lightest surface is pure white or an off-white, and whether the darkest text is pure black or a deep tone. Both are fine. Record the decision and the reason.
- Check: body text step on the main surface must reach at least 4.5 to 1. Muted text must also reach 4.5 to 1 if it carries information.

## 3. Building Brand Ramps

- Start from the fixed brand color. Create lighter and darker steps by changing lightness and holding hue roughly steady. Five steps is enough for most brands: 100, 300, 500, 700, 900.
- Mark which step is "the" brand color. Mark which step is safe for text on a light surface and which for text on a dark surface.
- A bright mid-tone accent often fails as text on white. That is normal. Use it for fills and large shapes, and use a darker step for text and links.

## 4. Status Colors

Success, warning, danger, info. For each: one strong tone for text and icons, one pale tone for backgrounds. Check the strong tone on the pale tone and on the main surface. Keep status hues clearly apart from the brand accent so a brand-colored button is not read as a warning.

## 5. Semantic Tokens

Minimum set:

| Token | Role |
|---|---|
| `surface` | Page background |
| `surface-raised` | Cards, panels |
| `surface-inverse` | Dark bands, footers |
| `text` | Body text |
| `text-muted` | Secondary text |
| `text-inverse` | Text on `surface-inverse` |
| `border` | Dividers, input outlines |
| `accent` | Main action fill, key highlights |
| `accent-contrast` | Text or icon on `accent` |
| `link` | Text links on `surface` |
| `focus` | Focus ring |
| `success`, `warning`, `danger`, `info` | Status |

Name by role. A token called `brand-blue` cannot survive a rebrand. A token called `accent` can.

## 6. Declaring Pairs

List only the combinations the brand allows. For each give foreground token, background token and use.

| Use | Threshold AA | Threshold AAA |
|---|---|---|
| `body` - text under 24 px regular or under 18.66 px bold | 4.5 | 7 |
| `large` - text at or above those sizes | 3 | 4.5 |
| `ui` - icons, input borders, focus rings, chart marks | 3 | 3 |

Pairs to remember: text on surface, muted text on surface, text on raised surface, inverse text on inverse surface, accent-contrast on accent, link on surface, each status text on its pale background, border on surface (ui), focus on surface (ui), placeholder text on input background.

Purely decorative elements and disabled controls are exempt under WCAG. Still check that disabled text is readable enough to understand.

## 7. Fixing A Failing Pair

In order of preference:

1. Use a darker or lighter step of the same ramp. `contrast_check.py --suggest` proposes the nearest lightness that passes while keeping the hue.
2. Restrict the pair to large text or fills and say so.
3. Swap the background.
4. Remove the pair.

Do not solve it with bold weight alone, and do not add a text shadow.

## 8. Dark Mode

If dark mode is in scope, semantic tokens get a second set of values. Do not invert the ramp mechanically:
- Dark surfaces are rarely pure black. Raised surfaces get lighter, not darker.
- Saturated colors glow on dark. Use a lighter, slightly less saturated step for accent and status.
- Re-run the contrast check on the dark set. Keep it as a second palette file.

## 9. Print Values

Screen hex does not define print color. If the brand prints, ask the printer or designer for CMYK and spot color values and record them next to the hex. If nobody has them, list this as an open item. Do not convert by formula and present the result as approved.

## 10. The Palette File

See `assets/palette-example.json`. Sections:

- `colors` - primitives, name to hex. `#RGB`, `#RRGGBB` and `#RRGGBBAA` are accepted. A color with alpha is blended over the background of the pair before the ratio is computed.
- `semantic` - token to primitive name.
- `pairs` - list of `{ "fg": ..., "bg": ..., "use": "body|large|ui", "note": ... }`. `fg` and `bg` may be primitive or semantic names.
- `gradients`, `fonts`, `type`, `space`, `radius` - optional, used by `build_tokens.py`.
