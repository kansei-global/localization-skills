# Rollout Checklist

For any rule that touches more than a handful of files. Work top to bottom and tick as you go. Copy the block into the project notes for each rollout.

## 1. Before Scanning

- [ ] Rule is in `term-rules.<lang>.md` and `term-rules.<lang>.json`: id, reason, forms with replacements, stem, exceptions, decider, date.
- [ ] Forms list prepared with a native speaker for this language's morphology.
- [ ] The replacement was itself checked for connotation and for clashes with existing terms.
- [ ] List of locations for this language written down:
  - [ ] site pages or their source files
  - [ ] string files and segment kits
  - [ ] email templates and automations
  - [ ] articles and knowledge base
  - [ ] app or product strings
  - [ ] translation memory file kept with the project
  - [ ] documents, slides, PDFs
  - [ ] ads, social profiles, store listings
  - [ ] video subtitles and scripts
- [ ] Files are under version control, or `--backup` will be used.
- [ ] Working tree is clean, so the rollout is one reviewable change.

## 2. Scan

- [ ] One scan over all file-based locations, including the memory file.
- [ ] Hit counts per rule look plausible. Zero hits for a word you know is there means the forms or the paths are wrong.
- [ ] Distinct matched forms checked. Missing forms added to the rules and the scan repeated.

## 3. Review

- [ ] A native reader filled `decision` for every row.
- [ ] Rows with an empty replacement got one typed in, or were decided `n`.
- [ ] `inside-tag` rows checked one by one.
- [ ] Recurring `n` cases added to `exceptions`.
- [ ] If the owner has a search concern about titles or headings, it was settled before applying.

## 4. Apply

- [ ] Dry run read from top to bottom.
- [ ] Applied with `--write`.
- [ ] No file refused. If any was refused: scanned again and repeated for those files.
- [ ] Diff read once in the version control tool.

## 5. Verify

- [ ] Second scan: zero hits, or only listed exceptions.
- [ ] Changed sentences read in the rendered pages or real layout by the native reader (sample for large rollouts, all for small ones).
- [ ] Lengths checked where space is tight: buttons, titles, subject lines, navigation.
- [ ] Builds and checks of the project still pass.

## 6. Sync

- [ ] Project translation memory regenerated from the corrected files, or corrected by the same scan.
- [ ] Translator or agency received: the rule, the reason, the regenerated memory, and the request to overwrite older entries and update their term base.
- [ ] Translator confirmed.
- [ ] Glossary and prompt used by any AI drafting step updated.
- [ ] Source kits that will be sent out next time contain the new wording on the target side.
- [ ] Locations that are not files (sending tools, ad platforms, profiles, slides) corrected by hand and listed.
- [ ] Owner asked whether the source language should change. Answer recorded.

## 7. Record

- [ ] Change log row in the rules file: date, rule, files and hits changed, memory updated, translator told.
- [ ] Locations not covered are listed as open items, with an owner.
- [ ] Scan with `--fail-on-hits` is part of the pre-publish check for this language.

## Why Step 6 Is Not Optional

Translation tools offer a stored translation when the source sentence repeats. If the stored translation has the old word, the tool offers it as a full match, the translator accepts it without reading closely, and the next delivery puts the old word back into files you already cleaned. The published content, the project's memory file and the translator's memory are three copies. A rollout that corrects only the first one is temporary.

The same holds for direct edits of any kind made in translated files: mirror them in the memory in the same piece of work, and tell whoever translates next.

## If The Word Comes Back

1. The gate scan catches it. Look at which files and which round brought it.
2. Find the copy that still has it: a memory, a term base, a prompt, an old kit, a person who was not told.
3. Fix that copy. Then roll out again for the new hits.
4. Add the missed location to the list in step 1 of this checklist.
