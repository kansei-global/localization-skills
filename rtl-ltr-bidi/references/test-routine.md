# Test Routine For Both Directions

Run this after conversion and again before release. Record what was done. A test that was not
run is reported as not run.

## 1. Static Checks

```
python3 scripts/scan_direction.py src/ --only replace --fail
python3 scripts/scan_direction.py src/ --only review
```

- `replace`: zero findings, or each one marked `rtl:ignore` with a reason in the comment.
- `review`: each finding has a recorded decision (flip, keep, override).
- Search the code for: `row-reverse`, `direction:`, `bidi-override`, `scrollLeft`,
  `offsetLeft`, `clientX`, `.left`, `translateX`, `&lrm;`, `\u200e`, `\u200f`.

## 2. Pages And Widths

List every page type and state: home, listing, detail, form, checkout or sign-up flow, account,
search results, empty states, error pages, legal pages, emails.

For each, in RTL and in LTR, at a wide width (1280 or more) and a narrow width (375 or 390),
and at 320 where the audience warrants it:

- No horizontal overflow. Scripted check:

```js
document.documentElement.scrollWidth <= document.documentElement.clientWidth
```

- Text starts on the reading side. Headings, paragraphs, lists and captions.
- Navigation order, logo side, sidebar side.
- No clipped text in buttons, tags, table cells and inputs.
- Icons: directional ones flipped, the rest unflipped.
- Rounded corners, accent borders, shadows and gradients on the intended side.
- Scrollbar side and sticky elements.

Take screenshots of both directions and look at them. An overflow check passing does not mean
the page looks right.

## 3. Interactions

Click through, with pointer and with keyboard:

- Menus, submenus, dropdowns, tooltips, popovers: open on screen, on the right side.
- Dialogs and drawers: enter and leave from the mirrored edge.
- Carousels and tabs: next and previous go the right way, arrow keys follow visual direction.
- Sliders and range inputs, steppers, ratings.
- Forms: type an email, a phone number, a free-text line in each direction. Trigger each
  validation error. Check placeholders.
- Date pickers, autocompletes, file upload names.
- Toasts and notifications.
- Tables: sort, sticky columns, horizontal scroll.
- Drag and drop, swipe gestures on a touch device or emulation.
- Scroll-linked effects and anchors.

## 4. Text Order

Prepare test values and place each at the start, middle and end of a sentence in the other
direction:

- A Latin brand name with a digit: "Acme Pro 2".
- A term with symbols: "C++", "(beta)".
- A phone number with a plus sign and spaces.
- A signed number, a range, a percentage, a price.
- A URL, an email address, a file path.
- A user name in the opposite script.
- A date and a time in digits.

Check: sentence-final punctuation on the reading end, brackets pairing, the value itself
unscrambled, the ellipsis side when truncated. Check page titles and notification text, where
markup is not available.

## 5. Other Surfaces

- Emails: RTL template in the mail clients the audience uses. Record which.
- PDFs: letters joined, order correct, copy and paste gives logical order, page numbers and
  margins mirrored.
- Canvas and SVG: labels on the mirrored side, no mirror writing.
- Embeds: language and direction passed in.

## 6. Regression In LTR

Compare LTR screenshots from before the work and after. The pass condition is no difference.
Any difference is a defect in the conversion, not an acceptable side effect.

## 7. Accessibility

- A screen reader announces the page in the right language (`lang`) and reads mixed strings in
  logical order.
- Focus order follows the mirrored visual order because DOM order is logical. If focus jumps
  around, something was reordered visually with `order` or `row-reverse`.
- Zoom to 200 percent in RTL. No loss of content.

## 8. Human Review

A native reader looks at real pages, not at strings in a spreadsheet. Ask them about:

- Line order in mixed sentences.
- Whether sliders, charts and timelines run the expected way.
- Anything that "feels translated from LTR".

Record who reviewed, what they covered and what they found. If no native reader was available,
write that in the report in plain words.

## Test Record Template

```
Direction test record
Date:
Build or commit:
Languages tested (direction):
Pages and states:
Widths:
Interactions clicked:
Text-order values used:
Other surfaces (email clients, PDF, embeds):
LTR regression: compared / not compared
Native review: by whom, scope, findings
Not tested:
Open items:
```
