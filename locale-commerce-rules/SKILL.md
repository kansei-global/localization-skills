---
name: locale-commerce-rules
description: Defines and enforces one consistent journey per locale for a site or product that sells in several markets. Language, currency, tax display, number and date formats, units, address and phone formats, legal pages, emails and documents all follow the same locale from the first page to the receipt, with no mixing. Covers a locale rules table kept in config, price lists per currency instead of live conversion, tax-inclusive versus tax-exclusive display, Intl APIs, how a locale is chosen and remembered (URL first, never silently by IP), crossing locales, and a review checklist. Includes a rules template and a checker script. Use when the user says "add a second currency", "prices show in dollars on the German site", "the confirmation email came in the wrong language", "set up locales for our store", "should we redirect by IP", or "localize checkout".
license: MIT
---

# Locale Commerce Rules

## What This Skill Produces

- A locale rules table: one config file that says, for each market locale, the language,
  direction, currency, price list, tax display, formats, address and phone rules, legal
  pages, email and document settings.
- A journey map per locale: every touchpoint from landing page to receipt, with the locale
  source for each one.
- Rules for how a locale is chosen, remembered and changed.
- A review report: a filled checklist with every mixed-locale finding and its fix.

## When To Use It

Use it when a business starts selling in a second language or currency, when buyers report
mixed language or currency, when checkout, emails or invoices are being localized, or before
launching a new market.

Do not use it for translating content (see `translation-kit-html`), for string externalization
(see `i18n-foundation`), or as legal or tax advice. Tax display, consumer law, invoicing rules
and required legal pages differ by country. This skill tells you where those decisions must be
recorded and applied. A qualified local adviser must make them.

## The Core Principle

A locale is a bundle, not a language setting. A person who enters the German journey sees
German text, euro prices, German number and date formats, German legal pages, a German
checkout, and gets a German email and a German invoice in euros. Nothing in that journey comes
from another locale: no English popup, no dollar price in a banner, no English receipt.

There are no exceptions to the pairing of language and currency inside a locale. If a market
needs a different pairing (French with Canadian dollars, German with Swiss francs), that is a
separate locale with its own row.

## What To Find First

1. Markets: which countries or regions are sold to, and in which language each one is served.
2. For each market: currency, who the buyers are (consumers or businesses), and what the law
   requires for price display, tax, cancellation, invoices and legal pages. Ask who confirmed
   this. If nobody did, record it as an open item.
3. Products and prices: is there a price per currency, or one base price that is converted.
4. Every touchpoint that shows language, money, dates or addresses. Read
   `references/journey-touchpoints.md` for the full list. Find the system behind each
   (site, shop platform, payment provider, email tool, invoicing tool, CRM, support desk).
5. How the locale is currently decided: URL, cookie, browser language, IP, account setting.
6. Where locale data is stored on leads, carts, orders and accounts.
7. What third-party systems can and cannot do per locale (hosted checkout language, invoice
   templates, email template variants).

## Workflow

### Step 1. Define Market Locales

- List locales as language-region tags: `en-US`, `en-GB`, `de-DE`, `de-CH`, `fr-CA`, `ar-AE`.
- One row per distinct combination of language, currency and legal regime. Two countries
  that share language, currency and rules can share one locale (for example a single euro
  locale in English) if the legal review agrees.
- Decide the default locale, used for the neutral entry point and for `x-default`.
- Give each locale a status: `draft` or `published`. A draft locale is never linked, indexed
  or shown in a language switcher.

### Step 2. Build The Locale Rules Table

Copy `assets/locale-rules.template.json` and fill one entry per locale. Read
`references/locale-rules-fields.md` for the meaning of each field and how to decide it.

Rules for the table:

- It is the single source. Templates, components, email builds and document generators read
  from it. No currency symbol, tax phrase, date pattern or legal link is typed into a template.
