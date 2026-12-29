---
name: brand-language
description: Builds a brand's verbal identity as a usable voice guide - voice attributes as "we are / we are not" pairs, tone by situation, preferred and banned vocabulary with replacements, a claims policy (what the brand never promises, how evidence is cited), sentence and punctuation rules, naming rules, guidance for carrying the voice into other languages (formality and address per language, what a translator needs), before and after rewrites, a one-page cheat sheet and a prompt block for AI writing tools. Includes a script that lints text against the banned words and style rules in a JSON file. Use when someone says "define our brand voice", "write a tone of voice guide", "make our writing consistent", "give me a banned words list", "build a voice prompt for our AI tool", "check this text against our style rules", or when several writers, translators or AI tools must sound like one company.
license: MIT
---

# Brand Language

## What This Skill Produces

1. `voice-guide.md` - the full verbal identity: attributes, tone matrix, vocabulary, claims policy, mechanics, naming, multilingual guidance, rewrites.
2. `voice-cheat-sheet.md` - one page a busy writer will read.
3. `voice-prompt.md` - a compact block to paste into an AI writing tool as a system or style instruction.
4. `style-rules.json` - the machine-checkable part of the guide.
5. A lint report for any text, from `scripts/voice_lint.py`.

The guide describes how the company already sounds at its best, sharpened into rules. It is found, then decided. It is not invented from adjectives.

## When To Use And When Not

Use it when:
- Copy from different people or tools sounds like different companies.
- A company starts using AI tools for drafts and needs guardrails.
- Content is about to be translated and the translators have no brief.
- An agency or freelancer needs to be briefed.

Do not use it for:
- Deciding what to say. Positioning and message pillars come from the `positioning-pillars` skill. Voice is how it is said.
- Product terminology and translation term bases. See the `term-rules` skill.
- Visual identity. See the `brand-book-builder` skill.
- Legal review. The claims policy here reduces risk. It does not replace counsel in regulated fields.

## What To Ask Or Find First

Gather evidence before asking questions:

| Collect | Why |
|---|---|
| Five to ten pieces the owner considers "us at our best" | The real voice is in these |
| Three to five pieces that felt wrong, with the reason | The boundaries are in these |
| One or two competitor samples | To find what must sound different |
| A support or sales email written by the founder, unedited | Often the most honest sample |
| The list of languages published or planned | Drives the multilingual chapter |
| Any regulated claims in the industry | Drives the claims policy |

Then ask the questions in `references/voice-interview.md`. Read it before the interview. Six questions are required, the rest are optional.

If there is no writing to study, say so and build a first version from the interview only. Mark it "v0, untested" and plan a review after ten real pieces have been written with it.

## Workflow

### Step 1. Read The Samples And Mark Patterns

For each good sample, note: sentence length, who is the subject ("you" or "we"), how claims are backed, how it opens, how it ends, any recurring words. For each bad sample, note what exactly is wrong. Write the patterns as a list before naming any attribute.

### Step 2. Define Three To Five Voice Attributes

Each attribute has five parts. No part may be skipped.

| Part | Example |
|---|---|
| Name | Plainspoken |
| We are | We say the thing in words a tired person understands the first time. |
| We are not | We are not simplistic. We keep the facts and drop the jargon. |
| How it shows | Short sentences. Common words. One idea per paragraph. |
| Sample line | "Your order ships Tuesday. If it does not, we call you first." |

Test each attribute: could a competitor claim the same word? Almost always yes, so the value is in the "we are not" line and the sample. If two attributes produce the same writing behavior, merge them.

Voice stays fixed. Tone moves. Say that in the guide.

### Step 3. Build The Tone Matrix

List the situations the brand writes in. Default set: home page, product or service page, sales email, proposal, support reply, error or bad news, social post, legal or policy notice. Add the owner's own.

For each situation set:
- Reader state: what the person feels and needs.
- Tone dials: formality, warmth, energy, technical depth, each from 1 to 5.
- One do, one do not.
- One sample sentence.

Bad news gets its own pattern. Default: say what happened, say what is being done, say what will prevent it next time. No blame, no fog.

### Step 4. Fix The Vocabulary

Three lists, each with reasons:

1. Preferred words: the terms the brand uses for its own things, and the plain word chosen where several exist ("client" or "member", "buy" or "purchase").
2. Banned words and phrases, each with a replacement or the instruction "delete". Cover: empty intensifiers, inflated verbs, filler openers, cliches of the industry, words that overpromise, and words the audience finds cold.
3. Jargon policy: which technical terms are fine for which reader, and which internal names never reach a client.

A ban without a replacement gets ignored. Give the writer somewhere to go.

Keep the banned list short enough to remember, about 15 to 40 entries. Put all of them in `style-rules.json`.

### Step 5. Write The Claims Policy

This is the chapter that protects the company. Answer each point in writing:

- Never promised: outcomes that depend on things the company does not control (sales, rankings, approvals, delivery dates set by third parties). List them by name.
- Numbers: every figure has a source and a year, or comes from the company's own records and is labeled as such. A number with no source is not published.
- Superlatives: "best", "leading", "number one", "only" need proof that can be shown on request, or they are not used.
- Guarantees: only what is in the contract.
- Client names, logos and quotes: only with written permission.
- People and process: do not say a person reviewed something if a system produced it. Do not say "AI-powered" or "human-made" unless it is true of that exact thing.
- Comparisons: compare with categories, not with named competitors, unless the facts are documented.
- Unknowns: when something is not known, the copy says so.

Add the review rule: who signs off a new claim before it is published.

### Step 6. Set The Mechanics

Decide each of these and record the choice. Defaults are in brackets.

