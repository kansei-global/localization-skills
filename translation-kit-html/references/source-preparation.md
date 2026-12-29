# Preparing Source Pages For Export

Fix these in the source before the first export. Each one costs minutes now and hours after translation in several languages.

## Structure

| Problem in the source | What it does to the kit | Fix |
|---|---|---|
| Loose text next to block elements: `<div>Intro text <p>More</p></div>` | One oversized unit holding the paragraph too. Export warns. | Wrap the loose text: `<p>Intro text</p>` |
| A sentence split across elements: `<span>Save</span> <span>20%</span> <span>today</span>` | Three units no translator can order correctly. | One element for the sentence, inline tags inside it. |
| A sentence completed by script: `"You have " + n + " items"` | Half a sentence in the kit, the rest invisible. | One string with a placeholder: `{n} items in your cart`, with plural forms. |
| Line breaks used for layout: `Fast<br>Simple<br>Safe` | One unit, fine, but the breaks will land in odd places after translation. | Three elements, or CSS for the layout. |
| Text in images | Not in the kit at all. | Real text over the image, or list the image for separate handling. |
| Text in CSS `content:` | Not in the kit. | Move it to the markup. |
| Same wording used for two meanings with one explicit id | One translation for both. | Two ids. |
| Uppercase typed in the source: `CONTACT US` | Translators copy the shouting, and some scripts have no case. | Normal case in the source, `text-transform` in CSS. |

## Attributes And Head

Extracted on their own: `alt`, `title`, `placeholder`, `aria-label`, `aria-description`, `label`, `value` of submit and button inputs, `content` of `description`, `og:title`, `og:description`, `og:image:alt`, `twitter:title`, `twitter:description`.

- Add custom text attributes (for example `data-tooltip`) to `text_attrs` in the config.
- An empty `alt=""` on decorative images produces no unit. That is correct.
- `value` attributes of options and hidden fields are data, not text. They are not extracted and must not be translated.
- Attributes on elements inside a text unit (the `title` of a link inside a paragraph) travel inside that unit. Translators see them as part of the inline tag. If such an attribute matters, tell the translator in a note, since some tools hide tag attributes.

## Context Notes

The export writes a note for every unit from its tag and class: "Button label, keep it short (button#add)". Add your own with `data-l10n-note` where that is not enough:

- One-word units: say whether it is a verb, a noun, a state.
- Where the string shows when that is not on the page: an error after a failed upload, a message in an email.
- Limits: characters that fit, lines that fit.
- Who speaks to whom, when the form of address could change.
- Variables: what `{amount}` will hold, with an example.

## Grouping

- Without groups there is one kit file per page.
- `data-l10n-group="faq"` on a section moves its units to their own file. Use it for long pages and for parts that go to different reviewers (legal text).
- `data-l10n-group="shared-nav"`: a name that starts with `shared` gives one file and one set of ids for all pages. Use it for header, footer, cookie notice, and any block repeated across pages.
- Order in a file is reading order. Translators work better top to bottom on a page than through an alphabetical list.

## Protected Terms

List names in `dnt` in the config before exporting. Check the first export: a name that shows up unprotected in a unit is missing from the list. A term in the list is matched as a whole word and is case-sensitive. Add spelling variants as separate entries. An entry that starts with `re:` is a regular expression, useful for prices or order codes.

## What Not To Prepare

Do not pre-translate, do not add language conditions to the source page, and do not mark every element with an explicit id. Derived ids are fine for body text that rarely changes. Explicit ids are for headlines, buttons and messages that are reworded.
