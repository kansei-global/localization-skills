# Writing Rules An Agent Will Follow

An agent reads the handbook at the start of a session with no memory of why anything was written.
A rule is followed when it is clear what it covers, why it exists and what to do instead. Most
rules that get broken were written as slogans.

## The Shape Of A Rule

```
YYYY-MM-DD  [Do or never do X] [in scope Y]. Instead: [Z].
Reason: [the cost of getting it wrong].
Source: "[the owner's words]" or [the incident].
```

Five properties make the difference:

| Property | Weak | Strong |
|---|---|---|
| Concrete | "Be careful with the legal pages" | "Do not edit the text of `/privacy/` or `/terms/`. Layout changes are fine" |
| Scoped | "Never send emails" | "Never send email to real contacts. Emails to the owner's test address are fine" |
| Has a reason | "Do not edit the server" | "Do not edit files on the server: the next deploy overwrites them and nobody sees the change" |
| Has an alternative | "Do not delete test records" | "Do not delete test records. List them in the open items file and leave them" |
| Checkable | "Keep text tidy" | "No dash characters other than the hyphen. Check: the search for them in the diff returns 0" |

## Why The Reason Matters

A rule covers the cases its author thought of. The reason covers the rest. An agent that knows
"the footer links are legally required" will also leave them alone when asked to "simplify the
footer", and will ask. An agent that only knows "do not touch the footer" will either refuse a
harmless spacing fix or decide the rule does not apply.

Give the real reason even when it is mundane: "the owner dislikes it" is a valid reason and tells
the agent that the rule is a preference, not a safety limit.

## Quote The Owner

When the owner decides something, copy their sentence. Then, if needed, add one line of your own
that states the rule it implies.

```
2026-03-14  A visitor who starts in English never receives Arabic text, in any form or email.
Reason: a mixed-language message looks like a mistake and loses trust.
Source: "English site means English everything. No exceptions."
```

The quote keeps the strength of the instruction ("no exceptions") that a summary flattens. It also
settles later arguments about what was meant.

If the owner corrects the agent, record the correction as a rule in the same session. The test of
a good handbook is that no correction is needed twice.

## Positive Rules Beat Lists Of Prohibitions

Tell the agent what to do. "Change the repository and deploy" is easier to follow than "do not use
the file manager, do not use remote shell edits, do not use the hosting panel editor". Keep
"never" for the short list of actions that are costly or cannot be undone.

## Separate Three Kinds Of Rule

Put them under different headings, because the agent should treat them differently.

| Kind | Meaning | Agent behavior when it seems wrong for the case |
|---|---|---|
| Hard limit | Safety, legal, money, data, things that cannot be undone | Stop and ask. Never work around it |
| Standing decision | The owner chose this | Follow it. Raise the concern in the report |
| Default | A sensible starting point | Deviate with a stated reason |

A handbook where everything is written as a hard limit teaches the agent that limits are
negotiable.

## State The Autonomy Level

Agents fail in two directions: stopping for approval on every small step, or acting on something
public without asking. Write down where the line is, in the owner's words. A usable default:

- **Do without asking:** reversible changes inside the repository, local tests, read-only checks
  of live systems, drafts.
- **Do, then report:** deploys of requested changes, fixes for defects found while testing the
  requested change.
- **Ask first:** anything public beyond the requested change, anything that sends messages to
  real people, anything that costs money, anything that deletes data, anything a rule protects.

Building something in a paused or draft state and asking for one approval at the end is a good
pattern for the third group.

## Keep The Number Of Rules Low

Every rule competes with every other rule for attention. Before adding one, ask:

- Did this go wrong, or is it likely to and costly if it does? If neither, leave it out.
- Is it already covered by an existing rule's reason? Then extend that rule.
- Can a check enforce it instead? A script that fails the build is followed every time. Then the
  handbook only needs to say "run the check".

Prefer a check over a rule, a runbook step over a general rule, and a rule over a hope.

## Put The Rule Where It Will Be Read

- Rules that apply to every task: the decisions file, and the top five in the start file.
- Rules that apply to one task: inside that runbook, at the step where they matter.
- Rules about one file: also as a comment at the top of that file, where the editor will see it.

A rule about deploys that sits in a general list is read at the start of the session and forgotten
by the time of the deploy. The same rule as step 3 of the deploy runbook is read at the right
moment.

## Write Runbook Steps The Same Way

- One action per step. Exact command, in a code block.
- After each command that can fail, the output that means success.
- A stop instruction: "If this does not show X, stop and report."
- The way back.
- No step that says "make sure that" without saying how.

## Examples

Weak:

> Be careful when deploying. Always test first. Do not break the forms.

Strong:

> 2026-02-03  After every deploy, request each changed address with a no-cache header and confirm
> a string that only the new version has. Reason: the cache once served the old page for a day
> after a deploy that was reported as done. Source: incident on 2026-02-02.

Weak:

> Do not spam people.

Strong:

> 2026-04-11  The article mailer stays switched off. Reason: the audience and the sender address
> are not decided. Source: "Do not turn it on until I tell you who gets it." Turning it on needs a
> new request from the owner.

## Review Questions For A Finished Rules File

1. Could a new agent tell, for each rule, exactly which actions it forbids or requires?
2. Does each rule say what to do instead?
3. Is every reason the real one?
4. Are hard limits few and clearly separate?
5. Is any rule better enforced by a check?
6. Is any rule a duplicate, or in conflict with another?
