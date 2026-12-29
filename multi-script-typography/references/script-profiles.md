# Script Profiles

Read the section for each script in scope. Each profile lists what is different from Latin
and what to check. These are working rules, not a substitute for a native reader.

## Latin (Extended)

- Languages: most of Europe, the Americas, Vietnamese, Turkish, Indonesian and many more.
- Coverage traps: Polish, Czech, Slovak, Hungarian, Romanian (comma-below s and t, not
  cedilla), Baltic languages, Turkish (dotted capital I and dotless small i), Icelandic,
  Maltese, Welsh, Vietnamese (two diacritics stacked on one vowel).
- Case: `text-transform` follows `lang`. Without `lang="tr"` Turkish i is uppercased wrongly.
  German sharp s becomes SS in uppercase. Dutch IJ capitalizes as a pair.
- Long words: German, Dutch, Finnish, Swedish, Hungarian. Use hyphenation.
- Vietnamese needs extra line height and fonts drawn with its stacked marks in mind. Many
  Latin fonts cover it technically and render the marks cramped or clipped.

## Cyrillic

- Languages: Russian, Ukrainian, Bulgarian, Serbian, Macedonian, Kazakh and others.
- Coverage traps: Ukrainian letters (for example the letter with an upturn and the dotted i),
  Kazakh and other Central Asian extensions, Serbian and Macedonian.
- Bulgarian and Serbian prefer local letterforms for some letters, most visible in italic.
  Good fonts provide them through language-specific forms that activate with the right `lang`.
- Text is often 15 to 30 percent wider than English. Lowercase has few ascenders and
  descenders, so paragraphs look denser. A little more line height helps.
- Has case and italic. Uppercase and tracking work as in Latin.

## Greek

- Monotonic Greek (modern) uses one accent. Polytonic Greek (classical, liturgical) needs
  many more glyphs. Confirm which one the content uses.
- Uppercase drops accents by convention. Browsers do this for `text-transform: uppercase`
  when `lang="el"` is set. Hard-coded capitals in strings must be written correctly by the
  translator.
- The Greek question mark looks like a semicolon.
- Often wider than English. Has case and italic.

## Hebrew

- Direction: right-to-left. See the `rtl-ltr-bidi` skill.
- No case, no italic tradition. Uppercase styling does nothing. A synthesized slant looks
  wrong and often leans the wrong way for the reading direction.
- Letters are mostly square with few ascenders and descenders. At the same pixel size Hebrew
  can look smaller or larger than Latin depending on the font. Compare side by side.
- Vowel points (niqqud) appear in children's content, poetry, liturgy and to disambiguate
  words. If the content has them, the font must position them and line height must leave
  room below the line.
- Letter-spacing is tolerated in headings but changes the tone. Use with care.
- Latin words and digits are common inside Hebrew text. Check that the Latin glyphs in the
  Hebrew font, or the Latin fallback, match in weight and size.
- Punctuation is shared with Latin, plus the geresh and gershayim marks used in abbreviations
  and numerals. Fonts should include them. Straight quotes are often typed in their place.

## Arabic Script

- Languages: Arabic, Persian, Urdu, Pashto, Kurdish (Sorani), Uyghur and others. Each adds
  letters. An "Arabic" font may lack Persian and Urdu letters.
- Direction: right-to-left.
- Joined script. Letters change shape by position. This needs font shaping tables and
  unbroken text runs. Anything that splits letters breaks words: `letter-spacing`, per-letter
  `<span>` animation, padding on inline highlights.
- To widen a word, Arabic typography stretches the joins (kashida). Browsers do not do this
  for you. Do not justify.
- No case. Italic is not native. Some families include a slanted style. Use it only if a
  native designer approves.
- Styles: Naskh-based designs suit body text. Kufic or geometric designs suit headings.
  Urdu readers expect Nastaliq, which needs much more line height (often 2 or more).
- Smaller apparent size and more vertical extent than Latin. Raise size and line height.
- Vowel marks (tashkeel) appear in religious text, education and for disambiguation. They
  stack above and below and need room.
- Digits: Western digits (0 to 9), Arabic-Indic digits, and Extended Arabic-Indic digits for
  Persian and Urdu. The choice is a locale decision. Numbers run left to right in all cases.
- Punctuation: Arabic comma, semicolon and question mark have their own code points and
  shapes. The percent sign and decimal separator can differ.
- Underlines cut through dots below letters. Prefer another link style or a larger offset.

## Devanagari And Other Indic Scripts

- Devanagari: Hindi, Marathi, Nepali, Sanskrit. Related needs apply to Bengali, Gurmukhi,
  Gujarati, Tamil, Telugu, Kannada, Malayalam and others, each with its own font.
