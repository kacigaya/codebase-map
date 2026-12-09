# Writing demos

A demo is an interactive section under the map. It lets the reader try an algorithm from the source, such as a scoring rule or a selection model. Add a demo only if the reader must understand the algorithm to decide.

## The sections file

Write all demos in one HTML file. It holds only `<section>`, `<style>`, and `<script>` blocks, with no `<html>`, `<head>`, or `<body>`.

```sh
python3 -I skills/codebase-map/build.py map-data.json -o map.html --sections demos.html
```

`build.py` splits the file into three parts:

| Block | Goes to |
|---|---|
| The content of each `<style>` block | The end of the template's `<style>` element in `<head>`. Attributes on the `<style>` tag are dropped. |
| Each `<script>` block, with its tag | After the template's script, before `</body>`. |
| Everything else | Between the map and the plan. |

Demo scripts run after the map is built. The global `DATA` holds the parsed data file.

## Minimal demo

```html
<section aria-labelledby="h-score">
  <h2 id="h-score">How a song is scored</h2>
  <p class="hint">This demo is a JavaScript port of <code>score.ts</code>, not the original code.</p>
  <div class="bar">
    <div class="seg" role="radiogroup" aria-label="Scoring mode">
      <label class="seg-item"><input type="radio" name="mode" value="source" checked>Source</label>
      <label class="seg-item"><input type="radio" name="mode" value="target">Target</label>
    </div>
    <span class="spacer"></span>
    <button type="button" class="btn sm" id="score-reset">Reset</button>
  </div>
  <div class="readout">
    <div class="card box"><div class="k">Result</div><output id="score-out" aria-live="polite"></output></div>
    <div class="card box"><div class="k">Why</div><output id="score-why" aria-live="polite"></output></div>
  </div>
  <p class="kbd">Tab moves between controls. Arrow keys change the mode.</p>
</section>
<style>
#score-out { color: var(--t-foreground); }
</style>
<script>
(() => {
  const out = document.getElementById('score-out');
  const update = () => { out.textContent = document.querySelector('input[name=mode]:checked').value; };
  document.querySelectorAll('input[name=mode]').forEach(r => r.addEventListener('change', update));
  document.fonts.ready.then(update);
})();
</script>
```

## Rules

- Port the real algorithm to JavaScript line by line and keep its constants. Say on the page that the demo is a port.
- If the target does it differently, add a mode switch: a radio group of `label.seg-item` with an `<input type="radio">` inside `.seg`.
- Show why the algorithm chose its result in a `.card.box` with a `.k` title and an `<output aria-live="polite">`.
- Give every pointer action a keyboard equivalent and name the keys on the page in `.kbd`.
- If you measure text, do it after the fonts load: `document.fonts.ready.then(rebuild)`.
- Wrap each script in a function, so its names do not collide with the template.
- Use native `<button>` elements. A toggle button sets `aria-pressed`.
- Respect `prefers-reduced-motion`.

## CSS classes

| Class | Use |
|---|---|
| `.btn` | Button, 32 px high. `aria-pressed="true"` shows the on state. |
| `.btn.sm` | Small button, 28 px high. |
| `.seg` | Segmented control container. |
| `.seg-item` | One segment. It is on if `aria-pressed="true"` or if its radio input is checked. `.count` inside it shows a number. |
| `.badge.success`, `.warning`, `.info`, `.destructive`, `.neutral` | Short status label. A badge always has text. |
| `.card` | Bordered surface with the card background. |
| `.bar` | Row of controls that wraps. `.spacer` inside it pushes the next items to the right. |
| `.readout` | Two-column grid of boxes. It becomes one column under 560 px. |
| `.box` | Padding for a card in a readout. `.k` is its title; `output` inside it is monospace. |
| `.kbd` | Keyboard help text. |
| `.hint` | Muted paragraph under a heading. |
| `code`, `.mono` | Monospace text. |

`section`, `h2`, `h3`, and `p` already have the page spacing and type sizes.

## Tokens

Use these custom properties for every colour, radius, and font. Never use a fixed colour. Each `--t-*` token takes the host theme variable of the same name without the `t-` prefix, such as `--background`, when the host sets it. If not, it uses a built-in light or dark value from `prefers-color-scheme`.

| Token | Use |
|---|---|
| `--t-background` | Page background. |
| `--t-foreground` | Main text. |
| `--t-card` | Card background. |
| `--t-border` | Borders. |
| `--t-muted` | Subtle fills, such as the segmented control track. |
| `--t-muted-foreground` | Secondary text. |
| `--t-secondary` | Pressed button fill. |
| `--t-success`, `--t-warning`, `--t-info`, `--t-destructive` | Tone colours. |
| `--t-ring` | Focus ring. |
| `--t-code-background` | Code background. |
| `--t-radius` | Base radius. |
| `--t-font-sans` | Host sans-serif font. |
| `--t-font-mono` | Monospace font. |

The template also defines these, from the tokens above:

| Property | Value |
|---|---|
| `--font-ui` | Allo, then `--t-font-sans`. Without fonts (`--no-fonts`), only `--t-font-sans`. |
| `--r-sm`, `--r-md`, `--r-lg`, `--r-xl` | `--t-radius` minus 4 px, minus 2 px, equal, plus 4 px. |
| `--shadow-xs` | The small card shadow. |

To tint a colour, mix it with a token: `color-mix(in oklab, var(--t-info) 12%, transparent)`.

## Style rules

- No lines between individual parts. No coloured left stripes, decorative dots, glow, or endless animation.
- No uppercase labels with wide letter spacing. No pill shape on every control.
- Keep a visible focus ring. The template sets one on buttons and on elements with `tabindex`.
