# Test Routine

Run this for every language before the first send, and again after any change to the layout. After a change to strings only, run steps 1, 2, 4 and 7 for the affected emails.

## 1. Build Gate

```
python3 scripts/build_emails.py --project <project> --out <out> --strict
```

Exit code 0 and "0 warnings". If not, fix and rebuild. Do not continue with warnings open.

## 2. Preview Read

Open `<out>/index.html`.

- Every cell has a subject and a preheader in the right language.
- Open every email. Read it top to bottom, including the footer.
- RTL languages: text is right-aligned, lists indent from the right, Latin names and numbers read correctly, punctuation sits at the correct end.
- No placeholder text such as `[[MISSING ...]]` or `[[t:...]]` anywhere.

The preview shows merge fields as raw `{{...}}`. That is expected at this step.

## 3. Native Reader Sign-Off

The native reader for each language reads from the same index and reports by email id and key. Apply fixes in the string file, rebuild, and get a yes in writing. Record the date.

## 4. Real Inbox Test

For each language, send test emails from the sending tool with merge fields filled:

- Use at least two test contacts per language where names can be in two scripts (for an RTL language: one name in the RTL script, one in Latin letters).
- Use a long name and a long order number once, to see wrapping.
- Check in the minimum client set: one webmail client, one desktop client, one phone client per major platform. Add the clients your audience uses most if you have that data.
- Check the inbox list view: sender name, subject, preheader.
- Check dark mode once per layout.

## 5. Links

In each language, click every link in one real test email of every id:

- It opens the page in the same language, or the page recorded as the deliberate exception.
- Unsubscribe and preferences pages are in the same language and work.
- Tracking parameters, if used, are present and equal across languages.

## 6. Plain-Text Part

View the plain-text version in a client that can show it. Lines are readable, URLs are on their own lines, no leftover tags.

## 7. Automation Logic

- Create one test contact per language and trigger each automation. The contact receives the version in their language.
- Create one contact with an empty language field. They receive the fallback language you decided on.
- Change a contact's language mid-sequence and confirm the next email follows the new value, or record that it does not.

## 8. Deliverability Basics

Translation does not change authentication, but check once per sending domain that the usual sender authentication is in place and that the translated subject lines do not trip your tool's spam check. This skill does not cover deliverability in depth.

## Sign-Off Table

Copy into the project notes:

| Language | Build strict | Native reader (name, date) | Inbox test (clients) | Links | Plain text | Automation picks language | Live |
|---|---|---|---|---|---|---|---|
| en | | | | | | | |
| de | | | | | | | |
| he | | | | | | | |

A language is live only when every column of its row is filled.
