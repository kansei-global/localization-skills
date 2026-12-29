---
name: content-chain-journey-map
description: Maps the customer journey and builds a content chain in which every piece hands the reader to the next one. For each stage, first touch to repeat buyer, it sets the reader's question, the content piece, the channel, the single next step, the trigger and the measure. Covers entry points (site, form, ad, referral), what a lead receives at once and over the following weeks, a value-first email cadence with frequency and exit rules, a matrix of every asset against stage and segment that exposes gaps and dead ends, separate journeys per language that never mix languages, and an inventory of every form and email with its owner. Outputs a journey map table, a Mermaid chain diagram, a gap list and a 90-day build order. Use when the user says "map the customer journey", "build a content funnel", "plan lead nurturing", "what happens after someone fills the form", or "find gaps in our content".
license: MIT
---

# Content Chain Journey Map

## What This Skill Produces

1. **A journey map table.** One row per stage: the reader's question, the content piece, the
   channel, the single next step, the trigger and the measure.
2. **A content chain diagram** in Mermaid, one per language, showing how each asset hands the
   reader on.
3. **A content matrix.** Every asset against stage and segment, with the empty cells marked.
4. **A form and email inventory.** Every form and every email, what it triggers and who owns it.
5. **A gap list.** Dead ends, missing stages, mixed languages, assets nobody owns.
6. **A 90-day build order.** What to build first, in three blocks of about 30 days.

The idea behind all six: a piece of content is finished only when it says what the reader should
do next, and that next thing exists.

## When To Use It

Use it when a company has content and leads but no clear path between them. Typical signs: a form
that ends in a bare "thank you", a download with no follow-up, a newsletter nobody planned,
several languages with different levels of care, or nobody able to say what a new lead receives
in the first week.

Use it before writing new content, so the new piece has a place in the chain.

Do not use it to write the content itself, to set up the email tool, or to design ads. It plans
what must exist and in what order. For multilingual email production see the
`multilingual-email-kit` skill. For positioning that the content should carry see the
`positioning-pillars` skill.

## What To Ask Or Find First

Find what you can from the site and any material the user shares. Ask for the rest in one message.

| Input | Why it matters | Default if unknown |
|---|---|---|
| What is sold and the usual time from first contact to purchase | Sets the length of the chain and the cadence | Ask. Do not assume |
| Audience segments, two to four | The matrix has a column per segment | One segment, "all" |
| Languages and markets served | Each language gets its own journey | The languages the site is published in |
| Every way a person first arrives | These are the entry points | Site, form, ad, referral |
| Every form and what it does today | Forms are where chains start or break | Walk the site and list them |
| Every email sent today, automatic or manual | Many exist that nobody remembers | Ask sales and support, not only marketing |
| Existing content assets | Input to the matrix | Sitemap plus downloads plus sent emails |
| Who answers a lead, and how fast in practice | The chain must match real capacity | Ask. Never promise a response time on a guess |
| Consent rules for marketing email in the markets served | Decides who may receive the cadence | Only people who asked for it |
| What is measured today | Each row needs a measure that can be read | Form sends and email clicks |

If the user cannot name what a new lead receives today, that is the first finding. Write it down.

## The Workflow

### 1. Set The Stages

Use seven stages unless the business clearly needs fewer. Read `references/journey-stages.md` for
the question, content types and measures of each.

| # | Stage | The reader is asking |
|---|---|---|
| 1 | Notice | Is this about a problem I have? |
| 2 | Explore | What are my options, and is this one worth my time? |
| 3 | Evaluate | Would this work for my case? What does it cost me in money, time and risk? |
| 4 | Decide | What exactly do I get, and what happens after I say yes? |
| 5 | Start | What do I do now, and what will you do? |
| 6 | Use | Am I getting what I expected? |
| 7 | Return | Should I buy again, buy more, or tell someone? |

Most plans stop at Decide. Stages 5 to 7 are where repeat business and referrals come from, and
they are usually empty.

### 2. List The Entry Points

List every way a person arrives: each site page reached from search, each form, each ad, each
referral route, events, direct contact. For each one write the stage the person is probably in
and the first thing they see. Read `references/entry-points-and-first-response.md`.

A person who arrives from a referral is often at Evaluate already. A person from a broad ad is at
Notice. Do not send both down the same chain.

### 3. Inventory What Exists

