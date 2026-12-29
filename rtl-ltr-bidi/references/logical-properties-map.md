# Physical To Logical Property Map

Read this when converting styles. "Inline" is the axis text flows along (horizontal in Latin,
Hebrew and Arabic). "Block" is the axis paragraphs stack along. "Start" is where reading begins:
left in LTR, right in RTL.

## Box Model

| Physical | Logical |
|---|---|
| `margin-left` | `margin-inline-start` |
| `margin-right` | `margin-inline-end` |
| `margin-top` / `margin-bottom` | `margin-block-start` / `margin-block-end` |
| `margin: 0 auto` (left and right equal) | unchanged, or `margin-inline: auto` |
| `padding-left` | `padding-inline-start` |
| `padding-right` | `padding-inline-end` |
| `padding-top` / `padding-bottom` | `padding-block-start` / `padding-block-end` |
| `border-left` (and `-width`, `-style`, `-color`) | `border-inline-start` (and `-width`, `-style`, `-color`) |
| `border-right` (and longhands) | `border-inline-end` (and longhands) |
| `border-top` / `border-bottom` | `border-block-start` / `border-block-end` |
| `border-top-left-radius` | `border-start-start-radius` |
| `border-top-right-radius` | `border-start-end-radius` |
| `border-bottom-left-radius` | `border-end-start-radius` |
| `border-bottom-right-radius` | `border-end-end-radius` |

In the radius names the first word is the block side and the second is the inline side.

## Position And Size

| Physical | Logical |
|---|---|
| `left` | `inset-inline-start` |
| `right` | `inset-inline-end` |
| `top` / `bottom` | `inset-block-start` / `inset-block-end` |
| `left: 0; right: 0` | `inset-inline: 0` |
| `top: 0; right: 0; bottom: 0; left: 0` | `inset: 0` (symmetric, safe) |
| `width` / `height` | may stay. `inline-size` / `block-size` are optional for horizontal scripts |
| `min-width`, `max-width` | may stay, or `min-inline-size`, `max-inline-size` |

## Alignment And Flow

| Physical | Logical |
|---|---|
| `text-align: left` | `text-align: start` |
| `text-align: right` | `text-align: end` |
| `float: left` / `float: right` | `float: inline-start` / `float: inline-end` |
| `clear: left` / `clear: right` | `clear: inline-start` / `clear: inline-end` |
| `justify-content: flex-start` | unchanged. Flex and grid already follow direction |
| `flex-direction: row` | unchanged. Do not use `row-reverse` for RTL |
| `grid-column: 1 / 3` | unchanged. Grid lines are counted from the start edge |
| `scroll-margin-left`, `scroll-padding-left` | `scroll-margin-inline-start`, `scroll-padding-inline-start` |
| `overscroll-behavior-x` | `overscroll-behavior-inline` |
| `resize: horizontal` | `resize: inline` |
| `caption-side: left` | `caption-side: inline-start` |

## Shorthands

The 4-value forms of `margin`, `padding`, `inset`, `border-width`, `border-style`,
`border-color` are always top, right, bottom, left. They never flip.

| Physical shorthand | Logical form |
|---|---|
| `padding: 4px 8px` | safe as is (left equals right) |
| `padding: 4px 8px 4px 24px` | `padding-block: 4px; padding-inline: 24px 8px` |
| `margin: 0 0 0 auto` | `margin-inline-start: auto` |
| `inset: 0 auto 0 0` | `inset-block: 0; inset-inline-start: 0` |
| `border-width: 0 0 0 3px` | `border-inline-start-width: 3px` |
| `border-radius: 8px 0 0 8px` | `border-start-start-radius: 8px; border-end-start-radius: 8px` |

The 2-value logical shorthands take start then end: `padding-inline: START END`.

## No Logical Equivalent

These stay physical. Handle them with a direction selector or a multiplier variable.

| Property or value | What to do |
|---|---|
| `transform: translateX(...)`, `translate: X` | Multiply by `var(--dir)` where `--dir` is `1` in LTR and `-1` in RTL |
| `transform-origin: left` | Override under `[dir="rtl"]` |
| `background-position: left 8px center` | Override under `[dir="rtl"]`: `right 8px center` |
| `linear-gradient(to right, ...)`, angle gradients | Override under `[dir="rtl"]` if the gradient carries direction |
| `box-shadow` and `text-shadow` x offset | Keep for a fixed light source. Otherwise multiply by `var(--dir)` |
| `clip-path`, `mask-position`, `object-position` | Override under `[dir="rtl"]` when asymmetric |
| `cursor: e-resize`, `w-resize` | Use `ew-resize`, or swap under `[dir="rtl"]` |
| `rotate()` and `skewX()` on directional shapes | Negate the angle under `[dir="rtl"]` |

The multiplier pattern:

```css
:root { --dir: 1; }
[dir="rtl"] { --dir: -1; }

.drawer { transform: translateX(calc(var(--dir) * 100%)); }
.badge  { box-shadow: calc(var(--dir) * 2px) 2px 0 currentColor; }
```

## Utility Classes

Utility frameworks added logical utilities in recent major versions. Check the version in the
project before replacing.

| Physical utility | Logical utility |
|---|---|
| `ml-4`, `mr-4` | `ms-4`, `me-4` |
| `pl-4`, `pr-4` | `ps-4`, `pe-4` |
| `left-0`, `right-0` | `start-0`, `end-0` |
| `text-left`, `text-right` | `text-start`, `text-end` |
| `float-left`, `float-right` | `float-start`, `float-end` |
| `border-l`, `border-r` | `border-s`, `border-e` |
| `rounded-l-lg`, `rounded-r-lg` | `rounded-s-lg`, `rounded-e-lg` |
| `rounded-tl`, `rounded-tr`, `rounded-bl`, `rounded-br` | `rounded-ss`, `rounded-se`, `rounded-es`, `rounded-ee` |
| `space-x-4` | prefer `gap-4` on a flex or grid parent |
| `translate-x-4` | add an `rtl:` variant with the negated value |

Where the framework version has no logical utilities, use direction variants
(`ltr:ml-4 rtl:mr-4`) or upgrade first.

## JavaScript Style Objects

| Physical | Logical |
|---|---|
| `marginLeft` / `marginRight` | `marginInlineStart` / `marginInlineEnd` |
| `paddingLeft` / `paddingRight` | `paddingInlineStart` / `paddingInlineEnd` |
| `borderLeft` / `borderRight` | `borderInlineStart` / `borderInlineEnd` |
| `left` / `right` | `insetInlineStart` / `insetInlineEnd` |
| `textAlign: 'left'` | `textAlign: 'start'` |

Some native mobile style systems use their own names (`marginStart`, `start`, `end`). Check the
platform documentation.

## Old Browser Fallback

If the support matrix includes browsers without logical properties, do not hand-write both
forms. Use a build step (a PostCSS logical-properties plugin or similar) that emits physical
rules under `[dir]` selectors. Keep the source logical.

## Conversion Order That Works

1. Symmetric shorthands and `text-align` first. Lowest risk.
2. Margins, padding, borders by component.
3. Absolute positioning (`left`, `right`).
4. Radius and asymmetric shorthands.
5. The "no logical equivalent" list last, with a decision per item.

After each batch, compare LTR screenshots. Any LTR difference is a conversion error.
