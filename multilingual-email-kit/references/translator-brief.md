# Translator Brief Template

Copy, fill the brackets, and send with the source JSON file. The same text works as the instruction for an AI first draft. A native reader still approves the result.

---

## Brief

**Project:** [company] emails, [source language] to [target language and region]

**What you receive:** `strings/[source].json`. Return `strings/[target].json` with the same structure and the same keys.

**Who reads these emails:** [buyers after a purchase / trial users / business contacts ...]

**Tone:** [formal or informal address, one choice for all emails]. [Two or three tone words.] Short sentences.

### What Is Text And What Is Not

Translate only the values (the right side). Never change:

- Keys (the left side), including `_meta`, `shared` and email ids.
- Merge fields: anything in `{{ }}` [or the syntax of your tool]. They are replaced with real data when the email is sent. You may move a field inside its sentence. You may not delete, rename or translate it.
- Placeholders in `[[ ]]`.
- HTML tags such as `<b>`, `<a href="...">`, `<br>`. Keep each tag, and place it around the words that match the source meaning.
- These names, which stay exactly as written: [do-not-translate list].

### Fields In Use

| Field | What it holds | Example value |
|---|---|---|
| `{{first_name}}` | Given name as the person typed it, any script | Dana, دانة, Jürgen |
| `{{order_number}}` | Letters and digits | NW-20418 |
| `{{delivery_date}}` | Date formatted by the system for the language | 12.03.2027 |

### Email-Specific Guidance

- **Subject** (`subject`): at most [60] characters. Say what the email is about. Rewrite freely to sound natural. No all caps, no exclamation marks, [other house rules].
- **Preheader** (`preheader`): at most [110] characters. It continues the subject and does not repeat it.
- **Greeting with a name:** if your language changes the greeting or the name by gender or grammatical case, choose a form that works for any name without changing it, and tell us.
- **Buttons and links** (`cta` keys): short, an action, [2 to 4] words.
- **Sentences with a field:** write the sentence so it is correct for any value, including numbers 1, 2 and many.
- If a sentence cannot work in your language with the field where it is, tell us instead of forcing it.

### `_meta`

Set `lang` to [code], `dir` to `ltr` or `rtl`. Leave `lang_path`, `links` and `font_stack` to us.

### Glossary

| Source term | Target term | Note |
|---|---|---|
| [term] | [term] | [context] |

### Return

One JSON file, valid, UTF-8, plus a short list of anything you were unsure about, by key (for example `setup-tips.tip_2`).

---

## After The Translation Comes Back

1. Save as `strings/<lang>.json` and run the build with `--strict`.
2. Fix structural warnings with the translator, not by yourself, when the fix changes wording.
3. Send the preview index to the native reader for the reading round.
