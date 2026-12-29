# Worked Example: Northwind Tools

Northwind Tools is a fictional company that sells hand tool sets to small workshops and to
vocational schools, online at `www.example.com`. It sells in English and has started a German
site. Everything below is invented to show what the finished output looks like. The matching
chain file is `assets/content-chain-example.csv`.

## Inputs Gathered

| Input | Answer |
|---|---|
| What is sold, time to purchase | Tool sets, 3 to 6 weeks from first contact for workshops, a school term for schools |
| Segments | Workshop owner, school |
| Languages | English (full site), German (home page and quote form only) |
| Entry points | Search article, search ad, referral card in parcels, home page, school page, guide download, quote form |
| Who answers a lead | Two sales people, English only. German requests are answered in English |
| Emails today | Guide delivery, order confirmation. Nothing else |
| Consent | A separate optional box on the guide form. About half tick it |
| Measured today | Form sends, orders |

## Summary

1. The quote form, the strongest signal of intent, ends in "Thank you" with no confirmation email
   and no statement of what happens next.
2. A guide download gets the file and then silence. About half of those people agreed to hear more.
3. After the order confirmation there is nothing: no care guide, no check-in, no reorder reminder,
   although wear parts need replacing about every six months.
4. The German journey is two pages. A German request gets an English reply.
5. The first 30 days repair the quote confirmation and the thank-you page, and settle who answers
   in German.

## Journey Map, English

| Stage | Segment | Reader's question | Content piece | Channel | Single next step | Trigger | Measure | Status |
|---|---|---|---|---|---|---|---|---|
| Notice | workshop owner | Why do my tools keep going missing or wearing out? | Article: choosing a first tool set | Organic search | Get the workshop setup guide | Link at the end | Clicks to the guide | live |
| Notice | all | A colleague sent me here | Referral card in every parcel | Referral | Visit the home page | Scan of the code | Visits from the code | live |
| Explore | workshop owner | What does a sensible setup look like? | Workshop setup guide, by form | Site | Send the form | Form sent | Completion rate | live |
| Explore | school | Do they do class sets? | Class sets page | Site | Start the calculator | Main button | Calculator starts | live |
| Evaluate | workshop owner | Would this work in my shop? | Three emails: questions, a story, a checklist | Email | Read, then use the checklist | 5, 6 and 7 days | Click rate | draft |
| Evaluate | school | How many sets, and what will it cost? | Class set calculator | Site | Ask for a quote with the result | Result shown | Completions | build |
| Decide | all | What exactly do I get and when? | Quote form, confirmation email, a call | Site, email, phone | Place the order | Quote sent by a person | Quote to order rate | confirmation missing |
| Start | all | What happens now? | Order confirmation, then the care guide | Email | Read the care guide | 2 days after delivery | Support questions in week 1 | care guide draft |
| Use | all | Is the set doing its job? | Check-in email, then a monthly workshop note | Email | Reply | 30 days after delivery | Replies | missing |
| Return | all | Is it time to replace anything? | Wear parts reminder, reorder page | Email, site | Reorder | 6 months after the order | Repeat orders | missing |

## Content Chain, English

