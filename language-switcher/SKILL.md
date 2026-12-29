---
name: language-switcher
description: Designs and builds a language switcher that works for two languages and for twenty. Covers placement, naming each language in its own language, why flags are not used, linking to the same page in the other language with a fallback when it is missing, hreflang consistency, a section that exists in fewer languages, an accessible disclosure pattern (button, aria-expanded, Escape, outside click, focus, lang attributes), keyboard and screen reader behavior, tight mobile headers, RTL placement, optional motion that respects reduced motion, and remembering the choice without overriding the URL. Includes a self-contained HTML, CSS and JavaScript reference implementation driven by a config object, and a Playwright test script. Use when the user says "add a language switcher", "language selector", "language dropdown", "should we use flags", or "make the language menu accessible".
license: MIT
---

# Language Switcher

## What This Skill Produces

- A switcher design decision record: pattern, placement, labels, order, behavior for missing
  pages and for sections with fewer languages.
- A page map: for every page, its equivalent URL in each language, used by both the switcher
  and `hreflang`.
- A working component based on `assets/language-switcher.html`, adapted to the project's
  stack, with server-rendered links.
- A test record from `scripts/test-switcher.js` and from manual keyboard and screen reader
  checks.

## When To Use It

Use it when a site or web app has, or will soon have, two or more languages, when an
existing switcher drops people on the home page, uses flags, fails keyboard use, or breaks in
a narrow header.

Do not use it to decide which locales exist or how currency follows language (see the
`locale-commerce-rules` skill), or to make the layout work right-to-left (see the
`rtl-ltr-bidi` skill). This skill covers websites and web apps. Native apps usually follow
the device language and offer the setting in a settings screen.

## What To Find First

1. The published languages, each with: language tag, name in its own language, direction,
   and URL structure (path prefix, subdomain or domain).
2. How many languages are expected within a year. Two, a handful, or many. This picks the
   pattern.
3. Whether "language" is really "locale" (language plus market and currency). If so, the
   label and options must say so.
4. Page parity: does every page exist in every language. Which sections exist in fewer
   languages (blog, help center, legal pages, careers).
5. Where equivalent URLs come from: translated slugs, a CMS relation, a build-time table.
6. The header at its narrowest width, and what else competes for space there.
7. Existing `hreflang` tags and sitemaps.
8. Whether a choice is already stored anywhere (cookie, account) and what reads it.

## Workflow

### Step 1. Choose The Pattern By Language Count

| Languages | Pattern | Notes |
|---|---|---|
| 2 | A single link to the other language, or the disclosure list | The link shows the other language's own name: on the English page it reads "Deutsch". Fastest for users. Move to the list when a third language is planned |
| 3 to 8 | Disclosure button with a list of links | The reference implementation |
| 9 to about 30 | Same, list in two columns with scrolling | The reference switches layout above 8 |
| More, or language plus region | A dedicated page or dialog, grouped by region, linked from the header | Add a search field only at this size |

A native `<select>` that navigates on change is not recommended. It changes context on
selection, which surprises keyboard and screen reader users, it cannot carry `lang` per
option reliably, and it cannot hold links. If a `<select>` is required, pair it with a
submit button.

### Step 2. Label Languages Correctly

- Each option shows the language's name in that language and script: Deutsch, Français,
  العربية, 日本語. A person who cannot read the current page must still recognize their
  language.
- Add `lang` to each option so screen readers pronounce it correctly and fonts match.
- Add the region only when two options share a language: "English (UK)", "English (US)",
  "Português (Brasil)". Write the region in the same language as the name.
- The button shows the current language name. Add a globe or "language" icon as a visual
  cue. An icon alone is not enough on wide screens.
- Do not use flags for languages. A flag is a country. Many languages span countries and
  many countries have several languages. Flags are appropriate only when the choice really is
  a country or market, and then with the country name beside them.
- Do not translate language names into the current page language only ("German", "Japanese").
  If the design wants both, show the native name first: "Deutsch (German)".
