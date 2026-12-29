# Definition Of Done

Fill this in before the first edit. Every line must be something you can observe as true or false.

## The Request

> [Paste the request in the owner's own words.]

## Scope

| Item | Value |
|---|---|
| Pages touched | [/pricing/, /ar/pricing/] |
| Shared files touched | [styles.css, header include] |
| Languages and directions | [en LTR, ar RTL] |
| Widths | [1366, 390, 320] |
| Forms involved and where they send | [none / contact form, posts to /api/contact] |
| Must not be touched | [checkout script, legal text] |
| How it reaches live | [push to main, pipeline deploys] |
| Live URL | [https://www.example.com] |

## Done Means

| # | Statement that can be observed | How it will be checked |
|---|---|---|
| 1 | [The requested change, stated as a visible fact] | [selector bounds at 390, screenshot] |
| 2 | [The same in each other language or direction] | [same check on /ar/ with --expect-dir rtl] |
| 3 | [No page touched overflows at 320, 390 or 1366] | [qa-measure, overflow 0] |
| 4 | [No new console errors or failed requests] | [qa-measure --compare] |
| 5 | [Form failure case behaves as stated] | [intercepted request, observed message] |
| 6 | [The live URL shows the new content] | [status 200 and string "..." present] |
| 7 | [One untouched page still measures clean] | [qa-measure on /about/] |

## Known Limits Before Starting

- [For example: no access to a real phone. No reader of Arabic available.]