- Spelling variant per language [one variant per language, stated].
- Person [address the reader as "you", the company as "we"].
- Sentence length [average under 20 words, hard limit 30].
- Paragraph length [four sentences at most on web].
- Active voice [default, passive allowed when the actor is unknown or irrelevant].
- Headings [one case style everywhere: Title Case or sentence case].
- Lists [parallel grammar, no end punctuation on fragments].
- Dashes, exclamation marks, ellipses, ampersands [state allowed or not].
- Numbers [numerals from 10, always numerals with units, one format for dates and currency per locale].
- Capitalization of product and feature names.
- Emoji [state allowed or not, and where].
- Links [describe the destination, never "click here"].

### Step 7. Write The Naming Rules

- The company name: exact spelling, what it is never shortened to, whether it takes "the", how the possessive is formed.
- Product and service names: pattern, capitalization, what is a name and what is a description.
- Rules for new names: who approves, and checks to run (can it be said aloud, does it mean something unfortunate in a target language, is it free to use). Trademark clearance is a legal task. Say so.
- What stays untranslated in other languages, and how names are written in other scripts.

### Step 8. Carry The Voice Into Other Languages

Read `references/multilingual-voice.md`. For each target language record: the form of address and formality, how the attributes shift, what stays in the source language, and who the native reviewer is.

A voice is not translated word for word. The translator needs the intent of each attribute and freedom to reach it by local means. Machine or AI output in a language nobody on the team reads must be reviewed by a native speaker before publication. State this as a rule.

### Step 9. Write Before And After Rewrites

At least six pairs, taken from the company's real drafts where possible. For each: the original, the rewrite, and one line naming the rule applied. Cover at least: a headline, a product paragraph, a sales email opener, a piece of bad news, a call to action, a social post.

### Step 10. Produce The Cheat Sheet And The Prompt Block

- Cheat sheet from `assets/cheat-sheet-template.md`. One page. If it runs over, cut.
- Prompt block from `assets/ai-prompt-block-template.md`. Keep it under about 350 words. AI tools follow short, concrete, positive instructions better than long lists of prohibitions, so lead with what to do and give two sample lines.

### Step 11. Encode And Lint

Copy `assets/style-rules.example.json`, fill it from Steps 4 and 6, then run the linter on real copy:

```
python3 scripts/voice_lint.py draft.md --rules style-rules.json
```

Run it on the guide itself as well. A voice guide that breaks its own rules loses authority.

### Step 12. Test With Fresh Writing

Give the cheat sheet to someone who was not in the room, or use the prompt block in an AI tool, and ask for three short pieces. If the result does not sound right, the guide is unclear. Fix the guide, not the piece.

## Rules That Must Hold

1. Every attribute has a "we are not" line and a sample line.
2. Every banned word has a replacement or the word "delete".
3. Every number in published copy has a source or is labeled as the company's own data.
4. Nothing is promised that the company does not control.
5. The guide follows its own rules.
6. Each target language has a named form of address and a native reviewer, or is listed as an open item.
7. The linter catches mechanics and vocabulary only. It cannot judge tone, truth or warmth. A person reads every piece that matters.

## Scripts

| Script | What it does | Command |
|---|---|---|
| `scripts/voice_lint.py` | Checks one or more text, Markdown or HTML files against a rules JSON: banned words and phrases with replacements, banned characters, wrong spellings of names, sentence and paragraph length, exclamation marks, all-caps words, heading case, repeated words. Prints file, line, column, rule and suggestion. Exit code 1 if any error-level finding. | `python3 scripts/voice_lint.py FILE [FILE ...] --rules style-rules.json [--format text\|json] [--max-findings N]` |

Standard library only. Reads local files. No network access. The rules format is documented in `references/style-rules-format.md`.

## Output Format

```
voice/
  voice-guide.md
  voice-cheat-sheet.md
  voice-prompt.md
  style-rules.json
```

`voice-guide.md` follows the section order of `assets/voice-guide-template.md`.

## Reference Files

- `references/voice-interview.md` - read before the interview. Questions and how to turn answers into attributes.
- `references/multilingual-voice.md` - read at Step 8. Form of address by language, translator brief, review routine.
- `references/style-rules-format.md` - read at Step 11. Every key the linter accepts.
- `references/worked-example.md` - read when unsure how concrete to be. Voice summary for the fictional company Acme Health.
- `assets/voice-guide-template.md`, `assets/cheat-sheet-template.md`, `assets/ai-prompt-block-template.md`, `assets/style-rules.example.json` - templates to fill.

## Final Checklist

- [ ] Three to five attributes, each with all five parts.
- [ ] Tone matrix covers every situation the brand writes in, including bad news.
- [ ] Preferred list, banned list with replacements, jargon policy.
- [ ] Claims policy answers every point in Step 5 and names who approves new claims.
- [ ] Mechanics decided, not left as "be consistent".
- [ ] Naming rules for the company, products and new names.
- [ ] One row per target language: address, formality, untranslated items, reviewer.
- [ ] Six or more before and after pairs.
- [ ] Cheat sheet fits one page. Prompt block is under about 350 words.
- [ ] `voice_lint.py` runs clean on the guide, the cheat sheet and the prompt block.
- [ ] Version, date, owner and change log are present.

## Common Mistakes

- Attributes that every company claims: "professional, friendly, innovative". Without a "we are not" line they guide nothing.
- A banned list of 200 words. Nobody remembers it. Keep it short and let the linter hold the rest.
- Confusing voice with tone, then writing a cheerful apology.
- Rules without samples. Writers copy samples, not rules.
- A claims policy that says "be honest". Name the specific promises that are off limits.
- Translating the guide word for word and expecting the voice to arrive. Formality and address must be decided per language.
- Writing the guide in a voice that breaks it.
- Letting the prompt block grow into the whole guide. Short blocks get followed.