- Order: a fixed, predictable order that does not change between pages or languages.
  Alphabetical by native name in Latin script first, then other scripts, is a common choice.
  Do not sort by the current language's collation.
- Mark the whole component `translate="no"` so machine translation tools leave the names
  alone.

### Step 3. Place It Where People Look

- Header, at the inline end, near utility items (login, search). This is where most visitors
  look first. It mirrors to the left in RTL through logical properties.
- Repeat it in the footer as plain links. A person who cannot find the header control often
  scrolls to the bottom.
- On mobile keep it reachable without opening the main menu if space allows. Otherwise make
  it the first or last item inside the menu, as plain rows, not a nested dropdown.
- Do not hide it behind an account menu or a settings page.
- It must be visible before any wall: cookie banner, login, age gate, checkout. Those walls
  are where a person most needs their language.

### Step 4. Link To The Same Page

The switcher never sends everyone to the home page.

- Build a page map: for each page, the URL of its equivalent in every language. Sources:
  a CMS relation between translations, a shared page key in front matter, or a build table.
- Each option is a real link (`<a href>`) to the equivalent page, with `hreflang`. Real links
  work without JavaScript, can be opened in a new tab and are crawlable.
- Keep the query string and fragment when they are language-neutral (a product filter, an
  anchor that exists in both). Drop them when they are not.
- Inside a flow with state (a cart, a multi-step form), switching must keep the state or
  warn before losing it.

When the page does not exist in the target language, choose one rule per site and apply it
everywhere:

| Rule | Behavior | Use when |
|---|---|---|
| Fallback with a note (default) | The option links to the nearest existing page in that language (section index, then home) and says so in a short note | Most sites. The user still reaches their language |
| Hide | The option is not listed on this page | A whole section exists in fewer languages |
| Labeled cross-language link | The option stays and leads to the page in another language, marked with that language's name | Reference content where another language is better than nothing |

Never show a page in language A under a URL or label that claims language B. Never return
the source-language content silently.

Read `references/page-mapping-and-hreflang.md` for the map structure, slug handling,
fallback resolution and the `hreflang` rules.

### Step 5. Handle Sections With Fewer Languages

A blog or help center often exists in fewer languages than the main site.

- On pages of that section, the switcher lists only the languages in which the section
  exists. Configure this per section, not per page by hand.
- An article that exists in only some of those languages falls back to the section's index
  in the target language, with the note.
- From the rest of the site, in a language that lacks the section, either remove the
  section's navigation link or label it with the language it will open in.
- `hreflang` on those pages lists only the languages that really exist for that page.
- Write the rule down. When the site gains a language, the section does not gain it
  automatically.

### Step 6. Build The Accessible Disclosure

Start from `assets/language-switcher.html`. Read `references/accessibility-spec.md` for the
full behavior contract and the reasons behind each choice.

Markup contract:

```html
<div class="lsw" translate="no">
  <button type="button" aria-expanded="false" aria-controls="lsw-list">
    <svg aria-hidden="true">...</svg>
    <span class="visually-hidden">Language: </span>
    <span lang="en">English</span>
  </button>
  <ul id="lsw-list" hidden>
    <li><a href="/pricing/" lang="en" hreflang="en" aria-current="page">English</a></li>
    <li><a href="/de/preise/" lang="de" hreflang="de">Deutsch</a></li>
    <li><a href="/ar/pricing/" lang="ar" hreflang="ar">العربية</a></li>
  </ul>
</div>
```

Behavior contract:

- The trigger is a `<button>`. `aria-expanded` reflects the state. The list is hidden with
  the `hidden` attribute when closed, so it is out of the tab order and the accessibility
  tree.
- The list is a plain list of links. Do not use `role="menu"` or `role="listbox"`. Those
  roles promise application-style keyboard behavior and are for actions, not navigation.
- Enter and Space toggle. Tab moves through the links in order. Escape closes and returns
  focus to the button. A click or focus outside closes without moving focus.
- Arrow keys, Home and End may move between the links as a convenience. Tab must keep
  working.
