# Worked Example: Acme Health

Acme Health is a fictional clinic group with a marketing site at `www.example.com`. The site is
built with a static site generator, has English and Arabic versions, a booking request form and a
monthly article. Everything here is invented to show tone and level of detail. Three files are
shown: the start file, part of the decisions file and one runbook.

## `00-START-HERE.md`

```markdown
# Acme Health Website: Start Here

Last reviewed: 2026-05-04

Read this file first, every session. Then read `01-decisions-and-rules.md` and
`06-open-items.md`. Where this handbook and anything else disagree, this handbook wins. Where the
handbook and the live system disagree, stop and tell the owner.

## What This Site Is

The public site of Acme Health, a group of four clinics. Its job is to let a patient find a
clinic and send a booking request. Dana (marketing lead) owns the site and decides content.
Legal text is decided by the compliance officer.

## What Is In This Folder

| File | What it holds | Read when |
|---|---|---|
| `00-START-HERE.md` | This index | Every session |
| `01-decisions-and-rules.md` | Decisions and rules | Every session |
| `02-site.md` | Pages, build, languages | Before editing the site |
| `03-servers-and-automations.md` | Hosting, booking function, secret names | Before touching anything outside the repository |
| `04-tracking-and-consent.md` | Analytics, consent, events | Before changing a tag, event or form |
| `05-plans.md` | Agreed plans | When asked what is next |
| `06-open-items.md` | Waiting, unverified, leftovers | Every session |
| `07-runbooks.md` | Step lists | Before a routine task |
| `session-log-2026-05.md` | This month's sessions | When a past decision is unclear |

## Where Everything Lives

| What | Where | Branch | State on 2026-05-04 |
|---|---|---|---|
| Website source | repository `acme-health-site` | `main`, deploys by itself | `7c2e1af` |
| Live site | https://www.example.com | production | `7c2e1af` |
| Booking function | same repository, `functions/booking/` | `main` | version 14 |

## The Five Things Most Likely To Go Wrong

1. Never edit files on the host. Change the repository and push. The next deploy overwrites
   anything edited there.
2. A booking request is health-related personal data. Never copy one into a file, a log or a chat.
3. After any English text change run `npm run i18n:export`. Arabic pages that miss a string show
   English in the middle of an RTL page.
4. The CDN keeps pages for an hour. Purge after deploy, then verify.
5. Never change the text of `/privacy/` or `/terms/`. Only the compliance officer changes it.

## Session Habits

1. Read before acting: this file, `01`, `06`.
2. Record every decision Dana makes, in her words, with the date, in `01`.
3. Change the repository, never the server.
4. Verify after every deploy, on the live site.
5. Report what was not verified.
6. Before ending: update `06`, add a session log entry, update "State on" above.
```

## `01-decisions-and-rules.md` (Excerpt)

```markdown
## Owner Decisions In Force

- 2026-03-02 Doctors are listed by clinic, not by specialty. Reason: patients choose by location
  first. Source: "People look for the clinic near them. Put the doctors under each clinic."
- 2026-03-18 No prices anywhere on the site. Reason: prices differ by insurer and a wrong number
  becomes a complaint. Source: "No prices. Not even 'from'."

## Language And Market Rules

- 2026-04-07 A visitor on the Arabic site gets every form, message and email in Arabic. Reason: a
  mixed-language reply looks careless. Source: "If they wrote to us in Arabic we answer in Arabic.
  Always."
- 2026-04-07 Arabic wording is reviewed by Samir before it is published. The agent may draft.
  Reason: medical terms need a native professional. Source: "Nothing in Arabic goes live before
  Samir reads it."

## Never Without A New Request From The Owner

- 2026-03-02 Delete or edit a booking request in the scheduling system. Reason: clinical record.
  Source: "Do not touch bookings. Ever."
- 2026-04-20 Send the monthly article by email. Reason: the list is managed by the clinics.
  Source: "Publishing is fine. Mailing it is my call each time."

## Lessons From Incidents

- 2026-04-15 A fixed phone number was edited on the host and reverted by the next deploy. Rule:
  repository only. If the host must be edited in an emergency, copy the change to the repository
  in the same session.

## Replaced Decisions

- 2026-03-02 ~~The booking form asks for a date of birth.~~ Replaced on 2026-04-22 by: the form
  asks only for name, phone and preferred clinic. Source: "Ask for less. The clinic will call."
```

Note what the excerpt does: every line is dated, the owner is quoted, each "never" names its
scope, and the replaced decision is kept so that nobody reintroduces the date-of-birth field.

## `07-runbooks.md` (One Runbook)

````markdown
## Publish An Article

Use for the monthly article. English first. Arabic follows after review.

1. Add the article at `content/articles/YYYY-MM-slug.md` with title, date, summary and one image
   in `static/img/articles/`.
2. Run the checks:
   ```
   npm run check
   ```
   Success looks like: `0 errors`. If not, stop and fix.
3. Preview:
   ```
   npm run dev
   ```
   Open `http://localhost:3000/articles/` and the article page at 1366, 390 and 320 wide. The
   article must appear first in the list.
4. Commit and push `main`. Wait for the pipeline to show success for the new commit.
5. Purge the CDN for `/articles/*` by the hosting panel's purge action.
6. Verify live: the article address returns 200, the listing shows it, `sitemap.xml` and
   `feed.xml` contain its address.
7. Do not send any email about the article. That needs a request from Dana each time.
8. Arabic: add a line to `06-open-items.md` that the Arabic version waits for Samir's review.

Go back: revert the commit, push, purge, verify that the article address returns 404 and the
listing no longer shows it.
````

## What The Open Items File Looked Like That Day

```markdown
## Waiting For The Owner
| 1 | Should the clinic pages show opening hours for public holidays | 2026-04-28 | Clinic page update |

## Built But Not Verified
| Booking form, Arabic | Empty submit and wrong phone format, with the request intercepted | A real submit from the live Arabic page, and the Arabic confirmation email | 2026-04-22 |

## Test Records Left In Live Systems
| Scheduling system | "ZZ Test Booking" | 2026-04-22 | Dana says |
```

The second table is the one that prevents a false "the Arabic form works" in a later session.
