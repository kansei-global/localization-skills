# Id Stability When The Source Changes

The kit is useful only as long as an id means the same thing today as when it was translated. This file says what happens to ids and translations for each kind of change, and how to keep losses small.

## Two Kinds Of Id

| | Explicit id | Derived id |
|---|---|---|
| Where from | `data-l10n-id` on the element, or the key in a strings file | Built by the extractor: `<group>.<kind>.<first-words>.<hash4>` |
| Source text reworded | Id stays. Hash changes. Translation kept, marked `stale`. | Id changes. Old id is an orphan and dropped. New id is `new`. |
| Element moved within the page | No effect. | No effect, as long as it stays in the same group. |
| Element moved to another page or group | No effect. | Group part changes, so the id changes. |
| Tag changed (`h2` to `h3`) | No effect. | Kind part changes, so the id changes. |
| Cost | Someone must name the id and keep names unique. | None. |

Use explicit ids where rewording is likely: headlines, calls to action, pricing lines, script messages. Use derived ids for body text.

## States In A Target Kit

| State | How it arises | Build behaviour | What to do |
|---|---|---|---|
| (none) | Translated from the current source text. | Placed. | Nothing. |
| `new` | The source kit has an id the target kit has no translation for. The content is the source text. | Source text shown, reported as missing. Strict build fails. | Translate. |
| `stale` | The hash stored with the translation differs from the current source hash. | The old translation is placed, reported as stale. Strict build fails. | Review against the new source, update, apply. |
| orphan (not a state, a report line) | A translation exists for an id the source no longer has. | Not used. | Dropped at the next apply. |

The hash in a target kit is the hash of the source text the translation was made from. When a translated file comes back, its hash attribute says which source version the translator saw. A file translated from last month's kit is detected as stale for every unit that changed since, even though it was only just delivered.

A JSON return has no hash. It is taken as translated from the current source. Use JSON returns only for kits exported recently.

## The Loop After A Source Edit

1. `kit_export.py` again. Run `--check` first to see which files changed.
2. `kit_apply.py --locale X --write-delta DIR` for each locale. No `--from` is needed for this re-sync.
3. Read the report: counts of new, stale, orphans.
4. Send the delta kit. It holds only new and stale units, as source text with current hashes.
5. Apply the returned delta with `--from`.
6. Build with `--strict`.

## Reading Large Orphan Counts

A handful of orphans after an edit is normal. Dozens at once mean ids changed for a structural reason:

| Sign | Cause | Fix |
|---|---|---|
| All ids of one page orphaned, same count new | The page was renamed or moved, so its group prefix changed. | Rename the ids in the target kit files with a search and replace on the prefix, then apply. |
| All ids of a section orphaned | A `data-l10n-group` was added, removed or renamed. | Same: replace the group part of the ids in the target kit. |
| Ids of one tag kind orphaned | A tag was changed across the site (`b` to `strong`). | Replace the kind part, or accept retranslation from memory. |
| Protected terms changed | A name was added to or removed from `dnt`. The kit text of every unit with that name changed, so derived ids and all hashes changed. | Settle the `dnt` list before the first export. If it must change later, expect stale units and review them in one batch. |

Before a planned bulk change, apply all pending translations and commit the kits. After it, compare old and new source kits by text: a unit with the same text and a different id is a rename, and its translation can be carried over by rewriting the id in the target kit.

## Small Edits That Should Not Reach Translators

A typo fix in the source changes the hash. For a derived id it also changes the id. If the fix does not touch meaning:

- Explicit id: confirm the old translation still fits, then return it unchanged in a JSON file for that id. Apply stores it with the current hash and the stale mark clears.
- Derived id: copy the old translation to the new id in a JSON file and apply it.

Do this only when you are sure the meaning is the same. A changed number or a changed negation is not a typo.

## What Is Never Done

- An id is not reused for a different string after the old one was removed.
- A target kit is not edited to add or remove ids by hand, except for the rename cases above.
- The source kit is not edited at all. It is generated.
