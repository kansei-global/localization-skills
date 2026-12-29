# Locale Rules Table: Field Guide

Read this when filling `assets/locale-rules.template.json`. The file has three top-level keys
and one entry per locale. Keys that start with an underscore are notes.

## Top Level

| Key | Meaning |
|---|---|
| `defaultLocale` | The locale served at the neutral entry point and declared as `x-default`. Must be published |
| `products` | Identifiers of everything that has a price: products, plans, fees, shipping options, thresholds. Each locale must price all of them |
| `locales` | One object per market locale, keyed by a language-region tag |

## Identity

| Field | Meaning | How to decide |
|---|---|---|
| key (for example `de-DE`) | Language and region tag. Add a script when needed: `zh-Hant-TW`, `sr-Latn-RS` | One per combination of language, currency and legal regime |
| `status` | `draft` or `published` | Published only when the whole journey exists and reviews are done |
| `language` | Language code used for `lang`, translations and templates | Usually the first part of the key |
| `region` | Country or region code | The market whose rules apply |
| `dir` | `ltr` or `rtl` | From the script of the language |
| `urlPrefix` | The URL space of this locale: `/de/`, or a full origin for a subdomain or country domain | Unique per locale. The default locale may use `/` |
| `hreflang` | The value announced to search engines | Unique per locale. Use language-region when two locales share a language |

## Money

| Field | Meaning | How to decide |
|---|---|---|
| `currency` | ISO 4217 code | The currency buyers in this market pay in. Exactly one per locale |
| `numberingSystem` | Digit set for formatting: `latn`, `arab`, `arabext`, `deva`, `thai` | A market decision for locales that have a native digit set |
| `prices` | Amount per product identifier, as a number | Set by the pricing owner per currency. Not converted at render time |
| `pricesReviewed` | Date the list was last reviewed | Update at each review |

Notes:

- Amounts are in major units as shown to the buyer (29 or 29.5). In application code and
  payment calls prefer integer minor units, converted with the currency's precision.
- Respect precision: zero decimals for currencies such as JPY and KRW, three for some such
  as KWD and BHD. The checker flags violations for a list of common currencies.
- Do not store formatted strings such as "€29". Formatting is the display layer's job.
- If one product is not sold in a market, record that as an override that hides it, and
  still decide what happens when someone opens its URL in that locale.

## Tax

| Field | Meaning |
|---|---|
| `tax.display` | `inclusive` (displayed prices contain tax), `exclusive` (tax is added later), `none` (no tax statement applies) |
| `tax.label` | The text shown with prices, in the locale's language. For example "incl. VAT" or "plus applicable sales tax" |
| `tax.name` | The local name of the tax, used in the cart, checkout and invoice |
| `tax.showBreakdownAt` | The earliest step that shows the tax amount: `product`, `cart`, `checkout`, `invoice` |

Optional additions that many stores need: `tax.rate` or a reference to the tax engine,
`tax.businessToggle` (whether a net-price view exists), `tax.idField` (whether a tax or VAT
number is collected, with its label and format), `tax.reverseChargeNote`.

Have every tax field confirmed by a qualified person for that market and record the name and
date. This skill does not provide tax advice.

## Formats

| Field | Meaning | Typical values |
|---|---|---|
| `formats.dateStyle` | Default date presentation | `short`, `medium`, `long` |
| `formats.hourCycle` | 12-hour or 24-hour clock | `h12`, `h23` |
| `formats.firstDayOfWeek` | Calendar start day | `mon`, `sun`, `sat` |
| `formats.defaultTimeZone` | IANA zone for dates when the user's zone is unknown, and for business hours | `Europe/Berlin` |
| `formats.measurement` | Unit system | `metric`, `us`, `uk` |
| `formats.paperSize` | For PDFs and printable pages | `a4`, `letter` |

Most separators and patterns do not belong in the table. The `Intl` data for the locale
already knows them. Record only decisions and overrides.

## Address, Phone, Names

| Field | Meaning |
|---|---|
| `address.lines` | Output order of address parts as line templates with placeholders: `{name}`, `{company}`, `{street}`, `{street2}`, `{city}`, `{region}`, `{postalCode}`, `{country}` |
| `address.regionLabel` | Label for the region field ("State", "Province", "Prefecture", "Emirate"), or `null` when the field is not used |
| `address.postalCodeLabel` | "ZIP code", "Postcode", "PLZ", or `null` where there is none |
| `address.postalCodeExample` | Shown as help text. Validation, if any, must be tolerant |
| `address.required` | Which parts are required in this market |
| `phone.callingCode` | Default country calling code for input help |
| `phone.example` | Example shown as help text, in international format |
| `personName.order` | `given-family` or `family-given` |
| `personName.fields` | Which name fields the forms show: a single `fullName`, or separate parts |

When the store ships to many countries from one locale, the address format follows the
destination country, and this block is the default for the locale's home market.

## Legal

| Field | Meaning |
|---|---|
| `legal.terms`, `legal.privacy` | Paths of the pages in this locale. Required |
| `legal.refunds` | Returns, cancellation or withdrawal page |
| `legal.imprint` | Company information page where the law requires one, or `null` |
| `legal.reviewedBy`, `legal.reviewedOn` | Who checked the pages for this market and when |

Add what the market needs: cookie policy, accessibility statement, shipping terms,
dispute-resolution notice, age notice. Every path must sit inside this locale's URL space.
A translated legal page is not automatically a valid one for the market. Record which
version is binding if the business declares one.

## Communication

| Field | Meaning |
|---|---|
| `emails.language` | Must equal the locale language |
| `emails.templates` | Where this locale's templates live |
| `emails.fromName` | Sender name as it should appear in this market |
| `documents.language`, `documents.currency` | Must equal the locale's |
| `documents.paperSize`, `documents.templates` | For invoices, receipts, quotes, reports |
| `payments.methods` | Methods offered in this market |
| `payments.checkoutLanguage` | Language passed to the payment provider's hosted pages |
| `support.language`, `support.hours` | What the buyer can expect. If support is in another language, say so openly on the contact page |

## Overrides

| Field | Meaning |
|---|---|
| `overrides.hide` | Identifiers of sections, products or links that are not shown in this locale |
| `overrides.replace` | Named content or settings that differ on purpose in this locale |

Keep overrides few, named and explained. They are the answer to "why does this page differ in
that market", and they stop people from hand-editing generated pages. The build applies them.

## Adding A Locale

1. Copy an existing entry of the same language or region and set `status` to `draft`.
2. Fill currency, prices and tax with the pricing and tax owners.
3. Fill formats, address, phone and names with someone from the market.
4. Create legal pages, email templates and document templates. Fill the paths.
5. Run the checker with `--all`. Fix every error.
6. Do the end-to-end review. Then set `status` to `published`.
