# Measurement Catalog

What to measure for each kind of change, and how to measure it in a browser. Each snippet runs in
the page (for example through `page.evaluate` in Playwright or in the developer console) and
returns a value you can put in the report.

## Which Checks For Which Change

| Change | Always | Add |
|---|---|---|
| Text edit | Status, content present, overflow at 3 widths, screenshots | Clipped text, each language version |
| Layout or CSS | Overflow, selector bounds, covered elements, screenshots | Tablet width, RTL version, a page that shares the stylesheet |
| New page | Status, title, `lang` and `dir`, links in and out, console errors | Sitemap entry, canonical and alternate links, social preview tags |
| Navigation or menu | Link targets, link status, open and closed state at phone width | Keyboard use, focus visible |
| Form | Failure paths, success state, what the request contains | Double submit, slow network, server refusal |
| Script change | Console and page errors, failed requests, the behavior itself | A page that loads the same script |
| Tracking | Events sent on each action, consent respected, no personal data in events | Before-consent and after-consent runs |
| Redirect | Status chain, final URL, query string kept | Old URL in sitemap or internal links |
| New language | Everything for "new page" on each page, direction, fonts loaded | Native review of wording (cannot be automated) |
| Image | Loaded, natural size against displayed size, file weight | Alt text present, layout shift |

## Widths

| Name | Width | Why |
|---|---|---|
| Desktop | 1280 to 1440 | The common laptop range |
| Tablet | 768 | A frequent breakpoint |
| Phone | 375 to 390 | The common phone range |
| Narrow | 320 | Small phones and zoomed text. If it holds here it holds above |

Test the exact breakpoint values of the stylesheet as well as one pixel below each, when a layout
change is the subject of the work.

## Snippets

### Horizontal Overflow

```js
const d = document.documentElement;
({ viewport: d.clientWidth, content: d.scrollWidth, overflowPx: d.scrollWidth - d.clientWidth })
```

Above 1 px is a defect on a page that is not meant to scroll sideways. To find the cause, list the
elements whose right edge is past the viewport, or whose left edge is below zero in an RTL page.
`qa-measure.js` does this and prints the deepest offenders.

### Text Clipped Inside Its Box

```js
[...document.querySelectorAll('button, a, h1, h2, h3, label, .card, td')]
  .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1)
  .filter(e => getComputedStyle(e).overflow !== 'visible')
  .map(e => ({ tag: e.tagName, text: e.innerText.slice(0, 40), need: e.scrollWidth, have: e.clientWidth }))
```

Catches translated labels that are cut by `overflow: hidden` or an ellipsis.

### Element Visible And Not Covered

```js
const el = document.querySelector('#send');
el.scrollIntoView({ block: 'center' });
const r = el.getBoundingClientRect();
const top = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
({ width: r.width, height: r.height, insideViewport: r.left >= 0 && r.right <= innerWidth,
   coveredBy: top === el || el.contains(top) ? null : top.tagName + '#' + top.id })
```

A fixed bar (cookie notice, chat bubble, sticky header) covering a button is one of the most
common phone defects. Check with the bar both shown and dismissed.

### Tap Target Size

```js
[...document.querySelectorAll('a, button, input, select, [role=button]')]
  .map(e => ({ e, r: e.getBoundingClientRect() }))
  .filter(x => x.r.width > 0 && (x.r.width < 24 || x.r.height < 24))
  .map(x => ({ text: (x.e.innerText || x.e.name || '').slice(0, 30), w: Math.round(x.r.width), h: Math.round(x.r.height) }))
```

24 CSS px is the WCAG 2.2 AA minimum. 44 is a comfortable target for primary actions.

### Direction And Language

```js
({ lang: document.documentElement.lang, dir: document.documentElement.dir,
   computed: getComputedStyle(document.body).direction })
```

In an RTL page also check that no element was left with a hardcoded `left` or `right` offset that
places it on the wrong side, and that mixed strings (a phone number, a product code, an email
address inside RTL text) read in the right order. The second check needs a reader of the language.

### Fonts Actually Loaded

```js
await document.fonts.ready;
[...document.fonts].map(f => ({ family: f.family, weight: f.weight, status: f.status }))
```

A font with status `error` or `unloaded` on a page that uses it means the text is shown in a
fallback. This matters most for scripts the main font does not cover.

### Links

```js
[...document.querySelectorAll('a')].map(a => ({ text: a.innerText.trim().slice(0, 40),
  href: a.getAttribute('href'), target: a.target, rel: a.rel }))
```

Check three things. The href is a real address. The address answers with status 200. The page it
leads to is the one the link text promises. The third is a human judgment: open it and read the
heading. In a multilingual site, also check that a link on a page in one language does not lead to
a page in another.

### Images

```js
[...document.images].map(i => ({ src: i.currentSrc, ok: i.complete && i.naturalWidth > 0,
  natural: i.naturalWidth, shown: Math.round(i.getBoundingClientRect().width), alt: i.alt }))
```

`natural` far above `shown` means the file is heavier than needed. `natural` below `shown` means
the image is stretched and will look soft.

### Focus Order And Keyboard Use

Press Tab through the page with Playwright (`page.keyboard.press('Tab')`) and record
`document.activeElement` after each press. Check that the order follows the reading order, that
every interactive element is reached, that focus is visible, and that an open dialog keeps focus
inside it and gives it back when closed.

### Status And Content Of A Live Page

Use a plain request, with a cache-defeating header, and look for a string that exists only in the
new version:

```
curl -s -o page.html -w "%{http_code} %{url_effective}\n" -H "Cache-Control: no-cache" https://www.example.com/pricing/
grep -c "New plan name" page.html
```

Record the status, the final URL after redirects, and the count. A count of 0 with status 200
means the old version is still being served or the deploy did not include the change.

### Tracking Events

Listen to outgoing requests and record those that go to the analytics host:

```js
page.on('request', r => { if (r.url().includes('/collect')) seen.push(r.url()); });
```

Check that the expected event fires once per action and not twice, that nothing fires before
consent when the site promises that, and that no name, email, phone number or message text is in
any event. On local runs, abort these requests after recording them so that test visits do not
reach the reports.

## What Measurement Cannot Tell You

- Whether the wording is right, in any language.
- Whether the design is pleasing or on brand.
- Whether a real person on a real phone with a slow connection can finish the task.
- Whether an email arrived and how it looks in a mail client.

Name these in the "not checked" part of the report unless a person confirmed them.
