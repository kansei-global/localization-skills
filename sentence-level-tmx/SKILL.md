---
name: sentence-level-tmx
description: Builds a sentence-level translation memory in TMX 1.4 from pairs of source and translated files (segment kits or HTML with unit ids, or JSON string files), so approved wording is reused in future translation. Aligns units by id, splits sentences safely around abbreviations, numbers and inline tags, keeps a unit whole when the two sides have different sentence counts, converts inline tags to TMX inline elements, removes duplicates and reports conflicts where one source text has two targets. Includes a standard-library script. Use when the user says "make a TMX from our translated site", "build a translation memory", "our translator wants a TM", "align source and translation", "import past translations into a CAT tool", "why does the old wording keep coming back", or "regenerate the TMX after edits".
license: MIT
---

# Sentence-Level TMX

## What This Skill Produces

- One TMX 1.4 file per language pair that a CAT tool or translation management system can import.
- Translation units at sentence level, with each multi-sentence unit also stored whole.
- A review report (TSV) that lists what needs a person: units with unequal sentence counts, source texts with more than one translation, missing translations, ids that exist on one side only.
- A short record of how and when the memory was generated, so it can be regenerated the same way.

A translation memory (TM) stores pairs of source and target segments. When a translator later meets the same or a similar sentence, the tool offers the stored translation. The value of the TM depends on two things: each pair must be a true pair, and each target must be approved wording. This skill protects the first by construction and makes the second visible.

## When To Use, And When Not

Use it when:

- Translated content already exists in files next to its source, and future work should reuse it.
- A translator or agency asks for a TM before starting an update.
- Translations were corrected directly in files, and the TM in the translator's tool no longer matches what is published.
- A project moves between tools or vendors and the bilingual content must travel in a standard format.

Do not use it when:

- Source and translation cannot be paired by id or key. Aligning two free-running documents by position needs an alignment tool and a human check, and is outside this skill.
- The translation is an unreviewed machine draft. Storing it as memory gives it the same standing as approved text. Either wait for review or mark the TM clearly as draft and keep it apart.
- The target was written freely for the market (transcreation). Sentences do not correspond, and unit-level pairs are the most you can keep.
- You need a term list. A TM is not a glossary. See the `term-rules` skill.

## What To Ask Or Find First

1. Where the source files and translated files are, and how they pair: same name in two folders, or a suffix per language (`home_en_US.html`, `home_he_IL.html`).
2. How units are identified: an attribute on each translatable element (default `data-l10n-id`) or keys in JSON.
3. The exact language codes the receiving tool expects, with region (`en-US`, `pt-BR`, `zh-Hans`).
4. Review status of the translation: approved by a native reviewer, partly approved, or draft. Get this per folder if it differs.
5. The receiving tool and its segmentation setting: sentence or paragraph. Ask the translator. This decides whether sentence pairs, whole units, or both are useful.
6. Abbreviations common in the content that end with a period (company forms, titles, units).
7. Whether an existing TM is already in use, and which side wins if they disagree.

## Workflow

### 1. Confirm The Pairing

List the file pairs and count units on each side before generating anything. Every source unit should have a target unit with the same id. Ids that exist only in the target are leftovers from removed content. Ids with an empty target are untranslated.

Never align by position ("the third paragraph on each side"). One added or removed paragraph shifts every pair after it, and the TM then holds wrong pairs that look right.

If the content has no ids, add them at the source first. See the `translation-kit-html` skill for building id-based segment files.

### 2. Decide Segment Granularity

Default: write sentence pairs, and also write each multi-sentence unit whole.

- Sentence pairs give matches when one sentence of a paragraph changes and the rest stays.
- Whole units give exact matches in tools set to paragraph segmentation, and keep the context of the sentences.
- If the receiving tool is known to use sentence segmentation only, `--no-whole-units` gives a smaller file.

### 3. Split Sentences Safely

The script cuts source and target separately, with the same rules:

- A cut happens after a period, question mark, exclamation mark or ellipsis, then optional closing quotes or closing tags, then white space, then a character that can start a sentence: an upper-case letter, a digit, or a letter of a script that has no case (Hebrew, Arabic, Thai and others).
- Chinese and Japanese full stops and question marks cut without needing a space after them.
- Arabic and Urdu question marks and full stops, and the Devanagari danda, are sentence ends.
- No cut inside a tag, so a period in a URL or attribute is never a boundary.
- No cut inside a number (`1.4 kg`, `v2.0`), because no space follows the period.
- No cut after a known abbreviation (`e.g.`, `Dr.`, `vs.`), after a single upper-case initial (`J. Smith`), after `No.` or `p.` when a digit follows, or after a list number that opens the unit (`1. First step`).
- Add your own abbreviations with `--abbrev FILE`, one per line.