```mermaid
flowchart TD
  subgraph s0["Notice"]
    n_ad_search(["Search ad: tool sets for small workshops<br/>paid search"])
    n_article_first_set(["Article: choosing a first tool set<br/>organic search"])
    n_referral_card(["Referral card in every parcel<br/>referral"])
  end
  subgraph s1["Explore"]
    n_home(["Home page<br/>site"])
    n_range_page["Starter ranges page<br/>site"]
    n_school_page(["Class sets for schools page<br/>site"])
    n_guide_landing(["Workshop setup guide: download form<br/>site"])
    n_email_guide["Email: here is your guide<br/>email"]
  end
  subgraph s2["Evaluate"]
    n_class_set_calculator["Class set calculator<br/>site"]
    n_email_pick["Email: three questions before buying a set<br/>email"]
    n_email_story["Email: how one workshop cut tool loss<br/>email"]
    n_email_checklist["Email: comparison checklist<br/>email"]
  end
  subgraph s3["Decide"]
    n_email_offer["Email: ask for a starter set quote<br/>email"]
    n_quote_form(["Quote request form<br/>site"])
    n_email_quote_confirm["Email: we have your request<br/>email"]
    n_sales_call["Follow-up call after the quote<br/>phone"]
  end
  subgraph s4["Start"]
    n_email_order_confirm["Email: order confirmed and what happens next<br/>email"]
    n_email_care["Email: care guide for your tools<br/>email"]
  end
  subgraph s5["Use"]
    n_email_checkin["Email: is the set doing its job<br/>email"]
    n_note_monthly["Workshop note: one tip a month<br/>email"]
  end
  subgraph s6["Return"]
    n_email_reorder["Email: time to check wear parts<br/>email"]
    n_reorder_page["Reorder page with the last order filled in<br/>site"]
  end
  n_ad_search -- "click" --> n_guide_landing
  n_article_first_set -- "link at the end of the article" --> n_guide_landing
  n_referral_card -- "scan of the code" --> n_home
  n_home -- "main button" --> n_range_page
  n_range_page -- "button under each range" --> n_quote_form
  n_school_page -- "main button" --> n_class_set_calculator
  n_guide_landing -- "form sent" --> n_email_guide
  n_email_guide -- "3 days after the download" --> n_email_pick
  n_class_set_calculator -- "result shown" --> n_quote_form
  n_class_set_calculator:::planned
  n_email_pick -- "5 days later" --> n_email_story
  n_email_pick:::planned
  n_email_story -- "6 days later" --> n_email_checklist
  n_email_story:::planned
  n_email_checklist -- "7 days later" --> n_email_offer
  n_email_checklist:::planned
  n_email_offer -- "click on the button" --> n_quote_form
  n_email_offer:::planned
  n_quote_form -- "form sent" --> n_email_quote_confirm
  n_email_quote_confirm -- "quote sent by a person" --> n_sales_call
  n_email_quote_confirm:::planned
  n_sales_call -- "order placed" --> n_email_order_confirm
  n_email_order_confirm -- "2 days after delivery" --> n_email_care
  n_email_care -- "30 days after delivery" --> n_email_checkin
  n_email_care:::planned
  n_email_checkin -- "next monthly send" --> n_note_monthly
  n_email_checkin:::planned
  n_note_monthly -- "6 months after the order" --> n_email_reorder
  n_note_monthly:::planned
  n_email_reorder -- "click on the button" --> n_reorder_page
  n_email_reorder:::planned
  n_reorder_page --> exit_node
  n_reorder_page:::planned
  exit_node(("Exit: handover, done or unsubscribed"))
  classDef planned stroke-dasharray: 5 5
  classDef deadend stroke-width:4px
```

Rounded boxes are entry points. Dashed boxes are not live yet.

## Content Chain, German

```mermaid
flowchart TD
  subgraph s1["Explore"]
    n_home_de(["Startseite<br/>site"])
  end
  subgraph s3["Decide"]
    n_quote_form_de(["Angebotsformular<br/>site"])
    n_email_quote_confirm_de["E-Mail: Anfrage erhalten<br/>email"]
    n_sales_call_de["Anruf nach dem Angebot<br/>phone"]
  end
  n_home_de -- "main button" --> n_quote_form_de
  n_quote_form_de -- "form sent" --> n_email_quote_confirm_de
  n_email_quote_confirm_de -- "quote sent by a person" --> n_sales_call_de
  n_email_quote_confirm_de:::planned
  n_sales_call_de --> exit_node
  exit_node(("Exit: handover, done or unsubscribed"))
  classDef planned stroke-dasharray: 5 5
  classDef deadend stroke-width:4px
```

## Content Matrix

Output of `chain_check.py --matrix` on the planned chain.

English:

| Stage | workshop-owner | school |
|---|---|---|
| Notice | ad-search, article-first-set, referral-card | referral-card |
| Explore | home, range-page, guide-landing, email-guide | home, school-page |
| Evaluate | email-pick, email-story, email-checklist | class-set-calculator |
| Decide | email-offer, quote-form, email-quote-confirm, sales-call | quote-form, email-quote-confirm, sales-call |
| Start | email-order-confirm, email-care | email-order-confirm, email-care |
| Use | email-checkin, note-monthly | email-checkin, note-monthly |
| Return | email-reorder, reorder-page | email-reorder, reorder-page |

German:

| Stage | all |
|---|---|
| Notice | GAP |
| Explore | home-de |
| Evaluate | GAP |
| Decide | quote-form-de, email-quote-confirm-de, sales-call-de |
| Start | GAP |
| Use | GAP |
| Return | GAP |

What the matrix shows that the script does not say in words: the school segment has only a
referral card at Notice, so schools arrive only if someone already knows the company. And in
German the journey ends at the sale.

## Form And Email Inventory

