# [Company Name] Brand Book

Version: [0.1] | Date: [YYYY-MM-DD] | Owner: [role] | Next review: [date]

## Open Items

List everything not yet confirmed. Remove this section only when it is empty.

| # | Item | Who resolves it | By when |
|---|---|---|---|
| 1 | [for example: no reversed logo file] | | |

## 1. Brand Core

**Purpose.** [One sentence.]

**Audience.** [Who the brand speaks to. What they should feel after ten seconds.]

**Personality.**

| We are | We are not | What this means visually |
|---|---|---|
| [attribute] | [its unwanted version] | [one measurable consequence] |
| | | |
| | | |

**Design principle.** [One sentence that settles arguments.]

## 2. Logo

### 2.1 Variants

| Variant | File | Use on | Minimum size (screen / print) |
|---|---|---|---|
| Primary | [path] | Light surfaces | [px] / [mm] |
| Reversed | [path] | Dark surfaces, brand color | |
| Single color | [path] | One-color print, engraving | |
| Icon mark | [path] | Avatars, favicons, tight spaces | |

### 2.2 Clear Space

Unit: [what part of the logo defines the unit]. Keep [number] unit(s) free on every side.

### 2.3 Placement

| Surface | Position | Size |
|---|---|---|
| Web header | | |
| Document cover | | |
| Slide | | |
| Social image | | |

### 2.4 Misuse

Do not: stretch or squash, rotate, recolor outside the palette, add shadows or outlines, place on a busy image without a panel, retype the wordmark, crowd the clear space. [Add brand-specific cases.]

## 3. Color

### 3.1 Primitives

| Name | Hex | Role | Print value |
|---|---|---|---|
| | | | |

### 3.2 Semantic Tokens

| Token | Points to | Use |
|---|---|---|
| surface | | Page background |
| surface-raised | | Cards, panels |
| surface-inverse | | Dark bands |
| text | | Body text |
| text-muted | | Secondary text |
| text-inverse | | Text on dark bands |
| border | | Dividers, inputs |
| accent | | Main action |
| accent-contrast | | Text on accent |
| link | | Text links |
| focus | | Focus ring |
| success / warning / danger / info | | Status |

### 3.3 Allowed Pairs

Paste the output of `contrast_check.py --format md`. Any pair not in this table is not allowed.

| Foreground | Background | Use | Ratio | Required | Result |
|---|---|---|---|---|---|
| | | | | | |

### 3.4 Proportions And Reserved Uses

[About N percent neutrals, N percent primary, N percent accent. The accent is reserved for: ...]

### 3.5 Migration From Old Values

| Old value | Found in | New token |
|---|---|---|
| | | |

## 4. Gradients

[Either "No gradients." or one row per gradient.]

| Name | Definition | Use | Text color on it | Lowest ratio measured |
|---|---|---|---|---|
| | | | | |

Maximum per page or screen: [number].

## 5. Typography

### 5.1 Families And Coverage

| Language | Script | Family | Weights | Coverage confirmed by |
|---|---|---|---|---|
| | | | | |

License: [type, what it covers]. Files: [where they live].

### 5.2 Scale

Base [16 px], ratio [1.25].

| Step | Role | Size | Line height | Weight | Tracking |
|---|---|---|---|---|---|
| | | | | | |

Phone adjustments: [rule].

### 5.3 Rules

- Maximum line length: [characters].
- Minimum sizes: web [px], print [pt], slides [pt].
- Emphasis: [per script].
- Fallback stack: [stack]. Office stand-in font: [name].

## 6. Imagery

- Subjects: [what appears].
- Treatment: [light, color, crop].
- Never: [three items].

## 7. Icons

Style: [outline or solid]. Stroke: [px]. Corners: [round or square]. Grid: [px]. Source: [set or drawn to these rules]. Directional icons are mirrored for right-to-left languages: [yes or not applicable].

## 8. Layout

- Spacing scale: [values].
- Grid: web [columns, gutter], document [margins], slide [safe area].
- Radius: [values]. Border: [weight]. Shadow: [levels].
- Density: [rule].

## 9. Do And Do Not

| Do | Do not | Why |
|---|---|---|
| | | |

## 10. Applications

### 10.1 Web

[Background token, text token, accent use, type steps for h1 and body, logo variant, one thing to avoid.]

### 10.2 Slides

[Canvas size, title and body steps, logo position, maximum words per slide.]

### 10.3 Social Image

[Canvas sizes, safe area, minimum text size, logo variant.]

### 10.4 Documents

[Page size, margins, heading and body steps, header and footer.]

### 10.5 [Other Surface]

## 11. Tokens

Files: `tokens.css`, `tokens.json`. Source: `palette.json`. Rebuild with `build_tokens.py` after every change.

## 12. Change Log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 0.1 | | First draft | |
