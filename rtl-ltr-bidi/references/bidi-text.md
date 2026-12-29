# Bidirectional Text In Practice

Read this before fixing any line where RTL and LTR text meet.

## Two Orders

Text is stored in logical order, the order it is typed and read aloud. The display engine
computes visual order with the Unicode Bidirectional Algorithm (UBA). You never reorder
characters yourself. You give the algorithm the right inputs: a base direction and isolation
boundaries.

## How The Algorithm Decides

1. Every character has a direction type.
   - Strong LTR: Latin, Greek, Cyrillic, CJK and most other letters.
   - Strong RTL: Hebrew, Arabic, Syriac, Thaana and related letters.
   - Weak: digits, plus and minus signs, currency symbols, percent.
   - Neutral: spaces, most punctuation, brackets, quotes.
2. The paragraph has a base direction. It comes from `dir` on the block, or from the first
   strong character when `dir="auto"` or plain text is used.
3. Strong characters form runs in their own direction. Runs are laid out along the base
   direction.
4. Neutral characters take the direction of their neighbors. Between two runs of the same
   direction they join that direction. Between runs of different directions, or at the edge of
   the paragraph, they take the base direction. This single rule explains most bugs.
5. Digits keep their internal left-to-right order. A number next to RTL letters stays inside
   the RTL run.
6. Brackets and other mirrored characters are drawn with the glyph that matches the run
   direction. Paired brackets are resolved together in current engines.

## Symptoms And Causes

| Symptom | Cause | Fix |
|---|---|---|
| Period, exclamation or question mark at the wrong end of a line | The block has the wrong base direction. The trailing neutral takes the base direction | Set `dir` on the block to match its language |
| Trailing punctuation jumps only when the sentence ends with an opposite-direction word | The neutral sits between an opposite-direction run and the paragraph edge and goes with the base direction, which is correct. If it looks wrong, the punctuation belongs to the embedded phrase | Wrap the phrase with its own punctuation in a `dir` span |
| "C++" shows as "++C", "(beta)" loses a bracket to the other side | Neutrals at the edge of an opposite-direction run | Wrap the term in `<bdi>` or a `dir="ltr"` span |
| A phone number "+1 555 0100" shows as "0100 555 1+" in RTL | Weak characters and spaces reordered as separate runs | Wrap in `<span dir="ltr">` |
| A range "10 - 20" shows as "20 - 10" | Two number runs ordered by RTL base direction | Wrap in `dir="ltr"`, or accept if the local reading is right to left. Ask a native reader |
| Two Latin words separated by an RTL word swap places | Correct behavior. The runs follow the base direction | Nothing to fix, unless they are one unit. Then wrap the whole unit |
| A user name in a list changes the order of the items after it | The inserted text has a strong direction that bleeds into neighbors | Isolate the inserted text with `<bdi>` |
| A path "/docs/مرحبا/file.txt" is scrambled | Mixed strong runs with neutral separators | Wrap in `dir="ltr"` and isolate |
| Percent or currency sign on the wrong side of a number | Formatting was concatenated by hand | Use locale number formatting. Isolate the result |
| A line in a text area aligns to the wrong side | No per-line direction | `dir="auto"` on the field |

## The Tools, In Order Of Preference

### 1. Base Direction On The Block

`dir="rtl"` or `dir="ltr"` on the element. Inherited by children. Use `dir="auto"` when the
content language is unknown: the first strong character decides. `dir="auto"` works per element,
so for multi-paragraph user content put it on each paragraph, or use
`unicode-bidi: plaintext` on the container so each line decides for itself.

### 2. Isolation In Markup

Isolation means: order this piece on its own, and treat it as one neutral object in the
surrounding text.

```html
<!-- Unknown direction: let it decide for itself, isolated -->
<p>المستخدم <bdi>${userName}</bdi> أضاف 3 صور.</p>

<!-- Known direction, opposite to the paragraph -->
<p>للاتصال: <span dir="ltr">+1 555 0100</span></p>

<!-- Any inline element with a dir attribute is isolated -->
<p>הגרסה <span dir="ltr">2.4.1 (beta)</span> זמינה.</p>
```

- `<bdi>` is `dir="auto"` plus isolation. Use it for injected values.
- Any element with an explicit `dir` attribute is isolated in HTML.
- `<bdo dir="...">` overrides character order. Use it only to show reversed text on purpose.
- CSS equivalent: `unicode-bidi: isolate`. Prefer the attribute, since it survives without
  styles and in copied text.

### 3. Isolate Characters In Plain Text