- Prices are numbers. Formatting happens at display time with the locale.
- Deliberate differences between locales (a section hidden in one market, a different offer)
  are recorded in the locale's `overrides`, not made by hand in generated output.
- The table lives in version control. Changes are reviewed.

Check it:

```
python3 scripts/check_locale_rules.py config/locale-rules.json
python3 scripts/check_locale_rules.py config/locale-rules.json --all --json
```

The checker reports missing fields, products without a price, prices with a precision the
currency does not allow, emails or documents in a different language or currency than the
locale, missing tax labels, legal pages outside the locale's URL space, and duplicate URL
prefixes. Draft locales get warnings unless `--all` is passed. It cannot judge whether tax or
legal content is correct.

### Step 3. Set Prices Per Currency

Default: a price list per currency, set by a person. Not live conversion.

Why:

- Converted prices are odd numbers that change daily. A price list gives stable, deliberate
  price points for each market.
- The displayed price, the charged amount, the invoice and any refund must be the same
  number in the same currency. Live conversion makes them drift apart.
- Tax-inclusive markets need a final price that already contains tax.
- Advertising and price-indication rules in many markets expect stable prices.

How:

- Store one amount per product per currency. Prefer integer minor units in code (cents), and
  respect the currency's precision (yen has no decimals, some currencies have three).
- Charge in the displayed currency. If the payment provider cannot, do not launch that
  currency. Do not show one currency and charge another.
- Record a review date for each price list. Review when exchange rates move beyond a
  threshold you choose (for example 5 to 10 percent) or on a fixed schedule.
- Discounts, coupons, shipping fees, minimum order values and free-shipping thresholds are
  amounts too. They need a value per currency.
- If the business insists on conversion, convert once into a stored price list with rounding
  rules, on a schedule. Never convert at render time.

### Step 4. Decide Tax Display

Record per locale in the table:

| Decision | Options | Typical pattern (confirm locally) |
|---|---|---|
| Are displayed prices tax-inclusive | inclusive, exclusive, none | Consumer sales in the EU, UK, Australia and many other markets show tax-inclusive prices. The US usually shows prices before sales tax. Business sales are often shown exclusive |
| Label beside the price | "incl. VAT", "plus tax", local wording | Required or expected in many markets |
| Where the tax breakdown appears | product page, cart, checkout, invoice | At the latest before the buyer commits |
| Tax name | VAT, GST, sales tax, local term | Use the local term in the local language |

- The label is part of the locale rules, translated and legally checked. It is never
  hard-coded.
- The same product must not appear inclusive on one page and exclusive on another within one
  locale.
- If both consumers and businesses buy, decide whether there is a toggle and which is the
  default. Record it.

### Step 5. Format With The Locale, Never By Hand

Read `references/formats-and-intl.md` for the API table, examples, and address, phone, name
and unit rules.

Rules:

- One formatting helper per data type (money, number, date, time, list, unit) that takes the
  locale from the request context. Components do not format on their own.
- Money: `Intl.NumberFormat(locale, { style: "currency", currency })` or the server-side
  equivalent. The symbol position, spacing and separators come from the locale.
- Dates: store in UTC or as ISO strings, display with the locale and an explicit time zone.
  Never show an all-numeric date such as 03/04/2025 to an international audience without
  locale formatting.
- Forms accept input in the locale's format and store a neutral format.
- Addresses and phone numbers follow the destination country's format, driven by the table.
- Units, paper size and week start follow the locale.

### Step 6. Decide How A Locale Is Chosen And Remembered

Read `references/locale-selection.md` for the decision rules, the suggestion banner pattern
and the edge cases.

Defaults:

1. The URL decides. Every locale has its own URL space (a path prefix, a subdomain or a
   country domain). A page at a locale URL always renders in that locale, for everyone,
   including search engines and people who received the link from someone else.
2. An explicit choice by the user is remembered and used only where the URL carries no
   locale (the neutral root) and for suggestions.
3. Browser language and IP location are hints. They may trigger a visible suggestion that
   the user can dismiss. They never redirect silently and never change the content of a
   locale URL.
