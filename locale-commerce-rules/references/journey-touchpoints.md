# Journey Touchpoints And Handoffs

Use this list to map one journey per locale. For each touchpoint record the system, where
it gets the locale, and whether a version exists for the locale.

## Before The Site

| Touchpoint | Locale check |
|---|---|
| Ads and their landing URLs | Ad language, currency in the ad text and landing page locale match |
| Search result title and description | Locale-specific metadata, `hreflang` set |
| Social preview cards | Locale-specific title, description, image text |
| Marketplace or app store listings | Listing language and price match the destination locale |
| Links in partner sites and newsletters | Point to the right locale URL |

## On The Site

| Touchpoint | Locale check |
|---|---|
| Header, navigation, footer | Language, legal links to this locale's pages |
| Page content, images with text, video subtitles | This locale's language. No source-language leftovers |
| Prices everywhere: cards, tables, banners, badges, structured data | This locale's currency and tax label, from the price list |
| Promotions and coupons | Amounts and thresholds in this currency. Terms in this language |
| Cookie or consent banner | Language and legal references of this locale |
| Popups, exit offers, announcement bars | Often injected by separate tools. Need a variant per locale |
| Chat widget and bot | Language passed in. Opening hours in the locale's time zone |
| Search, filters, sorting | Collation, localized facets, units |
| Forms: labels, placeholders, help text, validation messages, select options | All in this language. Browser-native validation messages follow the browser, so write your own |
| Confirmation or thank-you pages | A page per locale. A frequent leak |
| Error pages (not found, server error, maintenance) | Rendered in the locale of the URL |
| Downloadable files (brochures, price lists, guides) | A file per locale, or a clear label when only another language exists |
| Embedded third-party content (maps, booking, reviews, video) | Locale parameter set |
| Accessibility texts: alt text, aria labels, skip links | Translated. Easy to miss |
| Structured data and feeds | Currency code and language match the page |

## Cart, Checkout, Payment

| Touchpoint | Locale check |
|---|---|
| Cart lines, totals, tax line, shipping options | One currency. Tax name and breakdown per the rules table |
| Shipping and delivery estimates | Dates in locale format, carrier names that exist in the market |
| Address and phone fields | Format of the destination country |
| Payment methods | Those offered in this market |
| Hosted payment page, wallet sheets, 3-D Secure screens | Language passed to the provider. Amount and currency equal the cart |
| Terms acceptance and required notices | This locale's legal texts |
| Order confirmation page | Language, currency, order locale stored |

## After The Purchase

| Touchpoint | Locale check |
|---|---|
| Order confirmation email | Order locale. Subject, body, amounts, dates, footer, legal links |
| Invoice or receipt (PDF or page) | Language, currency, number and date formats, paper size, required legal content for the market |
| Payment provider's own receipt | Provider setting per transaction, where available |
| Shipping notifications, tracking page | Order locale. Carrier tracking pages may be outside your control. Say so |
| Account area and order history | Each order in its own currency |
| Subscription renewals, failed payment notices, price change notices | Order or subscription locale |
| Refund and cancellation messages, credit notes | Same currency as the charge |
| Review requests, surveys, win-back campaigns | Order locale |
| Marketing emails and newsletters | Contact's locale. A list or segment per locale |
| SMS and push notifications | Same, with length limits per language |
| Support: auto-replies, macros, help center articles | Ticket or order locale |
| Legal notices sent later (terms updates) | Locale of the contract |

## Handoff Fields

At each handoff between systems, pass these fields and store them:

| Field | Example | Why |
|---|---|---|
| `locale` | `de-DE` | Selects language, formats and templates |
| `currency` | `EUR` | Explicit, even though it follows from the locale. Guards against mismatches |
| `amount` in minor units | `2900` | No rounding differences between systems |
| `tax_display` and tax amounts | `inclusive`, `463` | Same numbers on site, email and invoice |
| `time_zone` | `Europe/Berlin` | Dates in emails and documents |
| `page_url` | the locale URL | Links back to the right locale |

Typical handoffs: site form to CRM, site to email tool, cart to payment provider, payment
webhook to order system, order system to invoicing, order system to shipping, any of these to
analytics.

Rules:

- A receiving system must not guess the locale from an email domain, a phone prefix or a
  country field.
- If a field is missing at the receiver, treat it as an error to fix at the sender. A silent
  default to the source language is how mixed journeys happen.
- Automations branch on `locale` once, at the top, and each branch is complete. Avoid
  per-step language conditions scattered through a flow.

## Readiness Rule

A locale is ready to publish when every row in these tables is one of:

- Done: exists in the locale and was seen by a reviewer.
- Not applicable: the touchpoint does not exist for this business.
- Accepted gap: outside your control (for example a carrier's tracking page), labeled for the
  user where possible, and listed in the report.

Anything else is a blocker.
