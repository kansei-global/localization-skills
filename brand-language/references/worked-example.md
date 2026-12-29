# Worked Example: Acme Health

A fictional company. It runs a phone and video clinic service for people with long-term conditions, sold to employers. All details are invented.

## Evidence Collected

- Good: the founder's reply to an upset member, a plain onboarding email, the FAQ.
- Bad: a brochure written by an agency ("revolutionary care ecosystem"), a cheerful push notification sent after a service outage.
- Languages: English now, Spanish and German planned.

## Voice Attributes

| Name | We are | We are not | How it shows | Sample line |
|---|---|---|---|---|
| Plainspoken | We use the words a member would use at their kitchen table. | Not simplistic. Medical facts stay exact. | Common words, short sentences, medical terms explained once. | "Your nurse calls on Tuesday between 9 and 11. You do not need to prepare anything." |
| Steady | We sound the same on a good day and a bad one. | Not flat. We acknowledge feelings before facts. | No hype, no alarm. Calm verbs. | "The app was down for two hours this morning. It is back. No appointments were lost." |
| On your side | We start from what the member needs to do next. | Not chummy. We do not joke about health. | "You" before "we". Every message ends with one clear next step. | "If the new dose makes you dizzy, call us today. Do not wait for your next appointment." |
| Exact | We give times, amounts and names. | Not pedantic. We skip detail that does not change what the reader does. | Numbers with units. Named roles, not "our team". | "A pharmacist, not a chatbot, checks every prescription change." |

## Tone Matrix (Extract)

| Situation | Reader state | Formality | Warmth | Energy | Do | Do not |
|---|---|---|---|---|---|---|
| Employer sales page | Comparing vendors, wants evidence | 3 | 2 | 3 | Lead with the measured outcome and its source | Describe feelings |
| Member onboarding email | Unsure, slightly wary | 2 | 4 | 2 | Say exactly what happens next and when | List every feature |
| Service outage notice | Annoyed or worried | 3 | 3 | 1 | Say what happened, what was done, what prevents it | Use a cheerful opener |
| Appointment reminder | Busy | 2 | 3 | 2 | Time, person, how to reschedule | Add marketing |

## Vocabulary (Extract)

| Preferred | Instead of | Reason |
|---|---|---|
| member | patient, user | Chosen term for people in the program |
| nurse, pharmacist, doctor | care team, provider | Named roles build trust |
| use | utilize | Plain word |
| call us | reach out | Says what to do |

Banned, with replacement: "revolutionary" (say what changed), "world-class" (state the fact), "we are excited to announce" (state the news), "click here" (name the destination).

## Claims Policy (Extract)

- Never promised: that a member's condition will improve, that an employer's costs will fall by a stated amount, that a doctor is available within a stated time unless the contract says so.
- Health outcomes are reported only from the company's own program data, labeled "Acme Health program data, [year], [number] members", or from a published study with author and year.
- "A pharmacist checks every prescription change" is used because it is true of every case. If that process changes, the line is removed the same day.
- New claims are approved by the clinical lead before publication. Medical and regulatory wording goes to counsel.

## Languages

| Language | Address | Notes | Reviewer |
|---|---|---|---|
| Spanish (United States) | usted | Warmth through wording, not informality. Health topics favor respect | Open item: reviewer not yet named |
| German | Sie | One step more formal. "Steady" comes easily, "On your side" needs care not to sound patronizing | Open item |

## One Rewrite

Before: "We're thrilled to unveil our revolutionary new medication management feature that will transform how you manage your health."

After: "From Monday, a pharmacist reviews your full medication list every three months. If something should change, they call you."

Rule applied: Exact and Plainspoken. State what happens, who does it and when. Remove hype words.

## Lint Run

```
python3 scripts/voice_lint.py onboarding-email.md --rules style-rules.json
```

The first draft returned three errors: one banned phrase, one wrong spelling of the company name and one exclamation mark. After fixes the run returned 0 errors.