| Id | Item | Kind | Language | Trigger | Then what happens | Owner | Status |
|---|---|---|---|---|---|---|---|
| guide-landing | Guide download form | form | en | Visitor sends it | File by email. Observed | Marketing | live |
| quote-form | Quote request form | form | en | Visitor sends it | "Thank you" on the page, a notice to sales. No email to the visitor. Observed on the page, the notice reported by the owner | Sales | live |
| quote-form-de | Quote request form | form | de | Visitor sends it | Same as English. The reply comes in English. Reported by the owner | Sales | live |
| email-guide | Here is your guide | transactional | en | Guide form sent | Nothing follows | Marketing | live |
| email-order-confirm | Order confirmed | transactional | en | Order placed | Nothing follows | Operations | live |
| (billing tool) | Invoice | transactional | en | Order placed | Also sent in English to German buyers | Finance | live |

## Gap List

| # | Gap | Kind | Stage | Language | Fix | Size |
|---|---|---|---|---|---|---|
| 1 | Quote form ends without a confirmation or a next step | dead end after intent | Decide | en, de | Thank-you page text with one next step, confirmation email | small |
| 2 | German requests are answered in English | mixed language | Decide | de | Decide who answers in German, or take the German form down until someone can | decision |
| 3 | Guide download is followed by silence | dead end after intent | Explore | en | Opening sequence of four emails for people who ticked the box | medium |
| 4 | Nothing after the order confirmation | empty stage | Start, Use, Return | en | Care guide, check-in, reorder reminder and page | medium |
| 5 | Schools have no entry content | empty stage | Notice | en | One article for workshop teachers | medium |
| 6 | Calculator ends without a hand-over | dead end | Evaluate | en | Result page with a quote button that carries the result | small |
| 7 | German has no Notice, Evaluate, Start, Use or Return content | empty stage | several | de | After gap 2 is decided: translate the repaired chain as a whole | large |
| 8 | Invoices to German buyers are in English | mixed language | Start | de | Billing tool language setting | small |

## 90-Day Build Order

### Days 1 To 30: Repair

| # | Build | Closes gap | Owner | Size | Measure | Done when |
|---|---|---|---|---|---|---|
| 1 | Quote thank-you page with what happens next and one preparation link | 1 | Marketing | small | Fewer "did you get my request" messages | Live in en, walked |
| 2 | Quote confirmation email | 1 | Sales | small | Time to first reply | Sent on a test request |
| 3 | Decision on German replies | 2 | Owner | decision | | Written down |
| 4 | Calculator result page with a quote button | 6 | Marketing | small | Calculator to quote rate | Live, walked |
| 5 | Billing language setting | 8 | Finance | small | | German test invoice checked |

### Days 31 To 60: Connect

| # | Build | Closes gap | Owner | Size | Measure | Done when |
|---|---|---|---|---|---|---|
| 6 | Opening sequence: three questions, a story, a checklist, the offer | 3 | Marketing | medium | Quote requests from guide readers | Drafts approved, exits tested, switched on by the owner |
| 7 | Care guide email, 2 days after delivery | 4 | Operations | small | Support questions in week 1 | Live |
| 8 | Check-in email, 30 days after delivery, replies read by sales | 4 | Sales | small | Replies | Live |

### Days 61 To 90: Extend

| # | Build | Closes gap | Owner | Size | Measure | Done when |
|---|---|---|---|---|---|---|
| 9 | Wear parts reminder and reorder page | 4 | Sales | medium | Repeat orders | Live |
| 10 | Monthly workshop note, first three issues written | 4 | Marketing | medium | Clicks, unsubscribes | First issue sent |
| 11 | Article for workshop teachers | 5 | Marketing | medium | Visits to the school page | Published |
| 12 | German: translate the repaired chain as one package, with a native reviewer | 7 | Marketing | large | | Plan and reviewer agreed. Build falls in the next 90 days |

## Open Questions And Assumptions

- Who answers German requests, and in what hours. Until decided, item 12 does not start.
- The six-month wear interval comes from the owner. It was not checked against order data.
- The notice to sales after a quote request was reported, not observed.
- No response time is stated in any confirmation until sales confirms what they keep in practice.

## The Check On The Planned Chain

```
python3 scripts/chain_check.py assets/content-chain-example.csv \
    --stages "Notice,Explore,Evaluate,Decide,Start,Use,Return"
```

Result: 26 assets, 2 languages, 0 errors, 0 warnings, 5 gaps, all in German. By status: live 14,
build 2, draft 5, missing 5. The five German gaps are gap 7 above and are left for the next
90 days on purpose.
