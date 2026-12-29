# Choosing, Remembering And Changing The Locale

## Order Of Authority

1. The URL. A locale URL always renders that locale.
2. An explicit choice the user made (switcher, account setting), stored.
3. Hints: browser language, then location. Hints only produce suggestions.
4. The default locale.

Lower levels apply only where higher levels say nothing. The URL of a page inside a locale's
space always says something, so levels 2 to 4 matter only at neutral entry points.

## URL Structures

| Structure | Example | Notes |
|---|---|---|
| Path prefix | `example.com/de/` | Simple to run, one domain. The most common choice |
| Subdomain | `de.example.com` | Separate deployments possible. Cookies and sessions need care |
| Country domain | `example.de` | Strong local signal. One domain per country to buy and operate |
| Query parameter | `example.com/?lang=de` | Avoid for indexable pages. Hard to link, cache and crawl |
| No URL difference (cookie or header only) | | Do not use. Shared links and search engines get unpredictable content |

Rules:

- Use language-region in the path when two locales share a language (`/en-gb/`, `/en-us/`).
- Translate URL slugs or keep them in one language. Either way, keep a map between
  equivalent pages for the switcher and for `hreflang`.
- Each locale URL declares `hreflang` alternates for all published locales and `x-default`.
- Draft locales return not found or sit behind access control. They are not in sitemaps.

## Why Not Redirect By IP Or Browser Language

- Location is not language. Travelers, expatriates, border regions, multilingual countries.
- IP location is wrong often enough to matter: VPNs, corporate networks, mobile carriers.
- A shared link must show the recipient what the sender saw.
- Search engines crawl mostly from a few countries. Forced redirects hide other locales from
  them.
- People who are redirected against their choice cannot get back if the redirect repeats.
- Prices and legal terms depend on the locale. Changing them without the person noticing is
  a trust problem and in some markets a legal one.

Location is still useful for one thing: prefilling the shipping country, as a default the
user can change.

## The Suggestion Pattern

When the hints point to a different published locale than the page being viewed:

- Show a small, non-blocking bar or inline note. Not a modal that blocks the page.
- Write it in the suggested language first, then the current page language, so either reader
  understands it: "Diese Seite gibt es auch auf Deutsch (Preise in Euro). | View in German".
- Two actions: go to the equivalent page in the suggested locale, or stay. Both are links or
  buttons with clear text.
- Remember a dismissal. Do not ask again on every page.
- Do not show it when the user already chose a locale explicitly.
- Do not show it to crawlers in a way that changes the main content.
- Mention the currency or market when it changes, since that is what affects the buyer.

## The Neutral Entry Point

The root URL, when the default locale lives at a prefixed path, or any URL without a locale:

1. If a stored explicit choice exists, go there.
2. Else, if the browser's language list matches a published locale, either go there or serve
   the default with a suggestion. Choose one behavior and keep it.
3. Else serve the default locale.

This is the only place where an automatic redirect is acceptable, because the URL carries no
locale and the user has expressed no choice by opening it. Send `Vary` headers or use
client-side logic so caches do not serve one person's redirect to everyone.

Matching the browser language: compare the ordered language list with the published
locales, first by full tag, then by language. `de-AT` can match `de-DE` as a language match
with a suggestion to confirm the market, since the currency may be right and the legal
terms not.

## Remembering The Choice

| What | Where | Lifetime | Used for |
|---|---|---|---|
| Explicit locale choice | A first-party cookie or local storage | Months | Neutral entry point, suppressing suggestions |
| Suggestion dismissed | Same | Weeks to months | Not asking again |
| Account locale | User record | Until changed | Emails, default landing after login |
| Order locale | Order record | Permanent | All communication about that order |
| Lead locale | Lead or contact record | Permanent, updatable | Follow-up emails and calls |

- Storing a language preference is usually treated as a functional setting. Check the consent
  rules that apply to you.
- Never let a stored choice override a locale URL.
- When a user switches locale on purpose, update the stored choice.

## Switching

- The switcher links to the same page in the other locale, using the page map. See the
  `language-switcher` skill for the component.
- Switching language switches the whole locale: currency, formats, legal links.
- If the business needs language and market to vary separately (many languages in one
  country, or one language across many countries), model each combination as a locale and
  offer a two-step choice (market, then language) that still lands on a single locale URL.

## Edge Cases

| Case | Rule |
|---|---|
| Logged-in user opens a link in another locale | Show the URL's locale. Offer once to make it the account locale |
| User changes locale in the middle of a form | Warn that entered data may be lost, or carry the values across |
| Cart and currency | See the cross-locale table in SKILL.md. Decide re-price or per-locale carts |
| Saved payment methods and subscriptions | They stay in the currency they were created in. Show that currency for them, clearly labeled, even inside another locale |
| Email link opened later | The link carries the locale path. Do not depend on a cookie |
| App or widget embedded on a third-party site | Take the locale from a parameter set by the embedding page |
| Search engine preview and social sharing | Locale-specific title, description and image metadata on each locale URL |
| Error pages | The not-found and error pages render in the locale of the requested URL's prefix |
| Locale removed or unpublished | Redirect its URLs to the equivalent page in the default locale and tell stored-choice users why |
