# Worked Example: Acme Health

Acme Health is an invented clinic-booking service at example.com. Its site was translated from English to German. The translation was reviewed by a native reader and corrected directly in the files. Before the next update, the translator asks for a translation memory.

## Input

```
kit/en/home_en_US.html      kit/de/home_de_DE.html
kit/en/faq_en_US.html       kit/de/faq_de_DE.html
kit/en/prices_en_US.html    (no German file yet)
```

One unit in `home_en_US.html`:

```html
<div data-l10n-id="hero.body">Book a visit in two minutes. Dr. Lee and the team at
<b>Acme Health</b> answer within 1 working day.</div>
```

and in `home_de_DE.html`:

```html
<div data-l10n-id="hero.body">Buchen Sie einen Termin in zwei Minuten. Dr. Lee und das Team von
<b>Acme Health</b> antworten innerhalb von 1 Werktag.</div>
```

## Command

```
python3 scripts/build_tmx.py --source kit/en --target kit/de \
    --src-lang en-US --tgt-lang de-DE \
    --src-suffix _en_US --tgt-suffix _de_DE \
    --out acme_en-US_de-DE_2027-03.tmx --report tmx-report.tsv
```

## What Happens To The Unit

Both sides split into two sentences. `Dr.` does not end a sentence. Counts are equal, so three translation units are written:

| tuid | Source | Target |
|---|---|---|
| `hero.body#1` | Book a visit in two minutes. | Buchen Sie einen Termin in zwei Minuten. |
| `hero.body#2` | Dr. Lee and the team at [b]Acme Health[/b] answer within 1 working day. | Dr. Lee und das Team von [b]Acme Health[/b] antworten innerhalb von 1 Werktag. |
| `hero.body#all` | both sentences | both sentences |

The `<b>` pair becomes `bpt` and `ept` with `i="1"` on both sides.

## The Report

```
issue                                   document      unit
no-target-file                          prices.html
unequal-sentences 3/2, unit kept whole  faq.html      faq.a4
conflict (2 targets)                    home.html     nav.book#1
conflict (2 targets)                    faq.html      faq.cta#1
target-equals-source                    home.html     footer.brand
```

Decisions:

- `prices.html`: not translated yet. Expected.
- `faq.a4`: the translator merged two short English sentences into one German sentence. Correct German. The unit stays whole.
- "Book now" is "Termin buchen" in the navigation and "Jetzt buchen" in the FAQ button. The reviewer decides both should read "Termin buchen". The FAQ file is fixed and the TMX regenerated. The conflict is gone.
- `footer.brand`: the company name. Identical on purpose.

## Spot Check

A German-reading colleague opens the TMX and reads ten units picked at random. All ten are true pairs.

## Handover

The note states: 2 file pairs, 61 units, 97 translation units, 1 unit kept whole, 0 open conflicts, content approved by a native reviewer, and one wording change since the last delivery ("Jetzt buchen" is now "Termin buchen" everywhere), with the request that this file wins over older memory entries.
