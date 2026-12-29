# Locale Journey Review Checklist

Run once per published locale and before publishing a new one. The reviewer should read the
language. Record evidence (a screenshot or the received email) for each section.

## Setup

- [ ] Rules file passes the checker with no errors: `python3 scripts/check_locale_rules.py RULES.json --all`
- [ ] Test accounts, a test payment method and a test inbox are ready.
- [ ] Browser set to a different language and, if possible, a different location than the
      locale under test. This exposes anything that follows the browser or IP.

## 1. Entry

- [ ] The locale URL opens in this locale, whatever the browser language is.
- [ ] No automatic redirect away from a locale URL.
- [ ] A suggestion, if shown, is visible, dismissible and remembered.
- [ ] `lang` and `dir` on the page match the locale.
- [ ] `hreflang` alternates and `x-default` are present and reciprocal.
- [ ] The switcher leads to the same page in other locales and back.

## 2. Content And Prices

- [ ] No sentence in another language on any page type, including popups, banners, cookie
      notice, chat, alt texts and error pages.
- [ ] Every price is in the locale's currency. Search page sources for other currency
      symbols and codes.
- [ ] Every price carries or sits near the locale's tax statement.
- [ ] The same product shows the same price on every page, in ads and in structured data.
- [ ] Coupons, thresholds and shipping fees are in the locale's currency.
- [ ] Numbers, dates and times use the locale's formats.
- [ ] Units, sizes and paper formats fit the market.

## 3. Forms

- [ ] Labels, placeholders, options, help texts and validation messages are in the locale's
      language.
- [ ] Name fields fit local naming.
- [ ] Address fields fit the destination country. A valid local address is accepted.
- [ ] Phone field accepts a local number and an international one.
- [ ] The submission stores `locale`. Check the record in the receiving system.
- [ ] The thank-you page and the auto-reply are in the locale's language.

## 4. Cart And Checkout

- [ ] One currency throughout. Totals add up.
- [ ] Tax line uses the local tax name. Inclusive or exclusive display matches the product
      pages.
- [ ] Payment methods match the market.
- [ ] The hosted payment page is in the locale's language and shows the same amount and
      currency.
- [ ] Legal links at checkout open this locale's pages.
- [ ] Switching locale with a filled cart behaves as decided (re-price with notice, or
      separate carts).
- [ ] Switching locale during checkout behaves as decided.

## 5. After Purchase

- [ ] Confirmation page: language, currency, formats.
- [ ] Confirmation email: subject, body, amounts, dates, footer and links all in the locale.
- [ ] Invoice or receipt: language, currency, formats, paper size, legally required content
      (confirmed by the adviser).
- [ ] Charged amount on the test payment equals the displayed amount and currency.
- [ ] Follow-up messages (shipping, renewal, failed payment, refund, review request) exist
      for the locale. Trigger each one that can be triggered in a test.
- [ ] Refund arrives in the same currency.
- [ ] Order history shows the order in its own currency.

## 6. Cross-Checks

- [ ] Open a locale URL from a clean browser profile in another language: still this locale.
- [ ] Open an email link on another device: lands in the order's locale.
- [ ] Logged-in user with another account locale opens this locale's URL: page stays in
      this locale.
- [ ] A page that does not exist in this locale: the user is not shown another language
      without a label.
- [ ] Draft locales are not reachable from links, sitemaps or the switcher.

## 7. Legal And Tax Sign-Off

- [ ] Legal pages exist in the locale's URL space and carry a review date and reviewer.
- [ ] Tax display, tax label and invoice content were confirmed by a named, qualified person.
- [ ] Mandatory notices for the market (cancellation, dispute resolution, company details,
      and others the adviser names) are present.

## Report

```
Locale journey review
Locale:
Date and reviewer (reads the language: yes / no):
Build or version:
Sections completed:
Findings (touchpoint, what was mixed, source of the wrong value, fix, owner):
Not tested and why:
Accepted gaps:
Legal and tax sign-off: by whom, date, open questions
Decision: publish / keep draft
```