- The current language has `aria-current="page"` and a visible mark that is not color alone.
- Targets are at least 44 by 44 CSS pixels. Focus is clearly visible.
- The accessible name of the button starts with the visible text. The word "Language" is in
  the current page language.
- Open on click, never on hover alone.

In production render this markup on the server or at build time. The reference builds it
from a config object for demonstration and includes a `<noscript>` fallback.

### Step 7. Fit Tight Headers And Both Directions

- At narrow widths the button shrinks to the icon plus a short code or the native short
  form. Keep the 44-pixel target. Keep the full name in the accessible name.
- Open the list as a sheet under the header, inset from both edges, with its own scrolling
  and a maximum height below the viewport height.
- Position with logical properties: the list aligns to the button's inline end and flips to
  the inline start if it would leave the viewport.
- In RTL the component sits at the left end of the header. Option text aligns to the reading
  start of the page. Each name is wrapped in `<bdi>` so a name in the other direction does
  not disturb the row.
- Do not mirror the globe icon. The chevron points down and needs no mirroring.
- Long names ("Português (Brasil)") must fit. Let the list size to its content with a
  maximum width, and allow wrapping.

### Step 8. Add Motion Only As An Extra

Optional. The component must be complete without it.

- A short open transition (under 200 ms).
- A greeting after a switch: when the new page loads after the user chose a language, the
  button briefly shows a greeting in the new language ("Hallo", "مرحبا") and returns to the
  language name. Once per switch, not on every page view.
- Guard all motion with `prefers-reduced-motion`. With reduced motion, skip the greeting and
  the transitions.
- The greeting is decorative: hide it from assistive technology, and keep the button width
  stable so the header does not shift.
- No auto-rotating language names, no sound, nothing that moves while the user reads.

### Step 9. Remember The Choice Without Overriding The URL

- On an explicit switch, store the chosen language (first-party cookie or local storage).
- Use the stored value only where the URL has no language (a neutral root) and to suppress
  "this page is available in your language" suggestions.
- Never redirect a person away from a language URL because of a stored value, browser
  language or location. A shared link must open in the language of the link.
- For logged-in users, offer to save the choice to the account. Emails follow the account or
  the order, not the last page viewed.

### Step 10. Test

Run the script against the reference or an adapted build:

```
node scripts/test-switcher.js assets/language-switcher.html --query="set=many" --shots=./shots
node scripts/test-switcher.js https://staging.example.com/ --ltr=en --rtl=ar --param=lang
```

It needs the `playwright` package with Chromium. It runs at 1280 and 375 pixels in one LTR
and one RTL language and checks: `dir` and `lang`, no horizontal overflow, target size,
collapsed start state, Enter opens, the list stays in the viewport, every option has `lang`
and `hreflang`, one current option, no flags, Tab order, Escape and focus return, outside
click, leaving by Tab, navigation to the chosen language, the greeting showing once, and no
greeting under reduced motion. It assumes the reference class names and a query parameter
for language. For path-based sites, adapt `urlFor` in the script.

Then do the manual checks in `references/test-plan.md`: a screen reader pass, zoom, forced
colors, missing-page fallback, the section with fewer languages, no-JavaScript, and
`hreflang` reciprocity.

## Rules That Must Hold

1. Every option is a link to a real URL and works without JavaScript.
2. Each language is named in its own language and marked with `lang`.
3. No flags for languages.
4. Switching keeps the user on the equivalent page. Fallbacks are stated, never silent.
5. The switcher lists only languages that are published, and on a limited section only the
   languages that section has.
6. The switcher and `hreflang` are generated from the same page map.
7. Button with `aria-expanded`, list of links, Escape, outside click, focus return, visible
   focus, 44-pixel targets.
8. The URL decides the language. A stored choice never overrides it.
9. All motion respects `prefers-reduced-motion`. The component is complete without motion.
10. The switcher is reachable before any consent, login or checkout wall.

## Output Format

Deliver:

