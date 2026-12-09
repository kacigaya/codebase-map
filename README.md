<img src="assets/icon.svg" width="64" height="64" alt="">

# codebase-map

[![skills.sh](https://skills.sh/b/<owner>/codebase-map)](https://skills.sh/<owner>/codebase-map)

An agent skill that explains a codebase as one interactive HTML page. The agent scans the repo with parallel subagents, cuts it into 3 to 6 steps, and gives each part a verdict that answers your question, such as "Port" or "Breaks rules". Select a part to see what it does, what to do with it, and its source files.

![A codebase map of an example app, in light mode](docs/images/example-light.png)

## Install

Install with the [skills CLI](https://github.com/vercel-labs/skills). It needs Node.js 22.20 or later.

```sh
npx skills add <owner>/codebase-map
```

This installs the skill into the current project. Add `-g` to install it for your user in all projects:

```sh
npx skills add <owner>/codebase-map -g
```

To install by hand, clone the repo and link the skill folder into each agent's skills folder:

```sh
git clone https://github.com/<owner>/codebase-map.git ~/src/codebase-map
mkdir -p ~/.agents/skills ~/.claude/skills ~/.codex/skills
ln -s ~/src/codebase-map/skills/codebase-map ~/.agents/skills/codebase-map
ln -s ~/src/codebase-map/skills/codebase-map ~/.claude/skills/codebase-map
ln -s ~/src/codebase-map/skills/codebase-map ~/.codex/skills/codebase-map
```

The skill needs Python 3 to build the page. It has no other dependencies.

## Usage

Ask your agent:

- "Map this repo."
- "Map `<path or git URL>` for porting into this project."
- "Explain this codebase with an interactive HTML."

The agent asks only for what it cannot infer: the source, an optional target project, and the question the page must answer.

## How it works

1. **Scan.** The agent cuts the source into 6 to 10 slices and scans them in parallel with the smallest fast model. It reads the code itself for every claim that decides a verdict.
2. **Data.** The agent writes the findings to a data JSON file: steps, verdicts, parts, and an optional plan.
3. **Build.** `build.py` checks the data and fills `template.html`. The output is one self-contained HTML file with the fonts embedded.
4. **Page.** The agent shows the page, or gives you its path.

The agent can also add demos: small interactive sections that run a JavaScript port of a key algorithm.

## Compatibility

- **T3 Code**: the page renders inline in the chat and uses the host theme.
- **Claude Code, Codex, and other agents**: the page is a local file. Open it in a browser. It has its own light and dark colours and follows the system setting.

The skill uses parallel subagents when the agent has them. Without them, the agent scans the slices one after another.

## Docs

- [Data format](docs/data-format.md): every field of the data JSON.
- [Writing demos](docs/demos.md): the `--sections` file, CSS classes, and tokens.
- [SKILL.md](skills/codebase-map/SKILL.md): the instructions the agent follows.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits and licences

- Code: [MIT](LICENSE).
- Font: [Allo](https://allo.joshpuckett.me/) by Josh Puckett, under the SIL Open Font License 1.1. See [`skills/codebase-map/fonts/OFL.txt`](skills/codebase-map/fonts/OFL.txt).
- Style: the template's CSS recreates component recipes from [coss ui](https://coss.com/ui) in plain CSS. coss ui is under the [MIT License](https://github.com/cosscom/ui/blob/main/LICENSE), Copyright (c) 2025 coss.com and Origin UI.
