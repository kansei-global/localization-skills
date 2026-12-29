# Localization Skills: Localization, Brand and Web Operations

Twenty free agent skills for teams that take a product or a website into more than one
language and market. Each skill is a folder with a `SKILL.md` an AI agent can follow, plus
templates and tested helper scripts where they add value.

Created and shared by [Kansei](https://kansei.global). Free to use, change and share.

The skills are generic. They contain no company data and assume nothing about your brand,
your languages or your stack beyond what each skill states.

## The Skills

### Localization And i18n
| Skill | What It Does |
|---|---|
| `i18n-foundation` | Makes a website localization-ready: stable string ids, locale config, URLs per language, hreflang, a build per locale. |
| `translation-kit-html` | Exports content as translation-ready HTML segments and applies the translation back. |
| `pseudo-localization` | Generates pseudo locales that expose hardcoded text and layout breaks before translation. |
| `localization-verify` | Checks that a localized site is complete and safe to publish. |
| `rtl-ltr-bidi` | Makes an interface work in both directions, including mixed-direction text. |
| `multi-script-typography` | Sets type across writing systems: fonts, fallback, line height, expansion, line breaking. |
| `locale-commerce-rules` | Keeps language, currency, tax and formats consistent through one journey per locale. |
| `language-switcher` | Designs and builds an accessible language switcher for two languages or twenty. |
| `multilingual-email-kit` | Produces one email set in several languages from a single source, including RTL email. |
| `sentence-level-tmx` | Builds a sentence-level translation memory from source and translated files. |
| `multilingual-blog-pipeline` | Runs a blog in more than one language with review, stale detection and per-language pages. |
| `term-rules` | Maintains preferred and forbidden terms per language and applies them safely. |

### Brand
| Skill | What It Does |
|---|---|
| `brand-book-builder` | Produces a complete brand book and a design tokens file. |
| `brand-language` | Builds the verbal identity: voice, tone, vocabulary, claims policy. |
| `positioning-pillars` | Works out positioning and three message pillars with proof. |
| `one-pager-system` | A blueprint and print template for a two-sided sales one-pager. |
| `brand-abstract-visuals` | Produces coherent abstract SVG images from brand tokens. |

### Content And Operations
| Skill | What It Does |
|---|---|
| `content-chain-journey-map` | Maps the customer journey and builds a content chain with no dead ends. |
| `ai-site-handbook` | Sets up the written memory an AI agent needs to manage a website across sessions. |
| `evidence-based-qa` | A discipline and scripts for reporting only what was verified. |

## How To Use

### Claude Code

Add this repository as a plugin marketplace, then install the plugin. All twenty skills come
with it.

```
/plugin marketplace add kansei-global/localization-skills
/plugin install localization-skills@kansei
```

On Claude Code 2.1.275 or later, one line does both:

```
/plugin install localization-skills --marketplace kansei-global/localization-skills
```

Name a skill directly with its plugin prefix, for example `/localization-skills:rtl-ltr-bidi`.

### Other Agents And The Claude Apps

Copy the folder of the skill you want into the skills directory of your agent, for example
`~/.claude/skills/` for Claude Code, or upload it as a skill in the Claude apps. The agent
loads a skill when your request matches its description. You can also name it directly:
"use the rtl-ltr-bidi skill on this page".

Scripts need Python 3.9 or later, or Node 18 or later, as stated in each skill. Browser checks
need Playwright. No script sends data over the network.

## License

MIT, copyright Kansei. See `LICENSE`. Free to use, change and share, including in commercial
work. Keep the copyright notice when you redistribute.
