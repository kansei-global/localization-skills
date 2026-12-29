# Worked Example: A Passing Run And A Broken Run

Northwind Tools is an invented company with a three page site in English, built into German (`/de/`) and Hebrew (`/he/`, right-to-left). The config lists both as published, protects the names "Northwind Tools", "TorqueSet 40" and "TorqueSet 90", and forbids one German term the owner rejected.

## A Good Build

```
$ python3 scripts/verify_static.py --config l10n/locales.json --site dist --src site
Checking 3 pages, locales: de, he
PASS  de   kit: every unit is translated  (46 of 46 units)
PASS  de   kit: no translation of a source text that changed since
PASS  de   kit: no ids that the source no longer has
PASS  de   kit: no empty translation
PASS  de   kit: placeholders intact
PASS  de   kit: do-not-translate spans intact
PASS  de   kit: inline graphic markers intact
PASS  de   kit: no script or frame tags in translations
PASS  de   kit: no unit identical to the source text
PASS  de   site: every page exists in the locale  (3 pages)
PASS  de   site: lang and dir on <html>
PASS  de   site: canonical points at the page itself
PASS  de   site: hreflang set is complete and the same on every version
PASS  de   site: links stay inside the locale
PASS  de   site: no broken internal links
PASS  de   site: no source-language text left in visible content
PASS  de   site: do-not-translate terms still present
PASS  de   site: placeholders still present
PASS  de   site: forbidden text absent  (1 terms)
PASS  de   site: no kit markup left in the pages
PASS  de   site: built pages are newer than source and kit
PASS  de   site: sitemap lists the locale pages
... the same 22 lines for he ...

RESULT: 44 checks, 0 failed, 0 warnings
```

Browser checks on a local server, three pages at two widths:

```
$ python3 -m http.server 8000 -d dist
$ node scripts/browser_checks.js --base http://localhost:8000 --locale /he/ \
       --paths /,/pricing/,/contact/ --lang he --dir rtl --shots shots
PASS  /he/ at 390px: opens without errors
PASS  /he/ at 390px: lang is he
PASS  /he/ at 390px: direction is rtl
PASS  /he/ at 390px: no horizontal overflow
PASS  /he/ at 390px: no cut text
PASS  /he/ at 390px: no source text left on screen
...
RESULT: 36 checks, 0 failed
```

Verdict for both locales: no automated check fails. Still open for a person: wording review by readers of German and Hebrew, the cart message after a click (not scripted in this run), and the form confirmation.

## A Broken Build

A copy of the build and the kits was damaged on purpose, one change per check, to prove the checks can fail.

| Change made to the copy | Expected check |
|---|---|
| `{amount}` removed from the German string `cart.total` | Placeholders, do-not-translate spans |
| German pricing page: canonical pointed at the English URL | Canonical |
| German pricing page: the forbidden term added | Forbidden text |
| German pricing URL deleted from the sitemap | Sitemap |
| Hebrew kit: one unit marked `new`, one hash changed | Translated, changed source |
| Hebrew contact page deleted | Page exists, broken links |
| Hebrew home page: `dir` removed, one English heading put back, one link changed to `/pricing/`, one hreflang line deleted, the product name respelled in Hebrew letters, a link to `/he/missing/` added, a protection span left in | Seven site checks |

```
$ python3 scripts/verify_static.py --config bad/l10n/locales.json --site bad/dist
FAIL  de   kit: placeholders intact
        cart.total: source ['{amount}'], translation []
FAIL  de   kit: do-not-translate spans intact
        cart.total: source ['{amount}'], translation []
FAIL  de   site: canonical points at the page itself
        de/pricing/index.html: canonical 'https://www.example.com/pricing/', expected https://www.example.com/de/pricing/
FAIL  de   site: no broken internal links
        de/contact/index.html: <a href="/he/contact/">
FAIL  de   site: forbidden text absent  (1 terms)
        de/pricing/index.html: "Drehmomentschlüssel-Lösung"
FAIL  de   site: sitemap lists the locale pages
        https://www.example.com/de/pricing/
FAIL  he   kit: every unit is translated  (45 of 46 units)
        pricing.th.model.d138
FAIL  he   kit: no translation of a source text that changed since
        home.title.northwind-tools-torque-wrenches.2118
FAIL  he   site: every page exists in the locale  (3 pages)
        contact/index.html
FAIL  he   site: lang and dir on <html>
        he/index.html: lang='he' dir=None, expected he rtl
FAIL  he   site: hreflang set is complete and the same on every version
        he/index.html: de=https://www.example.com/de/
FAIL  he   site: links stay inside the locale
        he/index.html: <a href="/pricing/"> leaves the locale, /he/pricing/ exists
FAIL  he   site: no broken internal links
        he/index.html: <a href="/he/contact/">
        he/index.html: <a href="/he/missing/">
        he/pricing/index.html: <a href="/he/contact/">
FAIL  he   site: no source-language text left in visible content
        he/index.html: Why workshops choose us
FAIL  he   site: do-not-translate terms still present
        he/index.html: "TorqueSet 40" is on the source page 2 times, on this page 0
FAIL  he   site: no kit markup left in the pages
        he/index.html
```

The exit code was 1. Note the side effect in the German locale: its language link to the deleted Hebrew contact page is reported as broken. One missing page in one locale breaks a link in every other locale, which is why all locales are built and checked together.

For the browser script, a paragraph with `white-space: nowrap` and a 60 pixel wide button with hidden overflow were added to the German home page:

```
$ node scripts/browser_checks.js --base http://localhost:8001 --locale /de/ --paths / --lang de --dir ltr
FAIL  /de/ at 390px: no horizontal overflow
        document is 1586px wider than the viewport
        main holds content 1586px wider than its box
        p sticks out by 530px
        p holds content 1056px wider than its box
FAIL  /de/ at 390px: no cut text
        button hides part of its text
FAIL  /de/ at 1366px: no horizontal overflow
        document is 893px wider than the viewport
FAIL  /de/ at 1366px: no cut text
        button hides part of its text

RESULT: 12 checks, 4 failed
```

On the damaged Hebrew pages the same script reported `direction is rtl: found ltr` and `no source text left on screen: Why workshops choose us`.

## A Pseudo Locale As Positive Control

Two pseudo locales (`qps` accented, `qpr` right-to-left) were built into the same folder as unpublished previews and checked by name:

```
$ python3 scripts/verify_static.py --config l10n/locales.json --site dist --locale qps --locale qpr
RESULT: 42 checks, 0 failed, 0 warnings
```

Since every translatable string of a pseudo locale differs from its source, a pass of "no source-language text left" here means the pages hold no text that bypasses the string system, at least none that is in the page when it loads. The sitemap check does not run for unpublished locales, and the check "unpublished locale is noindex" runs in its place.
