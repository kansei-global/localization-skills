# RTL Email Reference

Applies to Hebrew, Arabic, Persian, Urdu and other right-to-left languages. Mail clients are older and stricter than browsers. Assume less support, repeat important attributes, and test in real clients.

## Markup Rules

| Where | What to set | Why |
|---|---|---|
| `<html>` | `lang="he" dir="rtl"` | Correct base direction where the client keeps the tag |
| Outer wrapper table | `dir="rtl"` and `lang` | Several clients drop `<html>` and `<body>` attributes and keep the table |
| Inner container table | `dir="rtl"` | Column order of multi-column rows follows the table direction |
| Every text cell | `align="right"` and `style="text-align:right"` | Some clients read the attribute, some the style |
| Paragraphs inside cells | Inherit. Add `dir="rtl"` on the `<p>` only if a client test shows a problem | Keeps the template small |
| Centered content | `align="center"` stays the same in both directions | Nothing to mirror |

In the template, write these as placeholders (`[[dir]]`, `[[align]]`, `[[align_end]]`) so one file serves all languages.

## What To Mirror

- Text alignment and the side of any one-sided padding or border.
- Column order in two-column rows (image beside text). With `dir="rtl"` on the table the first cell is on the right. Check that this is what you want.
- Bullets and numbers of lists: they move to the right side. Set padding on both sides (`padding:0 20px`) so the list is indented in either direction.
- Arrows and chevrons that mean "next" or "back". A "next" arrow points left in RTL.
- Icons with a direction (a pointing hand, a send icon). Icons with no direction (a clock, a lock) stay.

## What Not To Mirror

- Logos and brand marks.
- Photos, unless the composition leads the eye toward text that moved.
- Media controls and progress of time-based media.
- Digits. Numbers read left to right inside RTL text. Which digit shapes to use in Arabic (Western 0-9 or Arabic-Indic) is a market decision for the owner and the native reader.
- Phone numbers, order numbers, codes, URLs and email addresses. Keep them left to right.

## Mixed-Direction Lines

A line that mixes scripts is reordered by the bidirectional algorithm. Three cases cause most defects:

1. A Latin word or number at the end of an RTL sentence followed by punctuation. The period can jump to the wrong side. Fix: wrap the Latin run in `<span dir="ltr">...</span>`. The punctuation stays outside the span.
2. A Latin run that contains spaces, digits or symbols (`TorqueSet 40`, `v2.1 (beta)`, `+1 555 0100`). Parts of it can change order. Fix: the same span around the whole run.
3. A merge field whose value may be in either script (a person's name, a company name). You do not know the direction at build time. Options, in order of preference: place the field at the end of a short line or on its own line; wrap it in `<span dir="auto">` or `<bdi>` and test, since support in mail clients varies; or avoid the field in that sentence.

Rules of thumb:

- Do not use invisible direction control characters in email strings if a span can do the job. They survive copy and paste badly and translators cannot see them.
- An RTL prefix attached to a Latin word (Hebrew "ב-Northwind", "ל-Northwind") is normal usage. Keep the hyphen and wrap only the Latin word.
- Parentheses and quotes around a Latin run belong outside the span.
- Subjects and preheaders cannot contain markup. Write them so that a Latin token is not the first or last thing in the line, or accept the client's rendering after a real test.

## Client Behavior To Test For

Client behavior changes over time. Treat this as a list of things to check, not as a statement about any current version:

- Web clients that strip `<html>`, `<head>` and `<body>` and keep only table markup.
- Desktop clients that use a word-processor rendering engine: weak support for modern CSS, `direction` in styles ignored in places, list bullets misplaced in RTL.
- Mobile clients that auto-scale text or reflow tables and lose alignment.
- Clients whose own interface language is LTR, showing an RTL email: check the preview line in the inbox list as well as the opened email.
- Dark mode: logos and icons on forced dark backgrounds, in both directions.
- Forwarding and replying: the quoted email often loses direction. This cannot be fully prevented. Keep attributes on tables so more survives.

Minimum test set for an RTL language: one webmail client, one desktop client with a word-processor engine, one phone client on each major mobile platform.

## Plain-Text Part

Plain text has no direction markup. The client decides paragraph direction, often from the first strong character of each line.

- Start each line with a word in the RTL language where you can, not with a Latin token or a URL.
- Put each URL on its own line.
- Keep lines short. Long mixed lines are the ones that scramble.

## Quick Defect Table

| Symptom | Usual cause | Fix |
|---|---|---|
| Whole email left-aligned | `dir` only on `<body>` | Add `dir` to tables, `align` and `text-align` to cells |
| Period or colon at the wrong end of a line | Latin run at the line end | `<span dir="ltr">` around the Latin run |
| Product name with a number shows the number first | Unwrapped Latin run with digits | Same span around the whole name |
| Bullets on the left, text on the right | List direction not inherited | `dir` on the `<ul>`, padding on both sides |
| Columns in the wrong order | Table direction not set, or set when it should not be | Set or remove `dir` on that table deliberately |
| Text shows boxes | Font has no glyphs for the script | Fix the font stack for that language |
| Arrow points the wrong way | Icon not mirrored | Per-direction icon or a neutral icon |
