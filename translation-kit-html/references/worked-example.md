# Worked Example: A Kit Out And Back

Northwind Tools is an invented company that sells torque wrenches. Its three page English site goes to German and Hebrew. The translations shown are illustrations and were not reviewed by native reviewers.

## Source

Part of `site/index.html`:

```html
<section class="hero" data-l10n-group="hero">
  <h1 data-l10n-id="hero.title">Torque wrenches that stay in calibration</h1>
  <p class="lead">The <strong>TorqueSet 40</strong> holds its setting for 5,000 cycles. Every unit ships with a signed test sheet.</p>
  <p><a class="btn" href="/pricing/">See prices <svg width="12" height="12" ...>...</svg></a>
     <a class="btn ghost" href="/contact/" title="We answer within one working day">Ask a question</a></p>
  <img src="/assets/wrench.svg" alt="A TorqueSet 40 wrench on a workbench" width="320" height="120">
</section>
```

Config: `"source": "en"`, `"dnt": ["Northwind Tools", "TorqueSet 40", "TorqueSet 90", "re:\\$\\d[\\d,]*(?:\\.\\d+)?"]`, `"strings": ["assets/strings.json"]`, locales `en`, `de`, `he`.

## Export

```
$ python3 scripts/kit_export.py --src site --config l10n/locales.json --json
kit export: 7 files, 46 units, 228 words -> l10n/en
manifest: l10n/MANIFEST.md
```

Manifest table:

| # | File | Covers | Units | Words |
|---:|---|---|---:|---:|
| 1 | `home.en.html` | index.html | 9 | 55 |
| 2 | `shared-nav.en.html` | index.html, contact/index.html, pricing/index.html | 5 | 9 |
| 3 | `home-hero.en.html` | index.html | 6 | 42 |
| 4 | `shared-footer.en.html` | index.html, contact/index.html, pricing/index.html | 2 | 14 |
| 5 | `contact.en.html` | contact/index.html | 10 | 44 |
| 6 | `pricing.en.html` | pricing/index.html | 10 | 44 |
| 7 | `strings.en.html` | assets/strings.json | 4 | 20 |

The hero section became `home-hero.en.html` with six units (hash attributes left out here for space):

```html
<div class="u" data-l10n-id="hero.title" data-l10n-type="text" data-l10n-note="Main heading (h1)">Torque wrenches that stay in calibration</div>
<div class="u" data-l10n-id="home-hero.p.the-torqueset-40-holds.a5fd" data-l10n-type="text" data-l10n-note="Paragraph (p.lead)">The <strong><span class="l10n-dnt" translate="no">TorqueSet 40</span></strong> holds its setting for 5,000 cycles. Every unit ships with a signed test sheet.</div>
<div class="u" data-l10n-id="home-hero.a.see-prices.cea1" data-l10n-type="text" data-l10n-note="Link (a.btn)">See prices <i class="l10n-ph" data-ph="1" translate="no"></i></div>
<div class="u" data-l10n-id="home-hero.title.we-answer-within-one.e97c" data-l10n-type="attr" data-l10n-note="Tooltip (a.btn)">We answer within one working day</div>
<div class="u" data-l10n-id="home-hero.a.ask-a-question.0c92" data-l10n-type="text" data-l10n-note="Link (a.btn)">Ask a question</div>
<div class="u" data-l10n-id="home-hero.alt.a-torqueset-40-wrench.437c" data-l10n-type="attr" data-l10n-note="Image description for screen readers (img)">A <span class="l10n-dnt" translate="no">TorqueSet 40</span> wrench on a workbench</div>
```

What happened: the headline kept its explicit id. The product name is protected. The arrow graphic is a marker. The tooltip and the image description are units of type `attr`.

## Return

The German translator worked in a CAT tool and returned HTML. The Hebrew came back as JSON from an AI translator. Part of `he.json`:

```json
{
 "hero.title": "מפתחות מומנט ששומרים על כיול",
 "home-hero.a.see-prices.cea1": "לצפייה במחירים <i class=\"l10n-ph\" data-ph=\"1\" translate=\"no\"></i>",
 "home-hero.alt.a-torqueset-40-wrench.437c": "מפתח מומנט TorqueSet 40 על שולחן עבודה",
 "cart.items.one": "מפתח אחד בעגלה",
 "cart.items.two": "שני מפתחות בעגלה",
 "cart.items.other": "{n} מפתחות בעגלה"
}
```

The JSON has no protection span around `TorqueSet 40` or `{n}`. The text itself is unchanged, so apply puts the spans back. Hebrew has a dual, so the answer adds `cart.items.two`. The singular spells the number as a word and leaves `{n}` out, which is allowed for a plural form.

```
$ python3 scripts/kit_apply.py --config l10n/locales.json --locale he --from he.json
kit apply he: 46 source units, 46 translated (46 applied now, 0 unchanged, 0 kept), 0 new, 0 stale, 0 refused, 0 orphans dropped
  EXTRA PLURAL FORM (kept)  cart.items.two
```

## A Return With Mistakes

A second German batch had two slips:

```json
{"cart.total": "Summe",
 "form.sent": "Danke. <script>x</script>"}
```

```
$ python3 scripts/kit_apply.py --config l10n/locales.json --locale de --from in.json
  REFUSED  cart.total: placeholders differ: source ['{amount}'], translation []; protected text differs: source ['{amount}'], translation []
  REFUSED  form.sent: script or frame tag in the translation; tags are not allowed in an attribute or script string: ['script']
```

Both units kept their previous content. The exit code was 1. The corrected values (`"Summe: {amount}"`) applied cleanly.

## The Source Changes

The headline is reworded to "Torque wrenches that hold calibration" and a list item changes from "ten years" to "twelve years".

```
$ python3 scripts/kit_export.py --src site --config l10n/locales.json --check
kit check: 7 files, 46 units, OUT OF DATE: home.en.html, home-hero.en.html
$ python3 scripts/kit_export.py --src site --config l10n/locales.json
$ python3 scripts/kit_apply.py --config l10n/locales.json --locale de --write-delta out/delta-de
kit apply de: 46 source units, 45 translated (0 applied now, 0 unchanged, 45 kept), 1 new, 1 stale, 0 refused, 1 orphans dropped
  STALE (source changed after translation)  hero.title
  NEW (not translated)  home.li.spare-parts-for-twelve.0b40
  ORPHAN (id no longer in the source kit, dropped)  home.li.spare-parts-for-ten.ffe0
```

`out/delta-de/` now holds two files with one unit each. The translator gets two units, not forty-six. Until they return, `build_locales.py --strict` exits 1 and names both ids.
