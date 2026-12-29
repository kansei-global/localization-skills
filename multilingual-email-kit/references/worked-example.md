# Worked Example: Northwind Tools

Northwind Tools is an invented company that sells cordless tools online from example.com. It sends two emails and wants them in English (source), German and Hebrew. The files are in `assets/sample/`.

## The Index

`emails.json` lists two emails:

| id | type | trigger | delay |
|---|---|---|---|
| `order-confirmation` | transactional | order paid | immediately |
| `setup-tips` | nurture | order delivered | 3 days |

It also holds:

- `do_not_translate`: `Northwind Tools`, `TorqueSet 40` (a product name with a space and a number, a typical bidirectional risk).
- `links`: `account`, `guide`, `preferences`, each with `{lang_path}` in the URL.
- `plain_text_footer`: the footer fragment appended to every plain-text part.

## One Layout, Two Bodies

`layout.html` has no words in it. Direction and alignment are placeholders:

```html
<table role="presentation" lang="[[lang]]" dir="[[dir]]" ...>
<td align="[[align]]" style="...text-align:[[align]];font-family:[[font_stack]];...">
```

`bodies/order-confirmation.html` is five paragraphs of keys. The order line is one key, so each language controls its own word order:

- English: `Order {{order_number}}: <b>TorqueSet 40</b>, delivery by {{delivery_date}}.`
- German: `Bestellung {{order_number}}: <b>TorqueSet 40</b>, Lieferung bis {{delivery_date}}.`
- Hebrew: the same fields and the same `<b>` tag, in Hebrew word order.

## Language Files

Each file sets its own `_meta`. Hebrew has `"dir": "rtl"` and `"lang_path": "he/"`, so its account link becomes `https://example.com/he/account`.

Decisions recorded for this example:

- German uses formal address throughout.
- The Hebrew greeting is a form that does not change with the gender of the name.
- The Hebrew subject puts the order number at the end after a colon, so a Latin token does not open the line.

## Build

```
python3 scripts/build_emails.py --project assets/sample --out /tmp/email-preview --strict
```

Result: 12 files (2 emails x 3 languages x HTML and text), `index.html`, `email-index.csv`, 0 warnings.

In the Hebrew HTML the script wrapped the tokens for direction:

```html
<b><span dir="ltr">TorqueSet 40</span></b>
```

and set `dir="rtl"`, `align="right"` and `text-align:right` from `_meta`.

## What The Checks Catch

Two deliberate faults in the Hebrew file, one at a time:

| Fault | Warning |
|---|---|
| `tip_2` left empty | `he/setup-tips: key "tip_2" is missing, source text used` |
| `order_line` without the merge fields and the `<b>` tag | `merge fields of "order_line" differ from the source` and `inline tags of "order_line" differ from the source` |

With `--strict` both give exit code 1.

## What Still Needs People

- A German and a Hebrew reader approve the wording from `index.html`.
- Someone sends the Hebrew emails to real inboxes with a Hebrew name and a Latin name in `{{first_name}}`.
- The owner confirms that `https://example.com/he/email-preferences` exists in Hebrew.
