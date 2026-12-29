# Accessibility Specification

The switcher is a disclosure: a button that shows and hides a list of links. This is the
simplest pattern that fits, and the one assistive technology handles most predictably.

## Why A Disclosure And Not A Menu

| Pattern | Verdict | Reason |
|---|---|---|
| Disclosure (button plus list of links) | Use | Native semantics. Links are announced as links with their language. Tab works as users expect |
| `role="menu"` with `menuitem` | Avoid | Meant for application commands. Screen readers switch interaction mode, Tab is expected to leave the menu, and every arrow key behavior must be implemented |
| `role="listbox"` or custom combobox | Avoid unless the list is very long and has search | Options are not links. Selection then needs script to navigate |
| Native `<select>` | Avoid as a navigator | Navigating on change is a context change on input. Options cannot carry per-option `lang` reliably or be opened in a new tab |
| Plain inline links | Use for two or three languages | No widget at all. The most reliable option |

## Structure

```html
<div class="lsw" translate="no">
  <button type="button" class="lsw-btn" aria-expanded="false" aria-controls="lsw-list">
    <svg aria-hidden="true" focusable="false">...</svg>
    <span class="visually-hidden">Language: </span>
    <span lang="en">English</span>
    <svg aria-hidden="true" focusable="false">...</svg>
  </button>
  <ul id="lsw-list" class="lsw-pop" hidden>
    <li><a href="..." lang="en" hreflang="en" aria-current="page"><bdi>English</bdi></a></li>
    <li><a href="..." lang="de" hreflang="de"><bdi>Deutsch</bdi></a></li>
  </ul>
</div>
```

Requirements:

| Part | Requirement |
|---|---|
| Wrapper | No role needed. Optionally wrap in `<nav aria-label="Language">` when the switcher is a standalone block, such as in the footer. Avoid adding many extra navigation landmarks in the header |
| Button | A real `<button type="button">`. `aria-expanded` is `"false"` or `"true"`. `aria-controls` points to the list id |
| Button name | Visible text is the current language's native name. A visually hidden prefix gives context ("Language: ") in the page language. If `aria-label` is used, it must contain the visible text |
| Icons | `aria-hidden="true"` and `focusable="false"` |
| List | `<ul>` with the `hidden` attribute when closed. Hidden means not rendered, not focusable and not exposed |
| Options | `<a href>` with `lang` and `hreflang`. Native name as text |
| Current option | `aria-current="page"` when it links to the current page, or `aria-current="true"`. Plus a visible indicator that does not rely on color alone |
| Fallback note | Real text inside the link, so it is announced: "日本語, Home page" |
| Short label on mobile | `aria-hidden="true"` on the short code, with the full name kept in the accessible name |

## Keyboard

| Key | Focus on | Result |
|---|---|---|
| Tab | Anywhere | Moves to the button, then, if open, through the links in order, then out. Leaving the component closes the list |
| Enter or Space | Button | Toggles the list. Focus stays on the button |
| Enter | Link | Follows the link |
| Escape | Button or a link, list open | Closes the list and moves focus to the button |
| Arrow Down | Button, list closed | Optional: opens and moves focus to the first link |
| Arrow Down, Arrow Up | Link | Optional: next or previous link, wrapping |
| Home, End | Link | Optional: first or last link |

Notes:

- Do not move focus into the list when it opens by click or Enter. The user decides.
- Do not trap focus. This is not a dialog.
- Arrow keys do not change meaning in RTL here, because the list is vertical.
- Escape must not also close a parent dialog or menu. Stop the event when the list handled
  it.

## Pointer And Touch

- Opens on click or tap, never on hover alone.
- A click outside closes the list. A click on the button toggles.
- Targets are at least 44 by 44 CSS pixels, with no overlap between adjacent options.
- The list does not close on scroll inside itself. Use `overscroll-behavior: contain` so
  scrolling the list does not scroll the page.

## Focus

- Visible focus indicator on the button and on each link, with at least 3 to 1 contrast
  against adjacent colors. Do not remove outlines without replacing them.
- After Escape, focus returns to the button.
- After navigation, the new page loads with normal focus order. Do not move focus to the
  switcher on the new page.
- When focus moves out of the component, the list closes, so a hidden list never holds
  focus.

## Screen Reader Experience

Expected announcements, in the wording of the screen reader in use:

1. On the button: "Language: English, button, collapsed".
2. After activation: "expanded". The user moves forward into the list.
3. On the list: "list, 3 items".
4. On each link: the language name pronounced in that language because of `lang`, "link",
   and "current page" on the current one.

Check that:

- Names are pronounced with the right voice where the screen reader has one. Without `lang`,
  a name in another script may be spelled out or skipped.
- The greeting animation is not announced (`aria-hidden="true"`).
- No live region announces the open state. `aria-expanded` is enough.

## Language Attributes

- `lang` on each option is the target language tag, the same value as `hreflang`.
- `lang` on the button's visible name is the current language.
- The hidden "Language: " prefix is in the page language and needs no `lang`.
- A fallback note written in a different language than its option needs its own `lang`.
- Wrap names in `<bdi>` so a right-to-left name inside a left-to-right list, or the reverse,
  keeps punctuation and marks in place.

## Visual Requirements

| Item | Requirement |
|---|---|
| Text contrast | At least 4.5 to 1 for names, including hover and current states |
| Non-text contrast | Button border or shape and the current-item mark at least 3 to 1 |
| Zoom | Usable at 200 percent zoom and with text spacing increased. Names wrap, nothing is clipped |
| Reflow | No horizontal scrolling at 320 CSS pixels wide |
| Forced colors | Works in high contrast modes. Use real borders and `currentColor`, not background images, for meaning |
| Motion | All transitions inside `prefers-reduced-motion: no-preference`. Nothing flashes |
| Color scheme | Follows the site's light and dark themes |

## Without JavaScript

- The links must exist in the HTML. With script disabled, show the list as plain links
  (for example in a `<noscript>` block or by rendering the list open by default and letting
  the script collapse it).
- The reference file builds the list in script for brevity. A production build renders it on
  the server.

## Related Success Criteria (WCAG 2.2)

| Criterion | How the pattern meets it |
|---|---|
| 1.3.1 Info and Relationships | Button, list and links are native elements |
| 1.4.1 Use of Color | Current language marked with weight and a shape |
| 1.4.10 Reflow, 1.4.12 Text Spacing | Flexible sizes, sheet layout on narrow screens |
| 1.4.13 Content on Hover or Focus | Not hover-triggered |
| 2.1.1 Keyboard, 2.1.2 No Keyboard Trap | Full keyboard operation, no trap |
| 2.4.3 Focus Order, 2.4.7 Focus Visible | DOM order equals visual order, visible outline |
| 2.5.3 Label in Name | Accessible name contains the visible language name |
| 2.5.8 Target Size (Minimum) | 44-pixel targets exceed the minimum |
| 3.1.2 Language of Parts | `lang` on each language name |
| 3.2.2 On Input | Navigation happens on link activation, not on selection change |
| 4.1.2 Name, Role, Value | Native roles, `aria-expanded` state |

This table is a guide for review, not a conformance claim. A full audit covers the whole page.