Read `references/segmentation-rules.md` when the content has many abbreviations, or the target language is written without spaces or has its own punctuation. It lists the rules, their known limits, and how to match a specific CAT tool.

### 4. Handle Unequal Sentence Counts

Translators merge and split sentences. A source unit of three sentences may become two in the target. When the counts differ, pairing sentence 1 with sentence 1 would create at least one wrong pair.

Rule: when the counts differ, write the unit whole and list it in the report. Never guess. A person may later split such a unit by hand in the CAT tool if the pair matters.

Expect more unequal units in languages with different punctuation habits, and in marketing text. A rate of a few percent is normal. A much higher rate means the split rules do not fit the content: check the abbreviations and the target language's sentence marks before accepting the result.

### 5. Convert Inline Tags

Inline HTML inside a segment (`<b>`, `<a href>`, `<br>`, `<span>`) becomes TMX inline elements, so the CAT tool shows them as protected tags and not as text:

| In the segment | TMX element |
|---|---|
| Opening and closing tag both inside the segment | `<bpt i="1">` and `<ept i="1">` |
| A tag whose partner fell into another sentence | `<it pos="begin">` or `<it pos="end">` |
| An empty tag such as `<br>` or `<img>` | `<ph>` |

Text is unescaped from HTML entities and escaped once for XML. Read `references/tmx-format.md` for the full structure and a sample unit.

### 6. Set Language Codes

Use BCP 47 codes with a hyphen (`he-IL`, not `he_IL`). The script rejects underscores. The code in the TMX must match what the receiving tool's project uses, or the import shows zero units. If in doubt, ask the translator for the project's exact language pair.

### 7. Deduplicate And Report Conflicts

- Exact duplicates (same source, same target after removing tags and normalizing spaces and Unicode form) are written once, with a count of occurrences.
- A conflict is one source text with two or more different targets. The script lists every such pair in the report and marks the units with an `x-conflict` property.

Conflicts need a decision, not an automatic rule:

1. Legitimate: a short string means different things in different places ("Order" as a button and as a noun). Keep both. Context decides.
2. Inconsistent: the same sentence was translated two ways. Ask the reviewer which wins, fix the losing files, regenerate.
3. Stale: one target is old wording that was later replaced. Fix the file that still has it.

Use `--on-conflict skip` to leave conflicting units out of the file until they are resolved. The default keeps them, marked.

### 8. Generate

```
python3 scripts/build_tmx.py --source <src-dir> --target <tgt-dir> \
    --src-lang en-US --tgt-lang he-IL --out memory_en-US_he-IL.tmx \
    --src-suffix _en_US --tgt-suffix _he_IL --report tmx-report.tsv
```

Options:

| Option | Meaning | Default |
|---|---|---|
| `--format html` or `json` | Unit files with an id attribute, or JSON string files paired by key path | `html` |
| `--id-attr NAME` | Attribute that holds the unit id in HTML | `data-l10n-id` |
| `--src-suffix`, `--tgt-suffix` | File name suffix before the extension on each side | none (same names) |
| `--abbrev FILE` | Extra abbreviations, one per line | built-in list |
| `--report FILE` | Write the review report as TSV | printed to the screen |
| `--no-whole-units` | Do not also write multi-sentence units whole | off |
| `--on-conflict keep` or `skip` | Keep or leave out conflicting units | `keep` |
| `--strict` | Exit code 2 when there are conflicts or unequal units | off |

The script checks that its output is well-formed XML before it writes the file. It reads and writes local files only.

### 9. Review The Report

Go through the report with the user, by issue type:

| Issue | Meaning | Action |
|---|---|---|
| `no-target-file` | A source file has no translated file | Expected if not yet translated. Otherwise fix the pairing options |
| `no-translation` | The unit has no target text | Leave out. Not an error for the TM |
| `id-only-in-target` | A target unit has no source | Leftover. Remove from the target file |
| `duplicate-id-in-source` | The same id appears twice in one file | Fix the source. Only the first is used |
| `target-equals-source` | Target text is identical to the source | Fine for names and codes. Otherwise it is untranslated text |
| `unequal-sentences a/b` | Different sentence counts | Unit kept whole. Spot-check a few |
| `conflict (n targets)` | One source, several targets | Decide as in step 7 |

