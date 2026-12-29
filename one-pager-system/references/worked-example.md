# Worked Example: Northwind Tools

A fictional company that rents professional power tools to small building firms, delivers to site and repairs on site. Every number, quote and client name is invented. `assets/one-pager-template.html` holds this copy.

## Inputs

- Reader: owner or site manager of a building firm with 2 to 30 staff. Reads on a phone or a printed sheet in the site office.
- Next step wanted: book a delivery.
- Position: tool rental that delivers to site and fixes failures the same day.
- Three offers: Site Delivery, Same-Day Repair, Ready-To-Work Fleet.
- Proof available: delivery log and workshop record for 2025, one quote with permission, five client names with permission.
- Paper: A4. A Spanish version is planned, and an Arabic one later.

## Decisions And Reasons

| Decision | Reason |
|---|---|
| Headline states two outcomes in nine words | The two things buyers named first in sales calls |
| Hero proof uses "97%" and "4 h" | One figure for each half of the headline |
| Results use different figures: 1,940 of 2,000, average repair time, repeat rate, fleet size | No figure repeats between sides. "1,940 of 2,000" and "97%" are the same fact, so the hero shows the rate and side 2 shows the counts and adds three new measures |
| Context names the cost of an idle crew | Describes the situation without blaming the reader |
| Middle card is featured | Same-day repair is the difference buyers cannot get elsewhere |
| No named case study | The one-pager shows the overall record. A case study is a separate piece |
| One button: "Book a delivery" | Says what happens next |
| Secondary link to the price list | For readers who are not ready to book |
| One footnote | All starred figures come from the same own-data source |

## Budget Report

Output of `python3 scripts/word_budget.py assets/one-pager-template.html`, shortened:

| Block | Words | Budget |
|---|---|---|
| headline | 9 | 10 |
| subhead | 19 | 22 |
| context | 45 | 45 |
| shift | 30 | 30 |
| offer-1-body | 28 | 28 |
| quote | 18 | 30 |
| cta-title | 10 | 12 |
| Total | 442 | |

The first draft of the context paragraph ran to 46 words and the callout to 32. Both were cut, not squeezed.

## A Boundary Kept

An earlier draft of the callout said "You will never lose a day to a broken tool." That promises an outcome the company does not control. It became "If it fails, we replace or repair it within four working hours," which is a contract term.

## Right-To-Left Sample

`assets/one-pager-rtl-sample.html` shows the same structure in Hebrew for layout testing. Points to notice in the markup:

- `7:00`, `16:00`, `97%`, `2,000` and years sit inside `bdi` elements.
- The company name stays in Latin letters inside `bdi`.
- The footnote begins with the Latin company name, so the whole line is wrapped in `bdi dir="rtl"` and the asterisk is placed first.
- The arrow in the button and the hero line art flip. The logo mark does not.

The Hebrew in that file is sample text and was not reviewed by a native editor. In a real project the translator supplies it and a native reader checks the PDF.

## Review Outcome

- Two pages at A4 and at Letter. No overflow warning.
- Four links in the PDF: button, price list, email, website.
- Open item for a real project: the phone number in the contact row is plain text. Decide whether it should be a `tel:` link.
