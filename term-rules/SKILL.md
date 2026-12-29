---
name: term-rules
description: Maintains per-language terminology rules and applies them across a body of content safely. Covers preferred terms, forbidden words with the reason and the replacement, do-not-translate names, connotation problems a dictionary misses (a correct word that reads as aggressive, sexual, political or dated in the target culture), who decides, and how to roll a rule out across every file with inflected forms, attached prefixes and suffixes, case, scripts without spaces, review of every hit before replacing, and sync of the translation memory so the old wording does not return. Includes a standard-library scan and replace script that is dry-run first. Use when the user says "never use this word in Hebrew", "replace this term everywhere", "build a glossary", "forbidden words list", "the old term came back after the update", or "check our content against the term list".
license: MIT
---

# Term Rules

## What This Skill Produces

- A term rules file per language, readable by people (`term-rules.<lang>.md`) and by the script (`term-rules.<lang>.json`), with three kinds of entries: preferred terms, forbidden words, do-not-translate names. Every rule has a reason, a replacement and the name of who decided.
- A hit list for any rule across a body of content: every occurrence with file, line, surrounding text and a suggested replacement.
- A reviewed, applied change: only hits a person approved are replaced.
- A sync record: content files, source files, translation memory and the translator's own memory all carry the new wording.

The script `scripts/term_scan.py` finds and replaces. Deciding that a word is wrong for a market, and approving each replacement in context, is work for a person who reads the language natively.

## When To Use, And When Not

Use it when:

- The owner or a native reader says a word must not be used, or must always be used, in a language.
- Translations use two or three words for one concept.
- A term was changed once and came back in the next translation round.
- A brand, product or feature name is being translated or transliterated in some places and not others.
- A machine translation or AI drafting step needs a term list to follow.

Do not use it for:

- Tone and sentence style. That is a style guide. See the `brand-language` skill.
- One-off copy edits to a single page.
- Renaming things in code (variables, keys, ids). This skill works on human-readable content only.

## What To Ask Or Find First

1. Which language and region the rule is for. Rules are per language. A word forbidden in one language says nothing about another.
2. The exact word or phrase, and an example sentence where it is wrong.
3. Why it is wrong, in the words of the person who raised it.
4. What to use instead. Ask for the replacement in a full sentence, not as a bare word.
5. Who has the authority to decide for this language (see step 2).
6. Where all the content in that language lives: site files, emails, articles, app strings, documents, subtitles, ad copy, and the translation memory.
7. Who else produces text in this language: translators, agencies, an AI drafting step. Each one must receive the rule.
8. Whether the word is acceptable in some contexts (a technical sense, a quote, a legal term).

## Workflow

### 1. Write The Rule Down Before Touching Content

Add the rule to the rules file first. A change made in content with no rule behind it will be undone by the next person or tool.

Each rule records:

| Field | Content |
|---|---|
| `id` | Short stable name, for example `no-aggressive` |
| `type` | `forbidden` (never use) or `preferred` (use this, not the variants) |
| `reason` | One sentence a new translator can understand |
| `decided_by` | Name or role, and date |
| `forms` | Each form of the word as it appears, with the replacement for that form |
| `stem` | Optional: the shared part of the word, to catch forms you did not list |
| `exceptions` | Phrases in which the word is fine |

Start from `assets/term-rules-template.md` for the human-readable file and `assets/term-rules.sample.json` for the script's file. Read `references/rules-file-format.md` for every option.

### 2. Settle Who Decides

Terminology disputes are common and waste time when nobody owns the answer. Agree this once per language:

- The owner of the market (or of the brand) decides brand, product and positioning terms.
- A named native reviewer decides language questions: correctness, register, connotation.
- When they disagree, the owner decides, with the reviewer's objection recorded.
- A translator or an AI model proposes. It does not decide.
- Regulated terms (legal, medical, financial) follow the regulator's or the lawyer's wording.

Record open questions in the rules file instead of leaving them in chat threads.

### 3. Check For Connotation, Not Just Correctness

A dictionary-correct translation can still be the wrong word. Kinds of problems to ask a native reader about:

| Problem | Example pattern |
|---|---|
| Aggressive or military | A business metaphor from war or force ("crush the competition", "aggressive growth", "target") that is routine in the source language and jarring in the target |
| Sexual | A literal equivalent whose everyday sense is sexual, so marketing copy gets laughs |
| Political or historical | A neutral word in one language that names a regime, a movement or a trauma in another ("leader", "final", some colors and symbols) |
| Religious | Words tied to worship or blessing used casually |
| Dated or bureaucratic | The textbook term nobody under sixty uses, or the term that sounds like a government form |
| Childish or slangy | The colloquial term in copy for professionals |
| False friend | Looks like the source word and means something else |
| Borrowed word versus native word | The market uses the English loan word and the "pure" native term sounds forced, or the reverse |
| Regional | Fine in one country, rude or odd in another that shares the language |
| Gender and inclusion | A form of address that excludes part of the audience, where the language marks gender |

