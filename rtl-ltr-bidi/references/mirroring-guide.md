# What Mirrors And What Never Mirrors

The test for any element: does it express reading order or movement along the text line, or
does it depict something in the physical world or a fixed convention. The first kind mirrors.
The second does not.

## Mirror

| Element | Why |
|---|---|
| Page layout: sidebar side, column order, logo and menu positions | Reading starts on the other side |
| Navigation order, tabs, breadcrumbs, step indicators | Sequence follows reading order |
| Back and forward arrows, "next" and "previous" chevrons | Forward means toward the reading end |
| Disclosure chevrons that point sideways (collapsed tree items, submenu markers) | They point to where content opens |
| Linear progress bars, ratings (stars fill from the start side), sliders in most cases | Progress follows reading order |
| Carousels and swipe direction | Next item comes from the reading end |
| Text alignment, list bullets and numbers, indentation, quotes border | Follow text |
| Form layout: label side, inline icons in fields, checkbox and radio side | Follow text |
| Tables: column order | Follow text |
| Toasts and side panels that enter from an edge | The edge swaps |
| Icons that show text or lists: align, indent, bulleted list, "send" paper plane, reply, forward, undo and redo, exit or log-out door with arrow, volume with sound waves on one side | They depict reading direction or movement along it |
| Icons with a pointing hand or a walking figure used for navigation | Movement along reading direction |
| Speech bubbles with a tail on one side | Position of the speaker follows layout |

## Never Mirror

| Element | Why |
|---|---|
| Media playback: play, pause, rewind, fast-forward, the seek bar | They depict tape direction, a worldwide convention. Time runs left to right on players |
| Clocks, timers, circular progress, refresh arrows that turn clockwise | Clocks turn the same way everywhere |
| Logos and brand marks | They are fixed artwork |
| Photos, product images, screenshots, video | Mirroring falsifies them |
| Maps | Geography does not flip |
| Charts with a numeric or time axis | Convention in most RTL markets keeps the axis as in LTR. Confirm per market |
| Numbers, phone numbers, dates in digits, currency amounts | Digits run left to right |
| Code, file paths, URLs, email addresses, keyboard shortcuts | Always left to right |
| Check marks, plus, minus, close, search magnifier in most icon sets | No reading direction. The check mark is not flipped by convention |
| "Forbidden" slash in signs | The slash keeps its orientation |
| Icons of real objects: headphones, a camera, a cup with a handle, a key | Objects are not different in RTL |
| Musical notes, mathematical operators | Fixed notation |
| Third-party badges and payment marks | Not yours to change |
| Text inside an image | Replace the image with a localized one, do not flip |

## Decide Case By Case

| Element | Guidance |
|---|---|
| Sliders (volume, range, price) | Most products mirror them. Media volume inside a player often stays. Match the platform convention and be consistent |
| Question mark icon | In Arabic and Persian the question mark is mirrored (؟). Hebrew uses the unmirrored one. Use a text glyph in the right font where possible |
| Search magnifier | Usually unchanged. Some icon sets flip the handle. Either is acceptable. Be consistent |
| Timelines and roadmaps | A page timeline that reads like text mirrors. A chart of dates on an axis usually does not |
| Illustrations with implied motion (a person walking toward a button) | Mirror if the motion points at content. Redraw when the illustration contains text or asymmetry that looks wrong flipped |
| Diagonal decorations and background shapes | Flip when they frame content on one side. Keep when purely decorative and centered |
| Shadows | Keep. Light does not change with language |
| Numeric keypads and calculators | Keep the layout |
| Rating scales with numbers (1 to 5) | Order follows reading direction. Digits themselves stay LTR |
| Before and after image comparisons | "Before" sits at the reading start. Swap the images, do not flip them |

## Icons In Practice

- Keep an explicit list of directional icons. Add one class and flip it under `[dir="rtl"]`:

```css
[dir="rtl"] .icon-directional { transform: scaleX(-1); }
```

- Do not flip all icons with a wildcard selector. Clocks, check marks and logos will flip too.
- When an arrow is a text character, use the logical choice in content, not a flip: in RTL
  text a "next" arrow is `←` and a "back" arrow is `→`. Arrow characters are not mirrored by
  the bidi algorithm. Brackets and parentheses are.
- Icon fonts and sprite sheets: flip the element that shows the glyph, not the font.
- An icon with text inside it (a "B" for bold, an "A" for font size) needs a localized icon or
  a neutral one, not a flip.
- Animated icons (a spinner) keep their rotation direction.

## Order Inside Components

| Component | LTR | RTL |
|---|---|---|
| Dialog buttons | Follow platform order, for example Cancel then Confirm | Same logical order, mirrored visually by layout |
| Icon and label in a button | Icon at start | Icon at start (now on the right) |
| Trailing "external link" or chevron in a button | At end | At end (now on the left), chevron flipped |
| Price and currency symbol | Set by locale format, not by direction | Use number formatting for the locale, never string concatenation |
| Pagination | 1 2 3 from the left | 1 2 3 from the right, digits unflipped |
| Avatar and name | Avatar at start | Avatar at start |

If the layout uses flex or grid with logical properties, all of the above happen without extra
rules. Check them anyway.
