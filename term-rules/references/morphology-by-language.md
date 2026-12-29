# Morphology By Language Family

What to list under `forms` and how to set the script, by the way a language builds words. This is a guide for preparing the list with a native speaker. It is not a grammar, and the native speaker's list wins over anything here.

## Quick Table

| Language type | Examples | What changes | Script settings | What to list |
|---|---|---|---|---|
| Little inflection | English, Chinese (see scripts without spaces) | Plural, verb endings | Defaults | Singular, plural, verb forms, derived words. Add `stem` |
| Gender, number, some case | French, Spanish, Italian, Portuguese | Endings by gender and number. Articles and prepositions contract | Defaults | Masculine and feminine, singular and plural. Verb forms in use. Elided forms with an apostrophe |
| Case and compounds | German, Dutch, Swedish, Danish, Norwegian | Case endings. The word sits inside compounds | Defaults, plus `stem` to report compounds | Each case and number form. Common compounds as their own forms with their own replacements |
| Rich case | Russian, Polish, Czech, Ukrainian, Serbian, Croatian | Six or seven cases times number. Stem may change | Defaults, plus `stem` on the unchanging part | Every case form of the noun and its adjectives. This is a long list and it has to be |
| Agglutinative | Turkish, Finnish, Hungarian, Estonian | Endings stack at the back. Vowel harmony changes the endings | Defaults, plus `stem` | The frequent ending combinations. Rely on `stem` for the rest and write replacements by hand |
| Attached particles, root and pattern | Hebrew, Arabic | Particles attach in front. Endings for gender, number, possession. Construct forms | `prefixes`, `ignore_marks` true, `stem` | Singular, plural, construct forms, forms with possessive endings, the related verb and its common forms |
| Persian, Urdu | | Suffixes and the joining of words with a zero-width non-joiner | `ignore_marks` true. List forms with and without the non-joiner | Plural and attached forms |
| No spaces between words | Chinese, Japanese | No word boundaries. Japanese verbs and adjectives inflect at the end | `word_boundaries` false | The term in each script it is written in (for Japanese: kanji, hiragana, katakana variants). Inflected endings. `exceptions` for longer words that contain it |
| No spaces, complex clusters | Thai, Lao, Khmer, Burmese | No word boundaries | `word_boundaries` false | The term and known compounds. Expect manual review of every hit |
| Korean | | Particles attach at the back of nouns. Verbs conjugate | Defaults will miss attached particles. Use `stem`, or set `word_boundaries` false for noun terms | The noun. Review each hit for the attached particle, which may need to change with the new noun's final sound |

## Things That Break After A Replacement

Tell the reviewer to look for these in each hit:

1. **Agreement.** The new noun has a different gender or number. Articles, adjectives, pronouns and verbs around it must change. The script changes only the matched word.
2. **Article and preposition contraction.** French `de le` becomes `du`. Italian and Portuguese contract similarly. A new word starting with a vowel or with a different gender changes the contraction.
3. **Sound-dependent forms.** English `a` or `an`. Korean particles chosen by the final sound. Turkish endings chosen by vowel harmony. Hebrew and Arabic particles that merge with the article.
4. **Case government.** The replacement verb or preposition may require a different case on its object.
5. **Compounds.** German compounds may need a linking letter with the new word.
6. **Length.** The new word is longer and no longer fits a button, a title or a subject line.
7. **Sorting and anchors.** A changed heading may change an anchor link or an alphabetical list.
8. **Search terms.** If the old word is what people search for, replacing it in titles has a search cost. Raise this with the owner before applying, not after.

## Attached Particles In Hebrew And Arabic

- A single word can carry a conjunction, a preposition and the article in front. With `prefixes` set, the script matches the form behind up to `max_prefixes` particles and keeps them.
- Some particles absorb the article, so the written prefix does not change when the noun changes. Others need a different vowel, which shows only in pointed text.
- When a particle is attached to a Latin-script word or a number, a hyphen is normally written between them. If a Latin name replaces a local-script word, the reviewer adds the hyphen.
- Two-letter sequences that act as one particle may exceed `max_prefixes` when stacked with others. Those words are still reported through `stem`, with no suggestion.
- A particle letter is also an ordinary letter. A word that begins with the same letter as a particle followed by letters that equal your form is a possible false hit. Review catches it.
- Arabic letters change shape by position, but the stored characters are the same, so matching is not affected. Alternative spellings of the same letter (forms of alef, final yeh, teh marbuta) are different characters: list both spellings.

## Scripts Without Spaces

- There is no boundary to anchor on, so the form matches inside any longer string.
- Short forms (one or two characters) produce many false hits. Prefer the longest form that still covers the cases, and use several longer forms instead of one short one.
- List known longer words that contain the form under `exceptions`.
- Full-width and half-width variants of Latin letters and digits are different characters. List both if the term includes them.

## Case And Capitalization

- Default matching ignores case and the replacement follows the case of the hit.
- Set `case_sensitive` true when case carries meaning: an acronym versus a word, a brand versus a common noun, German nouns versus verbs.
- Scripts without case are unaffected.

## Diacritics And Normalization

- The same visible letter can be stored as one character or as a base letter plus a combining mark. If scans miss obvious hits in languages with accents, the content and the rules file may use different forms. Save both in the same Unicode normalization form (NFC is the usual choice).
- `ignore_marks` handles optional marks such as vowel points. It does not treat an accented letter and its base letter as equal when the accented letter is stored as one character. List both spellings where writers are inconsistent.

## Building The List With A Native Speaker

1. Ask for the word in a table: every form they can think of, each with the replacement in the same form.
2. Scan with only `stem` set, and look at the distinct `matched` values. This shows which forms the content really uses.
3. Add those forms and their replacements to `forms`.
4. Scan again. Remaining stem-only hits are rare forms, and the reviewer writes those replacements by hand.