How to find them:

1. Give a native reader the twenty to forty most visible terms (headline words, service names, calls to action) in sentences, and ask: "Would you say this? What does it make you think of?" Do not ask "Is this correct?".
2. Ask for a second native opinion on anything flagged. Connotation varies by age and region.
3. Do not rely on an AI model alone for this. A model can list candidates for a native reader to judge. It cannot stand in for one.

Read `references/connotation-review.md` for the review script and a form to send the reader.

### 4. List The Forms

A rule on one dictionary form misses most occurrences in many languages. Before scanning, list how the word actually appears:

- Inflection: plural, case endings, gender, tense, construct or possessive forms.
- Attached particles: in Hebrew and Arabic, one-letter prepositions, the article and conjunctions attach to the front of the word. In Turkish, Finnish and Hungarian, endings stack at the back.
- Compounds: in German, Dutch and the Nordic languages the word appears inside longer words.
- Derived words: verb, noun, adjective and adverb from the same root.
- Spelling variants: with and without diacritics or vowel points, alternative spellings, hyphenation, full-width forms.
- Case: capitalized, all caps.

Give each listed form its own replacement, because the replacement inflects too. Use `stem` as a safety net to report forms you missed. The script gives those hits no suggestion, so a person writes the replacement.

Read `references/morphology-by-language.md` for what to list in each language family and how to set the script options.

### 5. Scan Everything

```
python3 scripts/term_scan.py scan --rules term-rules.he.json --out hits.tsv <folder-or-file> [more paths]
```

Scan every place the language lives, in one run: built pages, string files, emails, articles, the translation memory file, and source kits sent to translators. A place you skip is where the word survives.

The output is a TSV with one row per hit: `decision`, `replacement`, `matched`, `context`, rule, reason, file, line, column, and whether the hit sits inside an HTML tag (an attribute such as `alt` or `title`, or possibly a URL or class name).

Options: `--ext` to set file extensions, `--context N` for more surrounding text, `--fail-on-hits` to use the scan as a gate (exit code 1 when any hit exists).

### 6. Review Every Hit

A person who reads the language opens the TSV (a spreadsheet tool works: tab-separated, UTF-8) and fills the `decision` column:

- `y`: apply the text in the `replacement` column. Edit that column first if the suggestion is wrong for this sentence.
- `n`: leave it. Add recurring legitimate cases to `exceptions` in the rules file.
- Empty: undecided. Nothing happens to it.

What the reviewer looks for in each row:

- Does the sentence still read correctly? Replacing a noun can change the gender or number that adjectives and verbs agree with.
- Does an attached prefix still fit? Some particles merge with the article or change before certain letters.
- Is the hit a different word that happens to contain the same letters?
- Is it inside a tag? An `alt` text should be changed. A URL, file name, id or class must not be.
- Is it a quote, a name, or a technical term that is an exception?
- Hits with no suggestion (from `stem`) need the replacement typed in.

Never skip this review for a blanket replace. Morphology, agreement and exceptions make blind replacement produce errors that are harder to find than the original word.

### 7. Apply, Dry Run First

```
python3 scripts/term_scan.py apply --hits hits.tsv
python3 scripts/term_scan.py apply --hits hits.tsv --write --backup
```

Without `--write` the script only prints each planned change. With `--write` it changes the files. `--backup` keeps a `.bak` copy of each changed file. Use it when the files are not under version control.

The script refuses any file that changed since the scan, and any hit whose text no longer matches. Scan again in that case.

### 8. Scan Again

Run the scan again after applying. Expected result: zero hits, or only the hits decided `n`. Move those to `exceptions` so the next scan is clean and can serve as a gate.

Then read the changed sentences once more in a rendered page or the real layout, not in the TSV. A person does this.

### 9. Sync Every Copy Of The Old Wording

The word lives in more places than the published files. Each one will bring it back if left alone:

| Place | What to do |
|---|---|
| Translation memory file kept with the project | Scan and apply to it too, or regenerate it from the corrected files. See the `sentence-level-tmx` skill |
| The translator's or agency's own memory in their tool | Send the regenerated memory and the rule. Ask them to let it overwrite existing entries and to add the term to their term base |
| Source kits or string files that translators receive | Correct the target side there, not only the built output |
| Glossary given to an AI drafting step | Add the rule to the prompt's term list |
| The source language | Ask whether the source wording should change too. A source metaphor that causes the problem in several languages is better fixed once at the source |
| Other channels in this language | Documents, slides, ads, social profiles, video subtitles, help center, automated emails |
| Cached or generated outputs | Rebuild pages, feeds and search indexes |