Then open the TMX in a text editor and read ten units picked at random. Each pair must be a real translation of each other. This spot check is the only test of alignment quality, and a person who reads both languages has to do it.

### 10. Hand Over And Record

Give the translator the TMX with a note: language pair, date, what content it covers, review status of that content, segmentation used, and the count of conflicts left open. Read `references/handover-note.md` for a note to fill in.

Name the file with the pair and the date or version (`northwind_en-US_he-IL_2027-03.tmx`), so nobody imports an old one by mistake.

### 11. Regenerate When The Files Change

The files are the truth, and the TM is a product of them. Regenerate when:

- A reviewer's corrections were imported into the translated files.
- Wording was changed directly in the translated files (a term replaced everywhere, a sentence rewritten after publication).
- New content was translated and approved.
- Source units were removed or rewritten.

The opposite direction matters as much. If a translator's tool holds a private TM with the old wording, their next delivery will bring the old wording back. After any direct edit to translated files, send the regenerated TMX and tell the translator to import it with "overwrite" for identical sources, or to retire the old memory. State this in the handover note every time.

## Rules That Must Hold

1. Units are paired by id or key only.
2. Sentences are paired only when both sides have the same count. Otherwise the unit stays whole.
3. Nothing is cut inside a tag, a number or after a listed abbreviation.
4. Inline tags are TMX inline elements, not escaped text inside the segment.
5. Language codes are BCP 47 with a hyphen and match the receiving project.
6. Unreviewed machine output is not mixed into a TM of approved text. If a draft TM is needed, it is a separate file with "draft" in its name.
7. Every conflict in the report is either resolved or handed over as an open item.
8. The TMX is regenerated from the files. It is never edited by hand as the master.
9. A TM can contain personal data or confidential text from the content. Share it only with people who may see the content itself.

## Output Format

Report to the user:

```
TMX: northwind_en-US_he-IL_2027-03.tmx
Covered: 38 file pairs, 1,240 units
Written: 1,910 translation units (sentence pairs and whole units), 86 duplicates removed
Unequal sentence counts: 31 units kept whole (2.5%)
Conflicts: 4 source texts with 2 targets each, listed in tmx-report.tsv, not yet decided
Not covered: 3 files with no translation
Spot check: 10 random units read by [name], all correct pairs / not done
Review status of the content: approved by a native reviewer except folder "blog" (draft, left out)
```

## Final Checklist

- [ ] File pairing confirmed, unit counts compared on both sides.
- [ ] Language codes agreed with the receiving tool.
- [ ] Draft content left out or generated into a separate file.
- [ ] Extra abbreviations added for this content.
- [ ] Script ran without error and the output parsed as XML.
- [ ] Rate of unequal units is plausible. If high, split rules were checked.
- [ ] Conflicts reviewed with a person who reads the target language.
- [ ] Ten random units read as pairs by a bilingual person.
- [ ] Handover note written, including what to do with the translator's older TM.
- [ ] File named with language pair and date.

## Common Mistakes

- Aligning by position in the file. One missing paragraph corrupts everything after it.
- Pairing sentences when counts differ, hoping they line up.
- Underscore language codes, or a code without region when the tool's project has one. The import then finds nothing.
- Leaving raw `<b>` tags as text in segments. The translator then sees markup as words, and matches score lower.
- Double-escaped entities (`&amp;amp;`) after escaping text that was already escaped.
- Feeding machine drafts into the same TM as approved text.
- Fixing wording in the published files and not regenerating the TM, so the next translation round restores the old wording.
- Treating every conflict as an error. Short strings often need two translations.
- Editing the TMX by hand and then regenerating over the edits.

## Reference Files

- `references/segmentation-rules.md`: read when sentence splitting gives odd results, or to match a specific CAT tool or target language.
- `references/tmx-format.md`: read when a tool rejects the file or you need to explain the structure. TMX 1.4 skeleton, inline elements, header fields.
- `references/handover-note.md`: read when delivering the TMX. A note to fill in, and instructions for the translator's side.
- `references/worked-example.md`: read to see a small run with a fictional company, including the report and each decision.
