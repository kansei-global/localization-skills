# Servers And Automations

Last reviewed: [YYYY-MM-DD]

A registry of everything outside the website repository that the site depends on.

**This file holds names, never values.** No keys, tokens, passwords, private addresses of
webhooks, or connection strings. For each secret write its name and where it is stored.

## Hosting And Domains

| Item | Provider | Account owner | Notes |
|---|---|---|---|
| Web hosting | [provider] | [who holds the login] | [plan, region] |
| DNS | [provider] | [who] | |
| CDN or cache | [provider] | [who] | [how to purge: see `07-runbooks.md`] |
| Email sending | [provider] | [who] | [sender domain] |

## Registry

One row per server, function, scheduled job, integration or automation.

| Name | What it does | Triggered by | Reads | Writes | Source | Live version | Previous version | Owner |
|---|---|---|---|---|---|---|---|---|
| [contact-intake] | [stores a contact request, notifies sales] | [contact form] | [form fields] | [sales system, email] | [repository and path] | [id, date] | [id] | [person] |
| [nightly-monitor] | [requests key pages, alerts on failure] | [schedule, daily] | [live site] | [alert channel] | [repository and path] | [id, date] | [id] | [person] |

## Secrets, By Name Only

| Secret name | Used by | Stored in | Who can rotate it | Last rotated |
|---|---|---|---|---|
| [SALES_API_TOKEN] | [contact-intake] | [the host's secret store] | [person] | [YYYY-MM-DD] |
| [MAIL_SENDER_KEY] | [contact-intake] | [the host's secret store] | [person] | [YYYY-MM-DD] |

## Switches

Features that exist and are off, or that can be turned off in an emergency.

| Switch | Where | State | Turn on only when |
|---|---|---|---|
| [NEWSLETTER_SENDER] | [setting name and place] | off | [the owner names the audience] |

## Rollback

| Part | How to go back | How to confirm |
|---|---|---|
| Website | [revert the commit and deploy, or redeploy the previous build] | [live check from `07-runbooks.md`] |
| [contact-intake] | [redeploy the previous version listed above] | [a refused empty request, see runbook] |

## Known Differences Between Copies

[Any place where two copies of the same code can drift, such as a laptop copy and the deployed
copy. Say which one is the truth and what must happen before deploying from the other.]