Where markup is not possible (a `title` attribute, a notification payload, a plain text email,
a string passed to canvas), wrap with invisible characters:

| Character | Code point | Meaning |
|---|---|---|
| LRI | U+2066 | Start an isolated LTR run |
| RLI | U+2067 | Start an isolated RTL run |
| FSI | U+2068 | Start an isolated run, direction from first strong character |
| PDI | U+2069 | End the isolated run |

```js
const isolate = (s) => "\u2068" + s + "\u2069";
title = `${isolate(fileName)} - ${appName}`;
```

Message formatting libraries often add these around placeholders. Check before adding a second
layer. Strip them before comparing, searching or storing values.

### 4. Direction Marks

| Character | Code point | HTML | Effect |
|---|---|---|---|
| LRM | U+200E | `&lrm;` | An invisible strong LTR character |
| RLM | U+200F | `&rlm;` | An invisible strong RTL character |
| ALM | U+061C | | Arabic letter mark, for Arabic number contexts |

A mark gives a neutral character a strong neighbor. Example: an RTL sentence that ends with
"C++." shows the period on the wrong side of the Latin run. An RLM after "C++" pulls the
period back to the RTL side. Marks are a patch. They are invisible in editors, get lost in
copy and paste and translation tools, and confuse string comparison. Prefer markup. When you
must use them, write the escaped form and leave a comment.

### 5. Never

- `unicode-bidi: bidi-override` or `<bdo>` to fix order.
- Reversing strings in code.
- Moving punctuation inside a translation to the "other end" so it looks right in one context.
- Old embedding characters (LRE, RLE, PDF: U+202A to U+202C). They are not isolated and leak
  into the surrounding text. Use the isolate characters.

## Recurring Content Patterns

| Content inside RTL text | Treatment |
|---|---|
| Brand or product name in Latin | Usually fine mid-sentence. Wrap in `<bdi>` or `dir="ltr"` when it ends a sentence, contains spaces with digits, or contains symbols ("Acme Pro 2", "C#") |
| Numbers | Digits stay LTR. Use locale formatting. Wrap signed numbers, ranges, dimensions ("1920 x 1080"), versions and formulas in `dir="ltr"` |
| Percent | Position depends on locale. Let the formatter decide |
| Phone numbers | Always `dir="ltr"`. Also in `tel:` link text |
| Email addresses and URLs | Always `dir="ltr"`. Do not translate or reorder. In running text, wrap them |
| Dates and times | Format with the locale. Wrap numeric dates ("2025-03-14", "14:30") in `dir="ltr"` if separators reorder |
| Code, keys, file names, paths | `<code dir="ltr">` and isolate. File names from users: `<bdi>` |
| Hashtags and mentions | The symbol must stay attached to the word. Wrap the whole token in `<bdi>` |
| Lists joined by commas with mixed scripts | Isolate each item with `<bdi>` |
| Text in brackets at the end of a sentence | Give the bracketed text its own `dir` span if it is in the other direction |
| Quotation of the other language | A `<q>` or `<blockquote>` with `lang` and `dir` |

## Base Direction For User Content

- Display: `dir="auto"` on each paragraph, or `<bdi>` inline.
- Input: `dir="auto"` on `<input>` and `<textarea>` for free text. The browser also offers a
  keyboard shortcut to switch direction, so store the chosen direction with the content if it
  matters (the `dirname` form attribute submits it).
- First strong character is a heuristic. A sentence that starts with a Latin brand name but
  is otherwise Arabic will be detected as LTR. Where this matters, detect by the share of
  strong characters, or let the author set direction.
- Plain text blocks such as logs or chat: `white-space: pre-wrap; unicode-bidi: plaintext`.

## Strings With Placeholders

- Translators must receive whole sentences with named placeholders, never fragments. Bidi
  order cannot be fixed across concatenated fragments.
- Isolate every placeholder value at render time. Do it in the rendering helper, not in each
  string.
- When testing, substitute placeholders with both a Latin value and an RTL value, and place
  them at the start, middle and end of the sentence.

## Quick Decision Flow

1. Is the whole block in the wrong direction or aligned to the wrong side. Set `dir` on the
   block.
2. Is one inserted value causing the damage. Wrap it in `<bdi>`.
3. Is a known LTR item (phone, URL, version, code) scrambled. Wrap it in `dir="ltr"`.
4. Is markup impossible here. Use FSI and PDI, or as a last resort LRM or RLM.
5. Still wrong. Look at the stored string for stray direction characters and for
   concatenation. Then ask a native reader what the correct order is before changing more.
