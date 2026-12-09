# Icons

## Origin

One mark: the project logo, `assets/icon.svg`. It draws the map page in miniature: two steps of cards with an arrow between them, and a verdict badge on each card. Colours, radii and the card border come from `skills/codebase-map/template.html` (dark theme values).

## Rules

- Canvas: `0 0 64 64`. Tile: full canvas, `rx` 14, the template's `--r-xl` at its default radius.
- Tile fill `#161616` (template dark `--t-background`), with an inner 1-unit edge of `#ffffff` at 0.1 opacity (template dark `--t-border`). The edge keeps the tile visible on GitHub's dark background.
- Live area: 10 to 54 on both axes. Card gap 4.
- Cards: `#ffffff` at 0.16 opacity, `rx` 3, height 15. The top row has 3 cards 12 wide; the bottom row has 2 cards 20 wide.
- Badges: `rx` 1.5, height 4, inset 3 from the card's left edge and 8 from its top. Fills are the template tones: info `#3b82f6`, warning `#f59e0b`, destructive `#ef4444`, success `#10b981`.
- Arrow: stroke 2, round caps and joins, `#ffffff` at 0.7 opacity, centred in the 14-unit gap between rows.
- Fixed colours, not `currentColor`: the logo is shown through `<img>` in the README, where `currentColor` draws black.

## Sizes

Shown at 64 px in the README. Checked at 32 px: badges and gaps stay open, and the arrow reads as a connector, not a shape.

## Decisions

- Picked over a grid with a detail panel and over a folded paper map. The folded map read as a generic maps app.
- No letters: the old placeholder "CM" text blurred at small sizes and said nothing about the product.

## Neighbors

None. Render new marks beside `assets/icon.svg`.
