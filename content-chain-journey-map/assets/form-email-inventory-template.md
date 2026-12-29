# Form And Email Inventory: [Company]

Date: [YYYY-MM-DD]. List every form and every email the company sends to leads and buyers,
including those sent by billing, booking and support tools.

## Forms

| Id | Form | Address | Language | Fields | Consent box | Sends data to | Confirmation on page | Confirmation by email | Then what happens | Owner | Walked on |
|---|---|---|---|---|---|---|---|---|---|---|---|
| [quote-form] | [Quote request] | [/quote/] | [en] | [name, email, company, need] | [separate, optional] | [name of the system, no addresses or keys] | [yes: says what happens next] | [no] | [a task for sales] | [name or role] | [YYYY-MM-DD or "not walked"] |

## Emails

| Id | Email | Kind | Language | Trigger | Sent by | To whom | Single action in it | Next in chain | Owner | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| [email-quote-confirm] | [We have your request] | [transactional] | [en] | [quote form sent] | [name of the system] | [everyone who sends the form] | [read the preparation note] | [sales-call] | [name or role] | [missing] |
| [email-pick] | [Three questions before buying] | [marketing] | [en] | [5 days after the guide email] | [email tool] | [consent only] | [read the piece] | [email-story] | [name or role] | [draft] |

Kind is transactional or marketing. A marketing email goes only to people who agreed to it.

## Other Messages To The Same Person

| Message | System | When | Language | Could it collide with a marketing email |
|---|---|---|---|---|
| [Invoice] | [billing tool] | [on order] | [en] | [no] |
| [Delivery notice] | [shipping tool] | [on dispatch] | [en only, also for German buyers] | [language mismatch] |

## Findings From The Inventory

- [Forms with no confirmation]
- [Emails with no owner]
- [Emails in a language other than the form's]
- [Emails nobody knew were still sending]
