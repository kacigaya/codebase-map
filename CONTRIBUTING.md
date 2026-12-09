# Contributing

## Setup

You need Python 3. There are no dependencies to install.

The skill is in `skills/codebase-map/`. Only this folder is installed by the skills CLI. Tests, docs, and CI stay outside it.

## Run the tests

```sh
python3 -m unittest discover -s tests -v
```

Build the example page into a temporary folder:

```sh
python3 -I skills/codebase-map/build.py skills/codebase-map/example.json -o /tmp/example.html
```

## Rebuild the screenshots

If you change `template.html` or `example.json`, rebuild the screenshots in `docs/images/`. Build into a temporary folder, not the repo:

```sh
out=$(mktemp -d)
python3 -I skills/codebase-map/build.py skills/codebase-map/example.json -o "$out/example.html"
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=760,1500 \
  --screenshot="$PWD/docs/images/example-light.png" "file://$out/example.html"
google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=760,1500 \
  --force-dark-mode --screenshot="$PWD/docs/images/example-dark.png" "file://$out/example.html"
```

Open both images and check them before you commit.

## Rules

- `build.py` and the tests use the Python standard library only.
- Do not change the template to fit one project. A change to `template.html` must help every map.
- If you change the data format, update `build.py` validation, `example.json`, `docs/data-format.md`, and the tests together.
- Keep `SKILL.md` short and in plain English.

Design rules for the template and for demos, from `SKILL.md`:

- **Host theme**: use the `--t-*` tokens for every colour, radius, and font. Never use a fixed colour. See [docs/demos.md](docs/demos.md#tokens).
- **Antislop**: no coloured left stripes, no decorative dots, no uppercase labels with wide letter spacing, no pill shape on every control, no glow, no endless animation. A badge always has text.
- **Accessibility**: native buttons with `aria-pressed`, a radio group for modes, `aria-live` on readouts, a visible focus ring, and no motion under `prefers-reduced-motion`.