- Complex shaping: conjuncts, reordering of vowel signs, marks above and below. Needs a
  shaping-capable font. Old or partial fonts show broken clusters or dotted circles.
- Devanagari hangs from a headline. `letter-spacing` splits it.
- Marathi and Nepali prefer some glyph variants that differ from Hindi. Good fonts switch by
  `lang`.
- No case, no italic tradition.
- Tall vertical extent. Line height 1.6 to 1.9 for body text. Watch clipping in buttons.
- Sentences end with the danda. Western digits are common in digital products. Native digits
  are a locale decision.
- Truncate and animate by grapheme cluster, never by code point.

## Thai, Lao, Khmer, Burmese

- No spaces between words. Spaces separate phrases or sentences. Line breaking needs a
  dictionary and varies by browser and system. Review breaks with a native reader. Insert
  zero-width spaces (U+200B) or `<wbr>` to fix bad breaks in fixed strings.
- Up to four vertical levels: base letter, vowel above or below, tone mark above that. Needs
  line height 1.6 to 1.9 and no clipping containers.
- Thai has looped and loopless styles. Looped styles read more easily in body text.
  Loopless styles are common in headings and branding.
- No case, no italic tradition. `letter-spacing` misplaces marks in some engines.
- Khmer and Burmese need current system fonts or web fonts with correct shaping. Burmese also
  has a legacy non-Unicode encoding still found in the wild. Use Unicode text and fonts.
- Sorting, search and truncation must work on grapheme clusters.

## Chinese

- Simplified (`zh-Hans`, mainland China, Singapore) and Traditional (`zh-Hant`, Taiwan, Hong
  Kong, Macau) are different character sets with different fonts. Hong Kong uses extra
  characters. Never convert one to the other by font alone.
- Han unification: the same code point is drawn differently for Chinese, Japanese and
  Korean. Set `lang` correctly and order the stack per language.
- Fonts hold tens of thousands of glyphs and run to many megabytes. Prefer system fonts for
  body text.
- No case, no italic. Emphasis uses weight, color, or emphasis dots (`text-emphasis`).
- Full-width punctuation occupies a full character cell and needs no space after it. Quotes
  differ: curly quotes in Simplified, corner brackets in Traditional.
- No spaces between words. Lines can break between most characters, with rules that keep
  certain punctuation off line starts and ends.
- Body text needs a larger minimum size than Latin because of stroke density. Avoid sizes
  below 12px. Bold at small sizes fills in.
- Mixed Latin and Han text reads better with a thin space between them. Some engines can add
  it with `text-autospace`. Do not insert manual spaces without the translators' agreement.

## Japanese

- Three scripts in one line: kanji, hiragana, katakana, plus Latin letters and digits.
- Line breaking follows kinsoku rules: small kana, long-vowel marks and closing punctuation
  must not start a line. Use `line-break: strict`.
- Breaks may fall inside words. For headings, consider phrase-aware breaking
  (`word-break: auto-phrase` where supported) or manual `<wbr>` at phrase boundaries, set by a
  Japanese reader.
- No italic. Emphasis uses weight, corner brackets, or emphasis dots.
- Full-width and half-width forms exist for Latin letters, digits and katakana. Follow the
  content style guide. Use half-width digits in UI by default.
- Ruby annotations (small readings above characters) need extra line height when used.
- Line height 1.6 to 1.8 for body text. Slightly looser than Chinese is common.

## Korean

- Hangul syllable blocks, with spaces between words. Occasional Han characters.
- Use `word-break: keep-all` so lines break at spaces, not inside words.
- No case. Italic is not traditional and is usually synthesized. Avoid it.
- Fonts are large (over eleven thousand syllables). System fonts for body text are a sound
  default.
- Line height around 1.6 to 1.8. Letter-spacing slightly below zero is common in Korean
  headings and acceptable when a native designer sets it.

## Other Scripts To Check For

| Script | Note |
|---|---|
| Armenian, Georgian | Own alphabets. Georgian has no case in normal use. Some engines map `uppercase` to a heading-style alphabet. Test |
| Ethiopic (Amharic, Tigrinya) | Large syllabary, own punctuation, word space conventions |
| Tamil, Telugu, Kannada, Malayalam, Bengali, Gurmukhi, Gujarati, Sinhala | Each needs its own font and shaping. Treat like Devanagari for line height and clustering |
| Tibetan, Mongolian (traditional) | Specialized layout needs. Get expert help |
| Emoji and symbols | Add an emoji font to the end of stacks. Color emoji metrics can enlarge lines |