- Decision record: pattern, placement (desktop, mobile, footer), labels and order, missing
  page rule, limited sections, storage, motion.
- The page map source and how it is kept current.
- The component files and where the config comes from.
- Test record: script output, widths and directions, manual checks done, what was not
  tested.

## Worked Example

Northwind Tools has a site in English, German and Arabic. Its guides section exists in
English and German only.

- Pattern: disclosure list (three languages, a fourth planned). Header, inline end. Footer
  repeats the three links.
- Labels: English, Deutsch, العربية. Globe icon, no flags. On phones the button shows the
  icon and EN, DE or ع.
- Page map: each page has a key. `pricing` maps to `/pricing/`, `/de/preise/` and
  `/ar/pricing/`. The build writes the switcher links and the `hreflang` tags from that map.
- Guides: on `/guides/...` pages the switcher lists English and German. The guide
  "choosing-a-drill" has no German version, so the German option links to `/de/ratgeber/`
  with the note "Übersicht". On Arabic pages the main navigation shows the guides link with
  the label "Guides (English)".
- Motion: after a switch the button shows "Hallo" for about a second and a half, then
  "Deutsch". Skipped under reduced motion.
- Storage: the choice is stored. Only the neutral root reads it.
- Tests: the script passed at 1280 and 375 in English and Arabic. Manual pass with one
  screen reader on desktop. Not tested: a mobile screen reader. Stated in the report.

## Final Checklist

- [ ] Pattern matches the language count now and in a year.
- [ ] Native names, `lang` on every option, region only where needed, stable order.
- [ ] No flags. `translate="no"` on the component.
- [ ] Header placement at the inline end, footer links, reachable on mobile.
- [ ] Options link to the equivalent page from a page map.
- [ ] Missing-page rule chosen and applied. No silent wrong-language page.
- [ ] Limited sections list only their languages.
- [ ] `hreflang` generated from the same map, reciprocal, with `x-default`.
- [ ] Button, `aria-expanded`, `hidden` list, links, `aria-current`, Escape, outside click,
      focus return.
- [ ] 44-pixel targets, visible focus, works at 200 percent zoom and in forced colors.
- [ ] Narrow header: short label, sheet list, no overflow, in LTR and RTL.
- [ ] Motion optional and guarded by `prefers-reduced-motion`.
- [ ] Choice stored. URL always wins.
- [ ] Script run at wide and narrow widths in LTR and RTL. Manual checks recorded.

## Common Mistakes

- Flags as language labels.
- Language names written in the current language only, so a visitor who cannot read it
  cannot find their own.
- Always linking to the home page of the other language.
- A `<select>` that navigates on change.
- `role="menu"` on a list of links, without the keyboard behavior that role requires.
- Opening on hover, which fails on touch and for keyboard users.
- A custom element built from `<div>` and `<span>` with click handlers and no focus support.
- Hiding the list with opacity only, so hidden links stay in the tab order.
- Listing unpublished or partly translated languages.
- A switcher and `hreflang` tags maintained separately, which drift apart.
- Auto-redirecting by location or browser language, then offering a switcher that the
  redirect undoes on the next page.
- Icon-only button with no accessible name.
- A list that leaves the viewport on phones or opens toward the wrong side in RTL.
- Decorative animation that plays on every page load or ignores reduced motion.

## Files In This Skill

- `assets/language-switcher.html`: self-contained reference implementation with a demo page.
  Demo controls in the URL: `?lang=ar`, `?set=two` or `?set=many`, `?page=article`.
- `scripts/test-switcher.js`: Playwright checks described in Step 10. Node, needs
  `playwright`.
- `references/accessibility-spec.md`: read when building or reviewing the component's
  markup, keyboard and screen reader behavior.
- `references/page-mapping-and-hreflang.md`: read when building the page map, fallbacks and
  `hreflang`.
- `references/config-and-adaptation.md`: read when adapting the reference to a project: the
  config fields, server rendering, styling hooks.
- `references/test-plan.md`: read when planning manual tests and writing the test record.
