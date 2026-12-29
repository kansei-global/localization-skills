# Tracking And Consent

Last reviewed: [YYYY-MM-DD]

What the site measures, under which consent, and how the site is watched.

## Rules

- [Which measurement tools are allowed on the site, and which are not.]
- [What happens before consent and after consent.]
- [No name, email, phone number or message text is ever sent in an event.]

## Tools

| Tool | Purpose | Loaded on | Consent category | Property or container name |
|---|---|---|---|---|
| [analytics tool] | [page and event measurement] | [all pages] | [analytics] | [name, not a secret] |

## Consent

| Item | Value |
|---|---|
| Banner | [file or tool, where the text lives] |
| Default state | [denied until accepted / varies by region] |
| Categories | [necessary, analytics, marketing] |
| Where the choice is stored | [cookie or storage key name, lifetime] |
| How to change the choice | [link in the footer] |

## Parameters On Every Event

| Parameter | Meaning | Example |
|---|---|---|
| [site_lang] | [language of the page] | [en] |
| [page_area] | [section of the site] | [article] |

## Events

| Event | Fires when | Parameters | Counts as a conversion |
|---|---|---|---|
| [cta_click] | [a button that opens a form] | [label] | no |
| [form_step] | [a step of a multi-step form is shown] | [step number, step name] | no |
| [lead_sent] | [the server confirmed the request was stored] | [form name] | yes |
| [send_failed] | [the request did not go through] | [form name] | no |

## Campaign Values

[Which campaign parameters are read from the address, where they are kept during the visit, and
which forms pass them on.]

## Monitoring

| Check | How often | What it requests | Alert goes to |
|---|---|---|---|
| [Key pages answer with expected text] | [daily] | [list or script name] | [channel or person] |
| [Form endpoints refuse an empty request] | [daily] | [script name] | [channel or person] |

## What Needs The Owner

[Settings only the owner can change in the tools' own consoles, such as registering custom
dimensions or marking an event as a conversion.]
