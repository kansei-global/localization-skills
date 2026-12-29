# Worked Example

Two runs with invented companies: a static site with a translation kit, and an app with a JSON strings file.

## Run 1: Northwind Tools, Static Site With A Kit

Three pages, source kit in `l10n/en/` with 46 units.

```
$ python3 scripts/pseudo_localize.py --in l10n/en --out l10n/qps --mode accent --rename en=qps
pseudo accent (lang qps, dir ltr): 7 kit files, 0 pages, 0 json files, 46 strings changed -> l10n/qps

$ python3 scripts/pseudo_localize.py --in l10n/en --out l10n/qpr --mode rtl --rename en=qpr
pseudo rtl (lang qpr, dir rtl): 7 kit files, 0 pages, 0 json files, 46 strings changed -> l10n/qpr
```

Units before and after (attributes shortened):

```html
<!-- source -->
<div class="u" data-l10n-id="hero.title" ...>Torque wrenches that stay in calibration</div>
<div class="u" data-l10n-id="home-hero.p.the-torqueset-40-holds.a5fd" ...>The <strong><span class="l10n-dnt" translate="no">TorqueSet 40</span></strong> holds its setting for 5,000 cycles. Every unit ships with a signed test sheet.</div>
<div class="u" data-l10n-id="cart.total" ...>Total: <span class="l10n-dnt" translate="no">{amount}</span></div>

<!-- accent -->
<div class="u" data-l10n-id="hero.title" ...>[Ţöŕǫûé ŵŕéñçĥéš ţĥåţ šţåý îñ çåļîƀŕåţîöñ ļöŕéḿ îþšûḿ ð]</div>
<div class="u" data-l10n-id="home-hero.p.the-torqueset-40-holds.a5fd" ...>[Ţĥé <strong><span class="l10n-dnt" translate="no">TorqueSet 40</span></strong> ĥöļðš îţš šéţţîñĝ ƒöŕ 5,000 çýçļéš. Éṽéŕý ûñîţ šĥîþš ŵîţĥ å šîĝñéð ţéšţ šĥééţ. ļöŕéḿ îþšûḿ ðöļöŕ šîţ åḿéţ çöñšéç]</div>
<div class="u" data-l10n-id="cart.total" ...>[Ţöţåļ: ļöŕéḿ] <span class="l10n-dnt" translate="no">{amount}</span></div>

<!-- rtl -->
<div class="u" data-l10n-id="hero.title" ...>תורקוע שרענקהעס תהאת סתאי ינ קאליבראתיונ</div>
```

The product name, the placeholder, the tags and the numbers are untouched. The padding words bring each string to about 135 percent of its length.

The preview was built as two unpublished locales and reviewed:

```
$ python3 build_locales.py --src site --config l10n/locales.json --out preview --locale qps --locale qpr
build qps  lang qps  dir ltr  /qps  pages 3  units 46  applied 46  missing 0
build qpr  lang qpr  dir rtl  /qpr  pages 3  units 46  applied 46  missing 0
```

Defects found:

| Screen | Width | Check | What is seen | Cause | Fix |
|---|---|---|---|---|---|
| Home, after "Add to cart" | both | 5 | `1 [ŵŕéñçĥ îñ ýöûŕ çåŕţ ...] [Ţöţåļ: ...] $149` in one line | Two messages joined with `+ ' ' +` in the script | Acceptable as two sentences. Put them in two elements so each can wrap on its own. |
| Home, after "Add to cart" | both | 1 | `$149` in the cart line although the pseudo locale has no dollar price | Price and currency sign built in script: `'$' + 149 * count` | Read the price from a per-locale value and format with `Intl.NumberFormat`. |
| Contact | 390 | 26 (rtl) | The email placeholder `jane@example.com` is right-aligned and its dot order looks odd | Email field inherits `dir="rtl"` | `dir="ltr"` on email, URL and phone inputs. |
| Pricing | 1366 | 25 (rtl) | Phone number in the footer line reads with the plus sign at the wrong end | Unisolated left-to-right run | `<bdi>` around the number. |
| All | both | 1 | "Northwind Tools", "TorqueSet 40", `TS-40-EU` in plain Latin | Protected on purpose | None. Not a defect. |

No truncation and no horizontal overflow appeared, since the layout uses wrapping flex rows and logical properties. The language menu links to the real locales, which were not part of this preview build, so those links were dead in the preview. Build the preview into the same output as the real locales to avoid that.

## Run 2: Acme Health, App With A JSON Strings File

`locales/en.json`:

```json
{"app": {"title": "Acme Health Portal",
         "greeting": "Hello {name}, you have %d new results",
         "save": "Save",
         "terms": "Read the <a href=\"/terms\">terms of use</a> first",
         "id": "btn-save",
         "mail": "Write to help@example.com"}}
```

```
$ python3 scripts/pseudo_localize.py --in locales/en.json --out locales/qps.json --mode accent \
      --length-aware --protect "Acme Health" --skip-keys '^id$'
pseudo accent (lang qps, dir ltr): 0 kit files, 0 pages, 1 json files, 5 strings changed -> locales/qps.json
```

`locales/qps.json`:

```json
{"app": {"title": "[Acme Health Þöŕţåļ ļöŕéḿ îþšûḿ ðö]",
         "greeting": "[Ĥéļļö {name}, ýöû ĥåṽé %d ñéŵ ŕéšûļţš ļöŕéḿ îþšûḿ ðöļöŕ]",
         "save": "[Šåṽé ļöŕ]",
         "terms": "[Ŕéåð ţĥé <a href=\"/terms\">ţéŕḿš öƒ ûšé</a> ƒîŕšţ ļöŕéḿ îþšûḿ ðöļö]",
         "id": "btn-save",
         "mail": "[Ŵŕîţé ţö help@example.com ļöŕéḿ îþšûḿ ðö]"}}
```

With `--length-aware` the four letter label "Save" nearly doubles, the long greeting grows by about half. The company name, both placeholders, the link tag, the email address and the `id` value are unchanged.

The same file in right-to-left mode with Arabic letters:

```
$ python3 scripts/pseudo_localize.py --in locales/en.json --out locales/qpr.json --mode rtl --rtl-script arabic --protect "Acme Health" --skip-keys '^id$'
```

```json
"greeting": "هعللو {name}, يوو هافع %d نعو رعسولتس"
```

In the app, `qps` showed the "Save" button clipped at its fixed 64 pixel width (check 10) and a toast that still read "Saved" in plain English (check 3): a literal in a click handler. Both were fixed in the source before any translation was ordered.
