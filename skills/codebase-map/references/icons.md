# Icons

How to draw a simple icon for a map page or a demo, and the rules behind the project logo. Draw icons by hand as inline SVG. Never paste path data from an icon library: it is licensed, and it brings that library's style.

## When to add one

- Add an icon only if it helps the reader recognise something faster: a file, a folder, a pass or fail result, a warning.
- An icon never replaces text. A badge always has text; an icon can sit beside it.
- Do not add icons to fill space or to decorate headings.
- The template already draws one icon: the arrow between steps.

## Rules

Values are in viewBox units. One unit is one CSS pixel at the display size.

| Trait | Rule |
|---|---|
| Canvas | `viewBox="0 0 16 16"`, shown at 16 px beside 14 px text. For a larger icon, draw it again at its own size; do not scale a 16 px drawing. |
| Live area | 1.75 to 14.25. Circles and points can reach 1.5. |
| Construction | Stroked paths. `fill="none"` on the `<svg>`. |
| Weight | `stroke-width="1.5"`. The step arrow uses 1.6 on its taller canvas. |
| Ends and corners | `stroke-linecap="round"`, `stroke-linejoin="round"`. Outer corners have a radius of 0.75 to 1. |
| Colour | `currentColor` only. Set the colour with CSS on the icon or its parent, from a `--t-*` token: `color: var(--t-muted-foreground)`. A second tone is `currentColor` at an opacity, such as `stroke-opacity="0.5"`. |
| Gaps | At least 1 unit between separate strokes, measured from the edge of each stroke, caps included. |
| Detail | One or two parts. A dot is a filled circle (`fill="currentColor" stroke="none"`, radius 0.9). |
| Open lines | Every path that is not a closed body sets `fill="none"`, so a CSS `fill` never fills it. |

## Markup

- An icon beside text gets `aria-hidden="true"`.
- An icon-only button gets an `aria-label`, and the icon inside it gets `aria-hidden="true"`.
- Do not use `id`, `<mask>`, `<clipPath>`, `<pattern>`, `<filter>`, or gradients. IDs repeat when an icon appears twice. Make a cut-out with a compound path and `fill-rule="evenodd"`.
- Do not set `stroke-width` from CSS. The gaps were drawn for the width in the file.
- Use one `.ico` rule for size and alignment:

```css
.ico { width: 16px; height: 16px; flex: none; vertical-align: -3px; }
```

## Examples

These follow the rules above. Copy the construction, not the shapes, when you draw something else.

File: a closed body with a folded corner drawn as an open line.

```html
<svg class="ico" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M4.25 1.75H9.25L12.5 5V13.5A.75.75 0 0 1 11.75 14.25H4.25A.75.75 0 0 1 3.5 13.5V2.5A.75.75 0 0 1 4.25 1.75Z"/>
  <path d="M9.25 1.75V5H12.5" fill="none"/>
</svg>
```

Folder: one closed body.

```html
<svg class="ico" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M1.75 4A1 1 0 0 1 2.75 3H6.25L7.75 4.5H13.25A1 1 0 0 1 14.25 5.5V12A1 1 0 0 1 13.25 13H2.75A1 1 0 0 1 1.75 12Z"/>
</svg>
```

Check: an open line, no body.

```html
<svg class="ico" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M3 8.5 6.5 12 13 4.5" fill="none"/>
</svg>
```

Warning: a body, a line, and a dot, with a 1-unit gap between the line's cap and the dot.

```html
<svg class="ico" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
  <path d="M7.13 2.5A1 1 0 0 1 8.87 2.5L14.38 12.25A1 1 0 0 1 13.51 13.75H2.49A1 1 0 0 1 1.62 12.25Z"/>
  <path d="M8 5.75V8.5" fill="none"/>
  <circle cx="8" cy="11.25" r=".9" fill="currentColor" stroke="none"/>
</svg>
```

Tone an icon with the verdict colours: `<span style="color: var(--t-success)">` around a check, `var(--t-warning)` around a warning.

## Check

Look at every icon rendered, at its display size, in both themes. With the T3 Code preview, check dark and light. Without it, open the built page in a browser with the system set to light and then dark. Check that:

- you can name the icon without its label,
- it looks as heavy as the text beside it,
- no gap has closed up,
- it has the same weight, caps, and corners as the other icons on the page.

## The project logo

The repository logo (`assets/icon.svg` in the codebase-map repo) is a mark, not a UI icon. It is shown through `<img>` in the README, where `currentColor` draws black, so it uses fixed colours. It draws the map page in miniature: two steps of cards with an arrow between them, and a verdict badge on each card.

| Trait | Rule |
|---|---|
| Canvas | `0 0 64 64`, shown at 64 px and 140 px; checked at 32 px. |
| Tile | Full canvas, `rx` 14, the template's `--r-xl`. Fill `#161616`, the template's dark background. A 1-unit inner edge of `#ffffff` at 0.1 opacity, the dark border, keeps the tile visible on GitHub's dark theme. |
| Live area | 10 to 54 on both axes. Card gap 4. |
| Cards | `#ffffff` at 0.16 opacity, `rx` 3, height 15. Top row: 3 cards, 12 wide. Bottom row: 2 cards, 20 wide. |
| Badges | `rx` 1.5, height 4, inset 3 from the card's left edge and 8 from its top. Info `#3b82f6`, warning `#f59e0b`, destructive `#ef4444`, success `#10b981`. |
| Arrow | Stroke 2, round caps and joins, `#ffffff` at 0.7 opacity, centred in the 14-unit gap between the rows. |

Decisions:

- Chosen over a grid with a detail panel and over a folded paper map. The folded map looked like a generic maps app.
- No letters. The old "CM" placeholder blurred at small sizes and said nothing about the product.
