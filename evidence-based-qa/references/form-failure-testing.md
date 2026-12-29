# Testing Forms And Their Failure Paths

A form has one way to succeed and many ways to fail. Users meet the failures first, so test them
first. The second concern is safety: a test must not create a real lead, order, payment or email.

## First, Find Out Where The Form Sends

Before any submit, read the form's code or watch the network panel and write down:

- The address the form posts to and the method.
- What that address does: stores a record, sends an email, charges a card, starts an automation.
- Whether a test mode, a sandbox or a staging address exists.
- Whether the server accepts requests from a local page. If it does, a local test is a real submit.

If you cannot tell what a submit triggers, treat it as live and do not send.

## Ways To Test Without Sending Real Data

Pick the first one that fits. They are ordered from safest to least safe.

| Method | How | What it proves | What it does not prove |
|---|---|---|---|
| Client-side only | Trigger validation without a request (empty or invalid fields) | Messages, focus, field state | Anything about the server |
| Intercept and answer | In the browser tool, route the form's request and reply with a made-up success or error | The page's handling of every server answer, including errors that are hard to cause | That the real server answers that way |
| Intercept and inspect | Route the request, read its body, then abort it | Exactly what the form would send | The server side |
| Local stand-in | Point the form at a small local server that records what it receives | The full round trip of the page | The real server |
| Server refusal | Send a request the real server must refuse, such as an empty body | The server is up and validates input, with nothing stored | The success path |
| Approved test record | Submit once with data plainly marked as a test | The real end-to-end path | Nothing is left unproven, but a record now exists |

Playwright example of "intercept and answer":

```js
await page.route('**/api/contact', route =>
  route.fulfill({ status: 500, contentType: 'application/json', body: '{"error":"server"}' }));
await page.fill('#email', 'test@example.com');
await page.click('#send');
// now observe: is there a clear message, is the typed text still there, can the user retry
```

Use only reserved test values: addresses at `example.com`, and names that say "Test".

## Rules For An Approved Test Record

Use this only when the owner has agreed that real test submits are acceptable.

1. Mark the record so that anyone can see it is a test: a name that starts with "ZZ Test" sorts to
   the end of lists and is easy to find.
2. Use an address the owner controls, never a made-up address at a real domain.
3. Send as few as possible. One per path.
4. List every record you created in the report: where it is and how it is named.
5. Do not delete records yourself unless the owner asked. Deleting is a second action with its own
   risks.
6. Never test a payment with a real card. Use the provider's sandbox or stop before payment.

## The Failure Cases

Run the ones that apply. For each, record what the user sees.

| Case | How to cause it | Expected |
|---|---|---|
| Empty submit | Click send with nothing filled | Each required field marked, first one focused, no request sent |
| Wrong format | Email without a domain, letters in a number field | A message that says what is wrong, next to the field |
| Boundary values | Shortest and longest allowed, one beyond each | Accepted inside the limit, refused outside with a reason |
| Unusual but valid input | Names with apostrophes or hyphens, non-Latin script, RTL text, a plus sign in an email | Accepted and shown correctly afterwards |
| Whitespace | Leading and trailing spaces, only spaces | Trimmed, and only-spaces counts as empty |
| File too large or wrong type | A file above the limit, a type not on the list | Refused before upload with the limit stated |
| Double submit | Click send twice fast | One request. The button shows it is working |
| Server error | Intercept and answer 500 | A plain message, typed data kept, retry possible |
| Server refusal | Intercept and answer 400 with a field error | The message reaches the right field |
| Network loss | Abort the request or go offline | A message that says it did not go through. No false success |
| Slow answer | Delay the intercepted reply by several seconds | A visible waiting state, no second submit |
| Back and reload | Go back after success, reload the success page | No second submit, no broken state |
| Consent unchecked | Leave a required consent box empty | Blocked with a clear reason. An optional box stays optional |

## What A Good Failure Looks Like

- The message is next to the cause, in the page's language, and says what to do.
- Nothing the user typed is lost.
- The message is announced to assistive technology (`aria-live` or focus moved to it).
- The layout does not break at 320 wide when the messages appear. Measure overflow again with the
  errors showing.
- The form never shows success when the request failed.

## The Success Path

Test it last and once:

- The success state says what happened and what happens next.
- The request contained what you expect and nothing else. Check the body you intercepted.
- A thank-you page or message is in the same language as the form.
- Follow-on effects (an email, a record, an event) were observed, or are listed as not checked.

## What To Write In The Report

For each form: the method used from the table above, the cases run, what was seen, any test record
created and its name, and the parts not tested (usually email arrival and the real success path).