4. Logged-in accounts store a locale. It drives emails and default landing, not the content
   of a URL the user opened on purpose.

### Step 7. Carry The Locale Through The Journey

Map every touchpoint and name its locale source. Read `references/journey-touchpoints.md`.

- Capture the locale at each handoff: add it to form submissions, cart and order records,
  payment sessions, CRM records, email triggers and document jobs. Store the full tag
  (`de-DE`), not only the language.
- The order's locale is fixed at purchase. Every later message about that order (confirmation,
  shipping, invoice, refund, review request, renewal notice) uses it, whatever the browser
  or account says later.
- Each automated email, SMS and document has a version per locale. If a version is missing,
  the automation is not ready for that locale. Do not fall back to another language silently.
- Hosted pages from third parties (payment page, booking widget, survey, chat) get the
  locale passed in.

### Step 8. Define What Happens When A User Crosses Locales

Decide and record each case:

| Case | Default rule |
|---|---|
| User switches language with the switcher | They move to the other locale's URL for the same page. Currency and formats change with it |
| Cart exists, then the locale changes | Re-price the cart from the new locale's price list and say so, or keep carts per locale. Never keep old-currency lines in a new-currency cart |
| Locale changes during checkout | Lock the locale when checkout starts. Changing it returns the user to the cart |
| Shipping country is outside the locale's market | Treat "ship to" as separate from locale. Define allowed combinations. Where tax or currency must change, tell the user before payment |
| A page does not exist in the user's locale | Do not show another language as if it were theirs. Link to the nearest page in their locale, or label the other-language page clearly. See the `language-switcher` skill |
| A section exists in fewer locales (for example a blog) | The switcher on that section lists only the locales that have it |
| Logged-in user's account locale differs from the URL | The URL wins for the page. Offer to update the account setting. Emails follow the account or the order |
| A link in an email is opened on another device | The link carries the locale in its URL |
| Support replies | Reply in the locale of the ticket or order |

### Step 9. Review The Whole Journey

Use `references/review-checklist.md`. Walk each published locale end to end as a real buyer
would: land, browse, open popups, submit a form, add to cart, pay with a test method, read
the confirmation page, open every email, open the invoice, request a refund if the system
allows a test. Record every item that came from another locale.

Automated checks help (the checker script, a crawl for the wrong currency symbol or for
source-language sentences on locale pages), but the end-to-end walk by a person who reads the
language is the test that counts. State in the report who did it and what was not covered.

## Rules That Must Hold

1. Inside one locale, language and currency never mix. No exceptions.
2. A person on one locale's journey is never shown content, prices, emails or documents from
   another locale without a clear label and a reason.
3. The URL determines the locale of a page. Nothing overrides it silently.
4. No silent redirect by IP or browser language. Suggestions are visible and dismissible.
5. Displayed currency equals charged currency equals invoiced currency equals refunded
   currency.
6. Prices come from a stored price list per currency. No conversion at render time.
7. Every price shows, or sits next to, the tax statement the locale requires.
8. Money, numbers, dates, lists and units are formatted by locale-aware functions only.
9. The locale is stored on every lead, cart and order and drives all later communication.
10. A locale is published only when every touchpoint in its journey exists in that locale.
11. Tax and legal fields carry the name of the person who confirmed them and the date.

## Output Format

Deliver:

1. The locale rules file, passing the checker.
2. A journey table per locale:

| Touchpoint | System | Locale source | Language | Currency | Status |
|---|---|---|---|---|---|

3. Locale selection rules in a short list (URL structure, storage, suggestion behavior).
4. Cross-locale case decisions (the table from Step 8, filled in).
5. Review findings: what was mixed, where, the fix, and what was not tested.
6. Open items for the legal or tax adviser.

## Worked Example

Northwind Tools sells software subscriptions in English (US) and adds Germany and the UAE.

