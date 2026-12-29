# Worked Example: Northwind Tools

Northwind Tools is an invented company that sells torque wrenches. Its site has three pages in English and gets German and Hebrew. The files are in `assets/example-site/`: `site/` is the source, `l10n/` holds the config and the kits. The German and Hebrew texts are illustrations written for this example. They were not reviewed by native reviewers.

Run the commands from `assets/example-site/`, with `S` set to the `scripts/` folder of this skill.

## The Source

```
site/index.html            home page: hero, reasons, add-to-cart button
site/pricing/index.html    price table, a dated offer
site/contact/index.html    form with labels and placeholders
site/assets/app.js         cart and form messages through t() and tp()
site/assets/strings.json   the strings collected from app.js
l10n/locales.json          en (source), de, he (right-to-left)
```

What the source pages do to be ready:

- The header and footer carry `data-l10n-group="shared-nav"` and `data-l10n-group="shared-footer"`, so they are translated once for all pages.
- The main headline has `data-l10n-id="hero.title"`, because it will be reworded.
- The button has `data-l10n-note="Adds one wrench to the cart"`.
- The language links are `<a hreflang="de">` inside a `translate="no"` block.
- `app.js` holds no bare text. It calls `tp('cart.items', count, '{n} wrench in your cart', '{n} wrenches in your cart')`.

## The Config

```json
"dnt": ["Northwind Tools", "TorqueSet 40", "TorqueSet 90", "re:\\$\\d[\\d,]*(?:\\.\\d+)?"],
"de": {"lang": "de", "dir": "ltr", "path": "de", "published": true,
       "values": {"$149": "139 €", "+1 555 0100": "+49 30 5550100", "tel:+15550100": "tel:+49305550100"}},
"he": {"lang": "he", "dir": "rtl", "path": "he", "published": true,
       "values": {"$149": "549 ₪"},
       "layout": {"remove": ["<p class=\"promo\">.*?</p>\\s*"],
                  "replace": [["(<td>)(549 ₪|849 ₪)(</td>)", "\\1<bdi>\\2</bdi>\\3"]],
                  "css": ".hero .lead{line-height:1.7}"}}
```

Three market decisions live here and not in any translated file: German gets euro prices and a German phone number, the Hebrew site does not show the dated offer, and Hebrew prices are wrapped in `<bdi>` so the number and the currency sign keep their order in right-to-left text.

## Export

```
$ python3 $S/extract_js_strings.py --out site/assets/strings.json site/assets/app.js
strings: 4 written to site/assets/strings.json, 0 possible hardcoded strings

$ python3 $S/kit_export.py --src site --config l10n/locales.json
kit export: 7 files, 46 units, 228 words -> l10n/en
```

The manifest lists seven files: `home`, `shared-nav`, `home-hero`, `shared-footer`, `contact`, `pricing`, `strings`. Three units repeat another word for word.

Two units from `l10n/en/home-hero.en.html`:

```html
<div class="u" data-l10n-id="hero.title" data-l10n-type="text" data-l10n-hash="9e7aeeaf"
     data-l10n-note="Main heading (h1)">Torque wrenches that stay in calibration</div>
<div class="u" data-l10n-id="home-hero.p.the-torqueset-40-holds.a5fd" data-l10n-type="text" data-l10n-hash="56aa194b"
     data-l10n-note="Paragraph (p.lead)">The <strong><span class="l10n-dnt" translate="no">TorqueSet 40</span></strong> holds its setting for 5,000 cycles. Every unit ships with a signed test sheet.</div>
```

Things to notice: `$149` in the price table produced no unit, because a cell that holds only a protected value has nothing to translate. The placeholder `jane@example.com` produced no unit for the same reason. The arrow icon inside "See prices" became `<i class="l10n-ph" data-ph="1">`.

## Apply And Build

The translated files came back and were applied (they are already in `l10n/de/` and `l10n/he/`):

```
$ python3 $S/kit_apply.py --config l10n/locales.json --locale he
kit apply he: 46 source units, 46 translated (0 applied now, 0 unchanged, 46 kept), 0 new, 0 stale, 0 refused, 0 orphans dropped
  EXTRA PLURAL FORM (kept)  cart.items.two

$ python3 $S/build_locales.py --src site --config l10n/locales.json --out dist --sitemap --strict
build en         lang en      dir ltr  /  pages 3  units 46  applied 46  missing 0  stale 0  errors 0  unused 0
build de         lang de      dir ltr  /de  pages 3  units 46  applied 46  missing 0  stale 0  errors 0  unused 0
build he         lang he      dir rtl  /he  pages 3  units 47  applied 47  missing 0  stale 0  errors 0  unused 0
sitemap: dist/sitemap.xml (3 locales, 3 pages each)
```

Hebrew has a dual form, so its kit adds `cart.items.two`. Its singular reads "one wrench in the cart" with the number as a word and without `{n}`. Both are allowed for plural forms.

The head of `dist/he/pricing/index.html` after the build:

```html
<html lang="he" dir="rtl">
<link rel="canonical" href="https://www.example.com/he/pricing/">
<link rel="stylesheet" href="/assets/site.css">
<link rel="alternate" hreflang="en" href="https://www.example.com/pricing/">
<link rel="alternate" hreflang="de" href="https://www.example.com/de/pricing/">
<link rel="alternate" hreflang="he" href="https://www.example.com/he/pricing/">
<link rel="alternate" hreflang="x-default" href="https://www.example.com/pricing/">
<script>window.L10N_STRINGS={...};</script>
<style data-l10n-layout="he">.hero .lead{line-height:1.7}</style>
```

In the body, the link written as `../contact/` in the source is now `/he/contact/`, the stylesheet written as `../assets/site.css` is `/assets/site.css`, the language links point at `/pricing/`, `/de/pricing/` and `/he/pricing/`, the offer paragraph is gone, and the price cells read `<bdi>549 ₪</bdi>`.

## The Source Changes

Marketing rewords the headline and changes "ten years" to "twelve years".

```
$ python3 $S/kit_export.py --src site --config l10n/locales.json --check
kit check: 7 files, 46 units, OUT OF DATE: home.en.html, home-hero.en.html

$ python3 $S/kit_export.py --src site --config l10n/locales.json
$ python3 $S/kit_apply.py --config l10n/locales.json --locale de --write-delta out/delta-de
kit apply de: 46 source units, 45 translated (0 applied now, 0 unchanged, 45 kept), 1 new, 1 stale, 0 refused, 1 orphans dropped
  STALE (source changed after translation)  hero.title
  NEW (not translated)  home.li.spare-parts-for-twelve.0b40
  ORPHAN (id no longer in the source kit, dropped)  home.li.spare-parts-for-ten.ffe0
```

The headline had an explicit id, so its German text is kept and marked stale. The list item had a derived id, so it counts as a new unit. `out/delta-de/` holds two small kit files with only these two units, ready to send. A strict build fails until they come back:

```
build de  ...  applied 45  missing 1  stale 1
    MISSING  home.li.spare-parts-for-twelve.0b40
    STALE  hero.title
```

## What The Example Still Gets Wrong

`app.js` computes the cart total as `'$' + 149 * count`. The price and the currency sign are built in code, so the German and Hebrew pages show dollars in the cart line. No config entry can fix a value that a script assembles. The fix is in the source: read the unit price from a `data-price` attribute that the page carries per locale, and format it with `Intl.NumberFormat`. A browser review of the pseudo or translated build is what finds this kind of defect.
