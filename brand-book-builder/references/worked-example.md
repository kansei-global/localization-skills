# Worked Example: Northwind Tools

A fictional company. It rents and services power tools for small building firms. All values are invented for illustration.

## Interview Summary

- Does: tool rental with next-day delivery and on-site repair, for building firms with 2 to 30 staff.
- Buyer: owner or site manager. Books from a phone, often on site.
- Feel after ten seconds: "these people will turn up."
- Personality: Dependable, not dull. Direct, not rude. Practical, not cheap.
- Languages: English and Spanish now, Arabic planned.
- Existing: a wordmark in SVG, one orange, a system font. No dark version of the logo.
- Readers of the book: one freelance designer, one web developer, office staff making quotes.

## Brand Core

| Attribute | Visual consequence |
|---|---|
| Dependable, not dull | One strong accent used only for actions. Heavy headings. Straight grid. |
| Direct, not rude | Short headings, large tap targets, no decorative type. |
| Practical, not cheap | Real photos of tools in use, generous spacing, one quality typeface. |

Design principle: "If it does not help someone book a tool, remove it."

## Palette File And First Check

The first palette declared white text on the brand orange `#E06C10` for buttons.

```
python3 scripts/contrast_check.py palette.json --suggest
```

Result: white on `#E06C10` gives 3.32 to 1. It fails for body text. The script suggested darkening the background to `#BD5B0E`. Decision by the owner: keep `#E06C10` as the brand color for large fills and the logo, and add a slightly darker step, `orange-700 #B4560C` (4.90 to 1 with white), as the button and link color. The pair "white on orange-500" was changed to use `large` and limited to headings of 24 px and above.

## Final Declared Pairs

| Foreground | Background | Use | Ratio | Result |
|---|---|---|---|---|
| ink `#1D2327` | paper `#FFFFFF` | body | 15.88 | Pass |
| slate `#59636B` | paper `#FFFFFF` | body | 6.13 | Pass |
| paper `#FFFFFF` | orange-700 `#B4560C` | body | 4.90 | Pass |
| paper `#FFFFFF` | orange-500 `#E06C10` | large | 3.32 | Pass |
| orange-700 `#B4560C` | paper `#FFFFFF` | body | 4.90 | Pass |
| paper `#FFFFFF` | ink `#1D2327` | body | 15.88 | Pass |

Ratios above come from the script. Recompute them if any value changes.

## Typography Decision

- Languages: English, Spanish, Arabic (planned). Scripts: Latin, Arabic.
- One open-license sans family for Latin with weights 400, 600, 800. A partner Arabic family chosen to match stroke weight, scaled to 106 percent so the two look the same size side by side.
- Arabic rule recorded: no letter-spacing, line height 1.8 for body, emphasis by weight only.
- Open item: an Arabic-speaking reviewer must confirm the partner font before launch.

## Open Items Listed At The Top Of The Book

1. No reversed logo file exists. Needed for dark bands. Owner to ask the original designer.
2. Arabic font not yet reviewed by a native reader.
3. No CMYK values for the orange. Printer to supply.

## One Do And Do Not Pair From The Audit

- Do: use orange-700 for every button and link.
- Do not: use orange-500 behind small white text. It measures 3.32 to 1 and fails AA for body text.
