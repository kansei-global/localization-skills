# Test Plan

## Automated: `scripts/test-switcher.js`

```
node scripts/test-switcher.js <file-or-url> [--ltr=en] [--rtl=ar] [--widths=1280,375]
                              [--param=lang] [--query="set=many"] [--shots=DIR]
```

Runs Chromium through Playwright. For each direction and width it checks:

| Check | Why |
|---|---|
| `dir` and `lang` on `<html>` | The page under test is really in that language |
| No horizontal overflow, closed and open | The list fits tight screens |
| Button visible, at least 44 by 44, has a name, starts collapsed | Basic operability |
| Enter opens, `aria-expanded` is true, the list is inside the viewport | Keyboard and placement |
| Each option has `lang`, `hreflang`, `href`. One is current and matches the page | Labeling contract |
| Options at least 44 pixels tall | Touch targets |
| No flag images or flag emoji | Labeling rule |
| Tab enters the list, Escape closes and returns focus | Keyboard contract |
| Outside click closes, tabbing out closes | Dismissal |
| Choosing another language lands on a page with that `lang` | Navigation |
| Greeting shows once, not on reload, not with reduced motion | Motion rules |
| No script errors | Health |

Run it for each configuration that matters: two languages, the full list, and a page from a
section with fewer languages. Use `--shots` and look at the screenshots. A passing script
does not prove the result looks right.

The script assumes the reference class names and a language query parameter. For sites with
the language in the path, change `urlFor` to return the right URL per language.

## Manual Checks

### Keyboard

- [ ] Tab reaches the button in a sensible place in the header order.
- [ ] Enter and Space both toggle.
- [ ] Tab walks through all options and leaves the list, which then closes.
- [ ] Shift+Tab from the first option returns to the button.
- [ ] Escape closes from the button and from any option.
- [ ] Focus is always visible.
- [ ] Inside a mobile menu or dialog, Escape closes only the list.

### Screen Readers

Test with at least one desktop and one mobile screen reader if the audience warrants it.

- [ ] The button is announced with "Language", the current language and the collapsed state.
- [ ] Expanded state is announced after activation.
- [ ] Options are announced as links, each name pronounced in its language.
- [ ] The current option is announced as current.
- [ ] A fallback note is read with its option.
- [ ] The greeting is not announced.

### Visual And Layout

- [ ] Widths 320, 375, 768, 1280 and one very wide. LTR and RTL.
- [ ] The longest language name fits. The list never leaves the viewport.
- [ ] 200 percent zoom and increased text spacing.
- [ ] Light and dark themes. Forced colors mode.
- [ ] The current-language mark is visible without color.
- [ ] In RTL the component sits at the left end and the list opens inside the viewport.
- [ ] The header does not shift when the greeting plays.

### Behavior

- [ ] Every language option on every page type leads to the same page in that language.
- [ ] A page missing in one language follows the chosen rule (note, hide or labeled link).
- [ ] A section with fewer languages lists only its languages.
- [ ] Query strings and fragments are kept or dropped as decided.
- [ ] Switching inside a form or cart keeps state or warns.
- [ ] With JavaScript disabled the language links are still reachable.
- [ ] Open in new tab works on each option.
- [ ] A shared link to a language URL opens in that language in a clean browser profile,
      whatever was stored before.
- [ ] The stored choice is used only at the neutral entry point.
- [ ] With reduced motion set in the operating system, nothing animates.

### Search And Metadata

- [ ] `hreflang` tags match the switcher's exact targets, are reciprocal and include
      `x-default`.
- [ ] Each target page's `lang` matches.
- [ ] Draft languages appear nowhere.
- [ ] Browser translation tools leave the language names untouched (`translate="no"`).

## Test Record Template

```
Language switcher test record
Date, build:
Configurations tested (languages, sections):
Script result (passed / failed, widths, directions):
Screenshots reviewed: yes / no
Keyboard: done / not done
Screen readers used:
Zoom, forced colors, reduced motion:
Missing-page and limited-section cases:
Hreflang consistency check:
Not tested:
Open issues:
```