Fill `assets/content-chain-template.csv`, one row per asset: pages, forms, emails, ads,
downloads, call scripts, printed items. Give each a short id. Fill `next` with what the asset
points to today, even if the answer is nothing. Fill `status` with live, draft, build or missing.

Then fill `assets/form-email-inventory-template.md`. Walk every form to its end without sending
real data, or ask the owner what it triggers. Many chains break at exactly this point.

### 4. Write The Journey Map

Fill `assets/journey-map-template.md`: one row per stage and segment. Each row holds:

- **Reader's question.** In the reader's words, not the company's.
- **Content piece.** One piece that answers that question.
- **Channel.** Where the reader meets it.
- **The single next step.** One action. Not three buttons.
- **Trigger.** What moves the reader on: a click, a form sent, a number of days, a purchase.
- **Measure.** One number that shows the step works.

If a row needs two next steps, it is two rows or a real branch. Name the condition.

### 5. Define The First Response

For every form and entry point decide what the person receives:

- **At once:** a confirmation that says what was received, what happens next and when a person
  will be in touch. Only state a time the team keeps in practice.
- **In the first days:** the thing they asked for, then one useful piece connected to it.
- **In the following weeks:** the cadence from step 6, only for people who agreed to receive it.

Separate two kinds of message. A transactional message (confirmation, delivery, receipt) goes to
everyone who acted. A marketing message goes only to people who gave consent. Never use the first
as a carrier for the second.

### 6. Design The Cadence

Read `references/cadence-rules.md`. The defaults:

- One email, one idea, one action. Short enough to read on a phone without scrolling far.
- Value before offer: about three useful emails for each email with a direct offer.
- Opening sequence: four to six emails over about four weeks, gaps growing from 3 to 7 days.
- After the sequence: a steady rhythm, monthly unless the audience asked for more.
- Exit rules written before launch: reply, purchase, a booked call, unsubscribe, and silence.
- People who bought or asked for a quote leave the opening sequence. A sales conversation is
  handled by a person, with a task, not by an automatic email.

### 7. Build The Matrix And Find The Gaps

Run the checker on the CSV:

```
python3 scripts/chain_check.py chain.csv \
    --stages "Notice,Explore,Evaluate,Decide,Start,Use,Return" \
    --mermaid-dir out --matrix out/matrix.md
```

Read every finding. Then look for what the script cannot see:

- A next step that exists and does not answer the reader's next question.
- Two assets that answer the same question for the same segment.
- A stage served only by sales content when the reader still needs proof.
- An asset with an owner who left.

### 8. Split By Language

Each language is its own journey with its own entry points, forms, emails and thank-you pages.
The rules:

- A person who starts in one language never receives another language, at any step.
- Currency, units, legal text, contact hours and the reviewing person follow the language's market.
- Do not publish an entry point in a language until the steps after it exist in that language.
  A translated landing page that leads to an untranslated email is a dead end with extra cost.
- An RTL language (such as Arabic or Hebrew) needs its emails and forms checked in that
  direction. See the `rtl-ltr-bidi` skill.
- Wording in each language needs a native reviewer. Say who.

The matrix and the diagram are produced per language, so a thin journey in one language is
visible next to a full one in another.

### 9. Write The Gap List

Use `assets/gap-list-and-build-order-template.md`. Sort gaps by cost:

1. **Broken promises.** A form or button that leads nowhere, a download that never arrives.
2. **Dead ends after a signal of intent.** No confirmation after a quote request, no follow-up
   after a download.
3. **Mixed languages** inside one journey.
4. **Empty stages** for a main segment.
5. **Unowned assets** and unmeasured steps.
6. **Missing depth,** such as only one piece at Evaluate.

### 10. Set The 90-Day Build Order

Three blocks. Fix what is closest to the purchase first, because those readers already showed
intent.

| Block | Focus | Typical work |
|---|---|---|
| Days 1 to 30 | Repair | Broken promises, confirmations for every form, a next step on every live page, owners named |
| Days 31 to 60 | Connect | The opening sequence, the post-purchase emails, the handover to a person |
| Days 61 to 90 | Extend | New entry content for the weakest segment, the steady rhythm, the next language |

Each item gets an owner, a size (small, medium, large) and the measure it should move. Do not
schedule more than the team can produce. A plan nobody builds is another dead end.

### 11. Check And Deliver

Rerun the checker on the planned chain (with the missing assets added as rows with status
`missing`). The planned chain must have no dead ends, no language mixing and an exit from every
loop. Then deliver in the output format below.