- Locales: `en-US` (USD), `de-DE` (EUR), `ar-AE` (AED, right-to-left). URL prefixes `/`,
  `/de/` and `/ar-ae/`. Default `en-US`.
- Prices: a list per currency set by the pricing owner. The starter plan is 29 USD, 29 EUR
  and 109 AED. EUR and AED prices are tax-inclusive after the accountant's confirmation, and
  the label next to each price comes from the table. USD prices are shown before tax.
- Finding 1: the cookie banner and the exit popup were English on `/de/`. Cause: both were
  injected by a tag manager without locale. Fix: one variant per locale, selected by the
  page's `lang`.
- Finding 2: the German checkout showed euros, and the receipt email arrived in English with
  a dollar sign. Cause: the email tool had one template and the order record had no locale.
  Fix: `locale` stored on the order, a template per locale, amounts formatted with the
  order's currency.
- Finding 3: visitors from Germany who opened an English link were redirected to `/de/`.
  Removed. A dismissible bar in German now offers the German site.
- Arabic: the business chose Western digits (`ar-AE-u-nu-latn`). The invoice is generated
  from an RTL template in A4.
- Cross-locale: switching language with items in the cart re-prices the cart and shows a
  one-line notice. Checkout locks the locale.
- Checker: 0 errors. One warning stays open: the Arabic legal pages have no legal review
  date. `ar-AE` remains `draft` until that review is done.

## Final Checklist

- [ ] Every market has a locale row with language, region, direction and currency.
- [ ] The rules file passes `check_locale_rules.py` with no errors.
- [ ] A price exists for every product, fee, discount and threshold in every currency.
- [ ] Displayed, charged, invoiced and refunded currency are the same.
- [ ] Tax display and label are recorded per locale and confirmed by a named person.
- [ ] No hand-built formatting of money, numbers or dates anywhere.
- [ ] Locale URLs render their locale for everyone. No silent redirects.
- [ ] Locale stored on leads, carts, orders and accounts, and passed to third parties.
- [ ] Each email, SMS and document exists per locale. No silent fallback.
- [ ] Legal pages exist per locale inside its URL space, with a review date.
- [ ] Cross-locale cases decided and implemented.
- [ ] End-to-end walk done per published locale by someone who reads the language.
- [ ] Draft locales are not linked, indexed or listed.

## Common Mistakes

- Treating language as the locale, so `de` users in Switzerland see euro prices.
- Showing a converted price "for convenience" and charging in the base currency.
- Translating the site and leaving emails, invoices and the payment page in the source
  language.
- Redirecting by IP. Travelers, expatriates, VPN users and search crawlers all land in the
  wrong place, and shared links stop working.
- A currency switcher that is independent of language, which creates combinations nobody
  tested and no legal page covers.
- Hard-coding "$" or "incl. VAT" in a template.
- Using the browser's locale to format prices on a page in another language. The page says
  German and the number format is American.
- Formatting dates as numbers only.
- Forcing a US address form (state, ZIP code) on every country.
- Requiring a family name and given name in a fixed order, or two name fields where one is
  the local norm.
- Falling back to the default language when a translated email template is missing, without
  anyone noticing.
- Publishing a locale before its legal pages were reviewed.
- Sending renewal or refund emails in the account's current language when the order was made
  in another.

## Files In This Skill

- `assets/locale-rules.template.json`: the table to copy and fill. Two example locales.
- `scripts/check_locale_rules.py`: checker for the table. Python 3, standard library only.
  `python3 scripts/check_locale_rules.py RULES.json [--all] [--json]`.
- `references/locale-rules-fields.md`: read when filling the table.
- `references/formats-and-intl.md`: read when implementing formatting, address, phone, name
  and unit handling.
- `references/locale-selection.md`: read when deciding URL structure, detection, storage and
  suggestions.
- `references/journey-touchpoints.md`: read when mapping the journey and its handoffs.
- `references/review-checklist.md`: read when running the end-to-end review.
