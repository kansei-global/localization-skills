# TMX 1.4 Format Notes

TMX (Translation Memory eXchange) is an XML format for moving translation memories between tools. Version 1.4 is the one almost every CAT tool and translation management system reads.

## Skeleton

```xml
<?xml version="1.0" encoding="UTF-8"?>
<tmx version="1.4">
<header creationtool="build_tmx" creationtoolversion="1.0" segtype="sentence"
        o-tmf="html" adminlang="en" srclang="en-US" datatype="html"
        creationdate="20270301T101500Z"/>
<body>
<tu tuid="hero.body#2" creationdate="20270301T101500Z">
  <prop type="x-document">home.html</prop>
  <tuv xml:lang="en-US"><seg>It weighs 1.4 kg.</seg></tuv>
  <tuv xml:lang="de-DE"><seg>Es wiegt 1,4 kg.</seg></tuv>
</tu>
</body>
</tmx>
```

## Header Attributes

| Attribute | Meaning | What the script writes |
|---|---|---|
| `creationtool`, `creationtoolversion` | What made the file | `build_tmx`, `1.0` |
| `segtype` | Segment level: `sentence`, `paragraph`, `block`, `phrase` | `sentence` |
| `o-tmf` | Original format of the memory | `html` or `json` |
| `adminlang` | Language of notes and properties | `en` |
| `srclang` | Source language of the memory | Your `--src-lang` |
| `datatype` | Type of data the segments came from | `html` or `plaintext` |
| `creationdate` | UTC timestamp, `YYYYMMDDThhmmssZ` | Time of the run |

## Translation Unit

- `<tu>`: one unit. `tuid` is an identifier. The script uses `<unit id>#<sentence number>` or `<unit id>#all` for a whole unit.
- `<tuv xml:lang="...">`: one language variant. The script writes two per unit, source first.
- `<seg>`: the text, with inline elements.
- `<prop type="x-...">`: custom properties. Tools show or ignore them. The script writes:
  - `x-document`: the file the unit came from.
  - `x-occurrences`: how many times the identical pair appeared, when more than once.
  - `x-conflict`: `yes` when the same source text has another target elsewhere.

## Inline Elements

Markup inside a segment must not be plain text. TMX wraps the original code in inline elements:

| Element | Use | Example for `<b>text</b>` or `<br>` |
|---|---|---|
| `<bpt i="1" type="b">` | Begin of a paired tag | `<bpt i="1" type="b">&lt;b&gt;</bpt>` |
| `<ept i="1">` | End of the pair with the same `i` | `<ept i="1">&lt;/b&gt;</ept>` |
| `<ph x="1" type="br">` | Standalone code | `<ph x="1" type="br">&lt;br&gt;</ph>` |
| `<it x="1" pos="begin">` | Isolated half of a pair, when the other half is in another segment | `<it x="1" pos="begin" type="a">&lt;a href="/x"&gt;</it>` |

A full segment:

```xml
<seg>Read <bpt i="1" type="a">&lt;a href="/guide"&gt;</bpt>the guide<ept i="1">&lt;/a&gt;</ept>.</seg>
```

Numbers in `i` and `x` restart in every segment. The same tag gets the same number in source and target when tags appear in the same order. When a translator reorders tags, numbers may differ between the two sides. Tools handle this, sometimes with a lower match score.

## Escaping

- Text content: `&`, `<`, `>` are escaped once for XML.
- The script first turns HTML entities in the content (`&nbsp;`, `&eacute;`, `&amp;`) into real characters, then escapes for XML. This avoids double escaping.
- Inside inline elements, the original tag is escaped text (`&lt;b&gt;`).

## Language Codes

`xml:lang` takes BCP 47 tags: language, optional script, optional region, joined by hyphens. Examples: `en-US`, `en-GB`, `de-DE`, `fr-CA`, `pt-BR`, `he-IL`, `ar-SA`, `zh-Hans`, `zh-Hant-TW`, `sr-Latn-RS`.

Matching is tool-specific. Some tools treat `en` and `en-US` as different languages on import. Use the exact code of the receiving project.

## If A Tool Rejects The File

| Symptom | Likely cause | Check |
|---|---|---|
| Zero units imported, no error | Language codes do not match the project | Compare `xml:lang` values with the project's pair |
| XML error on import | File was edited by hand or cut during transfer | Regenerate. The script validates before writing |
| Tags shown as text | Tool option "import tags as text", or the file was produced by another process | Check import options |
| Garbled characters | File was re-saved in another encoding | Keep UTF-8, transfer as a file, not pasted text |
| Many near-duplicates | Sentence and whole units both imported into a sentence-only project | Regenerate with `--no-whole-units` |