Record the rollout in the change log of the rules file: date, rule, files and hits changed, memory updated, translator told. Read `references/rollout-checklist.md` and follow it for any rule that touches more than a handful of files.

### 10. Keep The Gate Running

Add the scan with `--fail-on-hits` to whatever check runs before publishing. New content and new translation rounds are then checked against every rule, and a returning word is caught the day it returns.

## Do-Not-Translate Names

Keep a separate list of names that stay as written: company, product, feature, plan names, people, trademarks.

- State the script: Latin letters everywhere, or a fixed local-script form in specific languages. One choice per language.
- State whether the name may take grammar: an attached preposition or article, a case ending, a plural. In many languages a bare foreign name inside a sentence needs one. Decide the form (for example a hyphen between a prefix and a Latin name) and use it consistently.
- In RTL text, a Latin name needs direction handling so punctuation and numbers around it do not jump. See the `rtl-ltr-bidi` skill.
- A wrong transliteration can be scanned for like any forbidden word: add it as a `preferred` rule with the correct name as the replacement.
- Generic words that are part of a name ("Northwind Tools") stay with the name. The same word used generically ("our tools") is translated.

## Rules That Must Hold

1. A rule exists in the rules file before any content is changed for it.
2. Every rule has a reason, a replacement and a decider. A forbidden word with no replacement leaves writers guessing.
3. Rules are per language and region.
4. Connotation is judged by a native reader, not by a dictionary or a model.
5. No replacement is applied without a person reviewing that hit in context.
6. Apply is run dry first, then with `--write`, then followed by a new scan.
7. Hits inside tags are changed only when they are human-readable attributes.
8. The translation memory and the translator are updated in the same rollout as the content.
9. Exceptions are listed in the rules file, not remembered.
10. The script works on local files only and never changes a file that differs from what was scanned.

## Output Format

Report a rollout like this:

```
Rule: no-aggressive (he), forbidden, decided by the market owner on 2027-03-02
Scanned: 212 files (site, emails, articles, memory file)
Hits: 38 in 22 files. 3 exceptions (safety phrase) skipped by rule
Reviewed by: Dana Levi (native). Approved 32, declined 2, rewritten by hand 4
Applied: 37 replacements in 22 files. Second scan: 0 hits
Memory: project TMX regenerated. Translator sent the new TMX and the rule on 2027-03-03
Source language: owner asked whether to change the English metaphor. Open
Not done: slide deck and video subtitles in this language were not scanned
```

## Final Checklist

- [ ] Rule written in the rules file with reason, replacement per form, decider and date.
- [ ] Forms listed for the language's morphology. `stem` set as a safety net.
- [ ] Exceptions listed.
- [ ] All locations of the language scanned in one run, including the memory file.
- [ ] Every hit decided by a native reader. Suggestions corrected where grammar required.
- [ ] Dry run read. Then applied with `--write`.
- [ ] Second scan clean.
- [ ] Changed sentences read in the real layout.
- [ ] Translation memory regenerated or corrected. Translator and term base updated.
- [ ] AI drafting prompts and glossaries updated.
- [ ] Source-language question raised with the owner.
- [ ] Change log filled. Scan added to the publishing gate.

## Common Mistakes

- Search and replace on the dictionary form only. Inflected and prefixed forms stay.
- Blind "replace all". Agreement breaks, and unrelated words that contain the same letters are damaged.
- Using a plain word-boundary search in a language with attached particles or in a script without spaces.
- Changing the published files and not the translation memory. The next translation round restores the old word as a full match.
- A forbidden list with no replacements and no reasons.
- One global list for all languages.
- Asking a native reader "is this correct?" and taking yes as approval of the connotation.
- Letting each translator keep a private glossary.
- Replacing inside URLs, file names or ids because the word appeared there.
- Treating a brand name as translatable in one language "because it looks better".
- Closing the task before the second scan.

## Reference Files

- `references/rules-file-format.md`: read when writing or editing the JSON rules file. Every field, how matching works, examples for three languages.
- `references/morphology-by-language.md`: read before listing forms for a language. What changes in each language family and which script options to set.
- `references/connotation-review.md`: read when checking terms with a native reader. Questions to ask, a form to send, how to record the outcome.
- `references/rollout-checklist.md`: read when applying a rule across many files. Step-by-step rollout with sync of memory, translators and source.
- `references/worked-example.md`: read to see a full rollout for a fictional company in an RTL language.
- `assets/term-rules-template.md`: the human-readable rules file to copy.
- `assets/term-rules.sample.json`: a sample rules file for the script.
