# Config And Adaptation Guide

How to take `assets/language-switcher.html` into a project.

## What The Reference Contains

| Part | Marker in the file | Take it |
|---|---|---|
| Demo page styles | "demo page styles" | No |
| Switcher styles | "switcher styles: start" to "end" | Yes |
| Demo configuration | "demo configuration" | Replace with your own config |
| Switcher script | "switcher script: start" to "end" | Yes, or port to your framework |
| Mount point | `<div class="lsw" data-language-switcher></div>` | Yes |

The file has no dependencies and makes no network calls. The demo simulates pages with query
parameters: `?lang=`, `?set=two` or `?set=many`, `?page=article`.

## Config Fields

The script reads `window.SWITCHER_CONFIG`, or call
`initLanguageSwitcher(rootElement, config)` yourself.

| Field | Type | Meaning |
|---|---|---|
| `current` | string | Language tag of the page being viewed. Must match the page's `lang` |
| `languages` | array | Published languages in display order |
| `languages[].code` | string | Language tag, used for `lang`, `hreflang` and storage |
| `languages[].name` | string | Name in its own language |
| `languages[].short` | string | Short label for narrow headers. Defaults to the code in capitals |
| `languages[].dir` | `"ltr"` or `"rtl"` | Direction of the language. Informational in the component. The page sets its own `dir` |
| `languages[].label` | string | The word "Language" in that language. Used as the hidden prefix of the button name when this language is current |
| `languages[].greeting` | string | Optional greeting shown once after switching to this language |
| `hrefFor(code)` | function | Returns the URL of the current page in that language |
| `availableIn` | array or null | Language codes in which the current page exists. `null` means all |
| `missing` | `"fallback"` or `"hide"` | What to do with languages not in `availableIn` |
| `fallbackHrefFor(code)` | function | URL used for a missing page: section index or home |
| `fallbackNote` | object | Short note per language code for fallback links. `"*"` is the default |
| `greet` | boolean | Enable the greeting after a switch |
| `greetMs` | number | How long the greeting shows. Default 1600 |
| `remember` | boolean | Store the choice in local storage on click |
| `storageKey` | string | Storage key. Default `preferred-language` |

The component hides itself when fewer than two languages would be listed.

## Feeding It From A Page Map

Build the config on the server or at build time for each page:

```js
window.SWITCHER_CONFIG = {
  current: "de",
  languages: [
    { code: "en", name: "English", short: "EN", dir: "ltr", label: "Language", greeting: "Hello" },
    { code: "de", name: "Deutsch", short: "DE", dir: "ltr", label: "Sprache",  greeting: "Hallo" },
    { code: "ar", name: "العربية", short: "ع",  dir: "rtl", label: "اللغة",    greeting: "مرحبا" }
  ],
  availableIn: ["en", "de"],
  missing: "fallback",
  hrefFor:         (code) => ({ en: "/guides/choosing-a-drill/", de: "/de/ratgeber/bohrmaschine-waehlen/" })[code],
  fallbackHrefFor: (code) => ({ ar: "/ar/" })[code],
  fallbackNote:    { ar: "الصفحة الرئيسية", "*": "Home page" },
  greet: true, remember: true, storageKey: "preferred-language"
};
```

For a section with fewer languages, pass only that section's languages in `languages`, or
keep the full list and set `missing: "hide"`.

## Server Rendering

Preferred for production:

1. Render the button and the `<ul>` with all links in the HTML, list `hidden`.
2. Ship a smaller script that only wires behavior: toggle, Escape, outside click, focus-out,
   placement, storage, greeting. Remove the DOM-building part.
3. For no-JavaScript visitors, add a rule that shows the list as inline links, for example
   by rendering it without `hidden` and having the script add `hidden` at startup, or with a
   `<noscript>` style.

In component frameworks, keep the same DOM contract: a `<button>` with `aria-expanded` and
`aria-controls`, a `<ul hidden>` of `<a>` elements with `lang`, `hreflang` and
`aria-current`. Framework link components must render real `<a href>` elements and do a full
navigation or a locale-aware route change that also updates `<html lang>` and `dir`.

## Styling Hooks

Custom properties on `.lsw`:

| Property | Purpose |
|---|---|
| `--lsw-bg`, `--lsw-fg` | Surface and text colors |
| `--lsw-muted` | Fallback note color |
| `--lsw-line` | Border color |
| `--lsw-hover` | Hover background |
| `--lsw-focus` | Focus outline color |
| `--lsw-radius` | Corner radius |
| `--lsw-top` | Set by the script: top offset of the sheet on narrow screens |

Classes:

| Class | Meaning |
|---|---|
| `.lsw-btn`, `.lsw-pop` | Button and list |
| `.lsw-name`, `.lsw-greet`, `.lsw-short` | Current name, greeting, short label |
| `.lsw-many` | Added to the list above eight options: two columns |
| `.lsw-flip` | Added when the list would leave the viewport: aligns to the other side |
| `.lsw-greeting` | Present on the root while the greeting shows |
| `.lsw-note` | Fallback note inside an option |
| `.lsw-vh` | Visually hidden text |

Keep when restyling: 44-pixel minimum sizes, the focus outline, logical properties
(`inset-inline-*`, `text-align: start`), the `hidden` behavior, and the reduced-motion guards.

The breakpoint for the compact button and sheet list is 30rem in the reference. Set it to
the width at which your header runs out of room.

## The Two-Language Shortcut

For exactly two languages, a single link can replace the whole component:

```html
<a href="/de/preise/" lang="de" hreflang="de" class="lang-link">Deutsch</a>
```

It shows the other language's native name, links to the same page, and needs no script. Keep
the 44-pixel target and move to the disclosure list when a third language is added.

## Footer Version

```html
<nav aria-label="Language">
  <ul>
    <li><a href="/pricing/" lang="en" hreflang="en" aria-current="page">English</a></li>
    <li><a href="/de/preise/" lang="de" hreflang="de">Deutsch</a></li>
    <li><a href="/ar/pricing/" lang="ar" hreflang="ar">العربية</a></li>
  </ul>
</nav>
```

The `aria-label` text is in the page language.

## Storage And Privacy

- The reference stores only a language code, in local storage, on an explicit click.
- A cookie is needed instead when the server must read the choice at the neutral root.
- Remembering a language choice is commonly treated as a functional preference. Confirm
  against the consent rules that apply to the site.
- The greeting flag lives in session storage and is removed as soon as it is read.
