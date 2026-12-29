# Unit Convention

One convention is shared by the localization skills of this pack (`i18n-foundation`, `translation-kit-html`, `pseudo-localization`, `localization-verify`). A file written by one is read by the others.

## Unit

A unit is the smallest piece that is translated as a whole.

| Type | What it is | Example in the source |
|---|---|---|
| `text` | Inner HTML of the lowest element that has its own text. Inline tags inside it travel with it. | `<p>Order before <strong>31 March</strong>.</p>` |
| `attr` | One attribute value: `alt`, `title`, `placeholder`, `aria-label`, `aria-description`, `label`, the `value` of a submit or button input, the `content` of description, Open Graph and Twitter meta tags. | `<img alt="A wrench on a workbench">` |
| `js` | One entry of a flat JSON strings file used by scripts. | `"cart.total": "Total: {amount}"` |

How the extractor picks text units:

1. It walks the page from the top. An element whose own text (not the text of its children) holds a letter becomes a unit. Its children are not visited.
2. An element with `data-l10n-id` becomes a unit even when all its text is inside a child.
3. `script`, `style`, `template`, `code`, `pre`, `kbd`, `samp`, `var` and anything with `translate="no"`, class `notranslate` or `data-l10n-skip` is not visited.
4. Text that consists only of protected parts (a product name, a price, an email address) is not a unit.
5. Attributes of elements inside a text unit are part of that unit. Attributes of all other elements are units of their own.

A unit that contains block elements means loose text sits next to paragraphs. The export warns. Wrap the loose text in its own element.

## Id

| Kind | Form | Behaviour when the source text changes |
|---|---|---|
| Explicit | The value of `data-l10n-id` on the element, for example `hero.title`. Attribute units of that element: `hero.title@alt`. Script strings always have explicit ids (their JSON keys). | The id stays. The translation is kept and marked `stale` until it is updated. |
| Derived | `<group>.<kind>.<first-words>.<hash4>`, for example `home.li.spare-parts-for-ten.ffe0`. A second identical unit in the same page and group gets `.2`. | The id changes. The old id becomes an orphan and is dropped, the new id is untranslated. |

- `group` is the page key (`index.html` gives `home`, `pricing/index.html` gives `pricing`), or the page key plus the `data-l10n-group` of an ancestor (`home-hero`), or the bare group name when it starts with `shared` (`shared-nav`). Shared groups give the same id on every page.
- `kind` is the tag name for text units and the attribute name for attribute units (`alt`, `meta-description`).
- `first-words` are up to four words of the source text. They make ids readable. They are not a key.
- `hash4` is four hex characters of the kind and the source text.

Rules: an id is never reused for another meaning. The same explicit id on two pages must carry the same text. Use explicit ids for strings that marketing rewrites often.

## Hash

`data-l10n-hash` holds 8 hex characters of SHA-1 over the unit's source text in kit form. In the kit of a target locale it is the hash of the source text the translation was made from. When it differs from the current source hash, the translation is stale.

## Kit

A kit is a folder per locale: `l10n/en/`, `l10n/de/`, `l10n/ar/`. Each file covers one group and is a complete HTML document, so it opens in a browser and in any tool that reads HTML. File names are `<group>.<locale>.html`. Readers ignore file names and go by id.

```html
<div class="u" data-l10n-id="home-hero.a.see-prices.cea1" data-l10n-type="text"
     data-l10n-hash="0591d19a" data-l10n-note="Link (a.btn)">See prices <i class="l10n-ph" data-ph="1" translate="no"></i></div>
```

| Attribute | Meaning |
|---|---|
| `class="u"` | Marks a unit. |
| `data-l10n-id` | The id. Never changed by a translator. |
| `data-l10n-type` | `text`, `attr` or `js`. Attribute and script units must not contain tags. |
| `data-l10n-hash` | Hash of the source text the content belongs to. |
| `data-l10n-note` | Context for the translator: what the string is, where it shows, limits. |
| `data-l10n-state` | Only in target kits. `new`: not translated yet, content is the source text. `stale`: translated from an older source text. Absent: translated and current. |

## Protected Parts Inside A Unit

| Markup | Meaning | Rule |
|---|---|---|
| `<span class="l10n-dnt" translate="no">Northwind Tools</span>` | Do not translate: names from the `dnt` list, placeholders, URLs, email addresses. | The text must come back unchanged. It may move within the sentence. |
| `<i class="l10n-ph" data-ph="1" translate="no"></i>` | An inline graphic or code block (`svg`, `script`, `style`, `math`) taken out of the text. | Each number must come back exactly once. It may move. |
| Inline tags (`<a>`, `<strong>`, `<br>`) | Part of the unit. | Keep them around the matching words. Attributes such as `href` are not changed. |

Placeholders recognised everywhere: `{name}`, `{{name}}`, `${name}`, `%s`, `%d`, `%1$s`, `%(name)s`.

## Plural Forms

A counted script string is a set of ids with the same base and a plural category as ending: `cart.items.one`, `cart.items.other`. The categories are those of Unicode CLDR: `zero`, `one`, `two`, `few`, `many`, `other`. The source language supplies the forms it has. A target kit may add the forms its language needs (`cart.items.few`) and they are kept. A plural form may leave a placeholder out ("one item" for `{n} item`). It may not add one.

## Life Of A Unit

1. Export writes it to the source kit with id, hash and note.
2. Translation fills the same `div` in the kit of the target locale.
3. Apply checks it (placeholders, protected parts, markers, no script) and stores it with the hash of the source it was made from.
4. Build finds the unit again in the source page with the same extractor and puts the translation in its place.
5. When the source changes, export changes the hash. Apply marks the translation `stale` (explicit id) or reports an orphan and a new unit (derived id).