## The Script

`scripts/chain_check.py` reads the chain CSV, reports findings, and writes a Mermaid diagram per
language and a matrix. Standard library only. It reads the CSV, writes only the files you ask for
and sends nothing.

```
python3 scripts/chain_check.py CHAIN.csv [--stages "A,B,C"] [--mermaid-dir DIR]
        [--matrix FILE] [--strict]
```

| Level | Finding |
|---|---|
| ERROR | Dead end, unknown next id, duplicate id, a step into another language |
| WARNING | Orphan asset, unreachable asset, loop with no exit, several next steps, step backwards, no measure, no owner, no entry point in a language |
| GAP | A stage and segment with no asset, per language |

Exit code 0 means no errors, 1 means errors (with `--strict` warnings count too), 2 means a usage
error. Try it on `assets/content-chain-example.csv`.

## Reference Files

- `references/journey-stages.md` - the seven stages in detail: reader's state, content that fits,
  next steps, measures. Read at step 1 and when filling the map.
- `references/entry-points-and-first-response.md` - entry point types, what each visitor should
  meet, and what to send at once and in the first weeks. Read at steps 2 and 5.
- `references/cadence-rules.md` - frequency, order, exits, consent and silence rules for email
  sequences. Read at step 6.
- `references/worked-example.md` - the full output for a fictional company. Read once before
  writing your own.
- `assets/journey-map-template.md`, `assets/form-email-inventory-template.md`,
  `assets/gap-list-and-build-order-template.md` - fill-in templates.
- `assets/content-chain-template.csv` - the chain CSV with its columns.
- `assets/content-chain-example.csv` - a filled chain for the worked example.
- `assets/content-chain-template.mmd` - a hand-editable Mermaid starting point.

## Rules That Must Hold

1. Every asset has exactly one next step, or a named branch, or a deliberate exit.
2. Every next step exists, or is in the build order.
3. No journey changes language.
4. Every form has an immediate confirmation that says what happens next.
5. Marketing email goes only to people who agreed. Every one has a working way out.
6. No message promises a result, a response time or a person's review unless the company keeps
   that promise in practice.
7. Every asset and every email has a named owner.
8. Every row has one measure that someone can read today or will be able to after the build.
9. A sales conversation is handed to a person. Automation supports it and does not replace it.
10. Real lead data never appears in the map, the diagram or the examples.

## Output Format

Deliver in this order:

1. **Summary,** five lines at most: the biggest break in the chain, and what the first 30 days fix.
2. **Journey map table,** per language if they differ.
3. **Content chain diagram,** one Mermaid block per language.
4. **Content matrix,** with GAP cells.
5. **Form and email inventory.**
6. **Gap list,** sorted by cost.
7. **90-day build order.**
8. **Open questions** for the owner, and what you assumed.

Mark every statement about current behavior as observed or as reported by the owner. If you did
not walk a form to its end, say so.

## Final Checklist

- [ ] Stages run past the purchase, to Use and Return.
- [ ] Every entry point is listed with its probable stage.
- [ ] Every form was walked or its behavior was confirmed by the owner.
- [ ] Every row has question, piece, channel, one next step, trigger and measure.
- [ ] The first response exists for every form: at once, first days, following weeks.
- [ ] The cadence has frequency, order and written exit rules.
- [ ] Each language has its own map, and no step crosses languages.
- [ ] The checker shows no errors on the planned chain.
- [ ] Every gap has a place in the build order or a stated reason to leave it.
- [ ] Every item in the build order has an owner and a size.
- [ ] Nothing in the output promises outcomes or names real leads.

## Common Mistakes

- **Mapping only up to the sale.** The cheapest next buyer is the last one.
- **A thank-you page that ends the journey.** It is the best-read page on the site. Give it one
  next step.
- **Three calls to action on one piece.** The reader picks none.
- **One sequence for everyone.** A person who asked for a quote does not need an introduction.
- **Offer in every email.** People leave, and the offer stops being read.
- **No exit rules.** A buyer keeps receiving "still thinking about it?" emails.
- **Translating the landing page only.** The journey then switches language at the first email.
- **Counting sends, not movement.** The measure of a step is whether readers took the next one.
- **Forgetting emails sent by other systems.** Billing, booking and support tools all write to
  the same person.
- **Planning more than can be built.** Ninety days of repair beats a year of ideas.
- **Promising a response time nobody checked** with the people who answer.
