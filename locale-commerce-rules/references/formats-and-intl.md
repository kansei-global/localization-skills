# Formatting With Locale APIs

Use the platform's locale data. In browsers and JavaScript runtimes that is the `Intl` API.
Server languages have equivalents based on the same CLDR data (for example ICU bindings,
Babel for Python, `NumberFormatter` and `IntlDateFormatter` in PHP, `java.text` and
`java.time`, .NET `CultureInfo`). Use one data source for server and client where possible,
since small differences between data versions cause mismatches.

## API Map

| Need | API | Example |
|---|---|---|
| Money | `Intl.NumberFormat(locale, { style: "currency", currency })` | `de-DE`, EUR, 1234.5 gives `1.234,50 €` |
| Plain numbers | `Intl.NumberFormat(locale)` | `en-IN` groups as `12,34,567` |
| Percent | `Intl.NumberFormat(locale, { style: "percent" })` | Space and sign position vary |
| Compact numbers | `{ notation: "compact" }` | 1.2K, 1,2 Tsd. |
| Units | `{ style: "unit", unit: "kilometer" }` | Localized unit names |
| Dates | `Intl.DateTimeFormat(locale, { dateStyle, timeZone })` | Order, month names, calendar |
| Times | `{ timeStyle, hourCycle, timeZone }` | 12 or 24 hours |
| Date ranges | `formatRange(start, end)` | Collapses shared parts correctly |
| Relative time | `Intl.RelativeTimeFormat` | "in 3 days", "yesterday" |
| Lists | `Intl.ListFormat` | "A, B and C" with local conjunction and commas |
| Plurals | `Intl.PluralRules` | Categories: zero, one, two, few, many, other |
| Names of languages, regions, currencies | `Intl.DisplayNames` | Country pickers, currency names |
| Sorting and search | `Intl.Collator` | Alphabetical order differs by language |
| Text segmentation | `Intl.Segmenter` | Graphemes, words, sentences |
| Locale facts | `Intl.Locale` | Script, region, numbering system, week info where supported |

## Money

```js
function formatMoney(amountMinor, currency, locale) {
  const digits = new Intl.NumberFormat("en", { style: "currency", currency }).resolvedOptions().maximumFractionDigits;
  return new Intl.NumberFormat(locale, { style: "currency", currency }).format(amountMinor / 10 ** digits);
}
formatMoney(2900, "EUR", "de-DE");   // 29,00 €
formatMoney(2900, "USD", "en-US");   // $29.00
formatMoney(3000, "JPY", "ja-JP");   // ￥3,000
```

Rules:

- Locale and currency are two inputs. The locale controls the pattern. The currency controls
  the symbol and decimals. Inside one market locale they always come as the pair from the
  rules table.
- Do not drop decimals by string surgery. Use `maximumFractionDigits: 0` only when the
  business decides to show whole amounts, and only when the amount is whole.
- When several dollar currencies can appear, use `currencyDisplay: "symbol"` (which gives
  `US$`, `CA$` where needed) or `"code"`. `"narrowSymbol"` shows a bare `$`.
- Ranges and "from" prices: format each amount, and put the sentence around them in the
  translation with placeholders.
- Do math in integer minor units or a decimal type. Never in binary floating point.
- Free is a word, not `0,00 €`. Put it in the translations.
- In RTL text, isolate the formatted amount (see the `rtl-ltr-bidi` skill).

## Numbers And Digits

- Separators differ: `1,234.56`, `1.234,56`, `1 234,56`, `1'234.56`.
- Parsing user input is the reverse problem. Accept the locale's separators, and be tolerant
  of the other common form. Reject ambiguous input with a clear message, do not guess.
- Use `inputmode="decimal"` on numeric text fields. `type="number"` behaves inconsistently
  with locale separators.
- Digit sets: choose per locale with the numbering-system extension, for example
  `ar-AE-u-nu-latn`. Record the choice in the rules table.

## Dates And Times

- Store instants in UTC. Store calendar dates (a birthday, a delivery date) as dates without
  a time zone.
- Display with an explicit `timeZone`. For events, show the zone name.
- Never show `03/04/2025` to an audience in more than one country. Use `dateStyle: "medium"`
  or longer, which spells the month.
- Week start, weekend days and week numbering differ. Calendars and date pickers take them
  from the locale or the rules table.
- Some locales default to a non-Gregorian calendar (for example `th-TH`, `fa-IR`,
  `ar-SA` in some data versions). Decide per market whether to force Gregorian with the
  `-u-ca-gregory` extension, and record it.
- Durations and deadlines ("within 14 days") are legal content in many markets. Keep them in
  translated, reviewed text.

## Plurals, Lists And Sentences

- Use a message format with plural categories. Many languages have more than two forms, and
  some have a separate form for zero or two.
- Never build sentences from fragments. Word order and agreement differ.
- Use `Intl.ListFormat` for "A, B and C".
- Sort lists (countries, cities) with `Intl.Collator(locale)`, after translating the names.

## Addresses

- There is no universal address form. Order, required parts and names of parts vary: some
  countries have no postal codes, some put the postal code before the city, some write the
  largest unit first, some need a region and many do not.
- Drive the form and the printed layout from the destination country, using the `address`
  block of the rules table or a maintained address metadata library.
- Minimum safe form when you cannot specialize: country, full name, two free address lines,
  city or locality, region (optional), postal code (optional, no strict validation).
- Validate softly. A rejected valid address costs a sale. Normalize for carriers on the
  server.
- Print addresses in the destination country's format and script, with the country name in a
  language the origin postal service can read.
- Use `autocomplete` attributes (`street-address`, `postal-code`, `address-level1`,
  `address-level2`, `country`) so browsers can fill the fields.
- Country lists: localized names, sorted in the locale's order, with the locale's home market
  first if that helps.

## Phone Numbers

- Store in international format (E.164: plus sign, country code, digits).
- Accept national format for the locale's home country and international format for others.
  A phone parsing library with country metadata does this reliably.
- Display in national format to a domestic audience, international otherwise.
- Do not force a fixed mask. Number lengths vary inside one country.
- `type="tel"` and `autocomplete="tel"`. The field stays left-to-right in RTL pages.

## Personal Names

- A single "Full name" field is the most inclusive. Split fields only when a system needs
  the parts.
- Do not assume order. Many cultures put the family name first.
- Do not require a family name, do not restrict characters to Latin letters, do not force
  capitalization.
- Greetings ("Dear ...") are locale-specific text with placeholders. Formal and informal
  address is a brand decision per language (see the `brand-language` skill).

## Units, Sizes And Paper

- Metric or US customary or UK mixed usage: take it from the rules table and convert the
  value, not only the label.
- Clothing and shoe sizes, bed sizes, paper sizes and cooking measures are market
  conventions, not unit conversions. They need content per market.
- PDFs and print styles use the locale's paper size.

## Currency Names And Symbols In Text

- In running text, let translators write amounts through placeholders that the code fills
  with a formatted value.
- The same symbol can mean different currencies. When a page can be seen outside its market
  (shared links), make the currency unambiguous at least once near the price, for example
  with the code in the cart and checkout.
