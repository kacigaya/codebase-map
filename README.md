<p align="center">
  <img src="assets/icon.svg" alt="codebase-map logo" width="140">
</p>

<h1 align="center">codebase-map</h1>

<p align="center">
  <strong>Agent skill that explains a codebase as one interactive HTML page.</strong><br>
  <em>Scan a repo with parallel subagents, then decide what to keep, port, or leave out.</em>
</p>

<p align="center">
  <a href="#install"><img alt="Agent Skill for skills.sh" src="https://shieldcn.dev/badge/Agent_Skill-skills.sh-171717.svg?variant=secondary&amp;logo=vercel"></a>
  <a href="https://www.python.org"><img alt="Python 3" src="https://shieldcn.dev/badge/Python-3-3776ab.svg?variant=secondary&amp;logo=python"></a>
  <a href="https://nodejs.org"><img alt="Node.js 22.20+" src="https://shieldcn.dev/badge/Node.js-22.20%2B-5fa04e.svg?variant=secondary&amp;logo=nodedotjs"></a>
  <a href="https://github.com/kacigaya/codebase-map/blob/main/LICENSE"><img alt="MIT License" src="https://shieldcn.dev/github/license/kacigaya/codebase-map.svg?variant=secondary"></a>
</p>

<p align="center">
  <a href="https://kacigaya.github.io/codebase-map/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://shieldcn.dev/badge/Open_the_live_example-%E2%86%92.svg?variant=default&amp;size=default&amp;logo=ri:RiGlobalLine&amp;mode=dark">
      <img alt="Open the live example" src="https://shieldcn.dev/badge/Open_the_live_example-%E2%86%92.svg?variant=default&amp;size=default&amp;logo=ri:RiGlobalLine&amp;mode=light">
    </picture>
  </a>
</p>

## Install

```bash
npx skills add kacigaya/codebase-map      # this project
npx skills add kacigaya/codebase-map -g   # all projects
```

The [skills CLI](https://github.com/vercel-labs/skills) needs Node.js 22.20 or later. It installs
only `skills/codebase-map/`. To install by hand, clone the repo and link that folder into each
agent's skills folder:

```bash
git clone https://github.com/kacigaya/codebase-map.git ~/src/codebase-map
mkdir -p ~/.agents/skills ~/.claude/skills ~/.codex/skills
ln -s ~/src/codebase-map/skills/codebase-map ~/.agents/skills/codebase-map
ln -s ~/src/codebase-map/skills/codebase-map ~/.claude/skills/codebase-map
ln -s ~/src/codebase-map/skills/codebase-map ~/.codex/skills/codebase-map
```

The skill needs Python 3 to build the page. It has no other dependencies.

## What it does

| Part of the page   | Shows                                                                                 |
| ------------------ | ------------------------------------------------------------------------------------- |
| **Steps**          | 3 to 6 rows in flow order, such as "Receive a request" and "Store the data"            |
| **Parts**          | 12 to 20 cards, one for each piece of the code, at most 6 for each step               |
| **Verdicts**       | A badge on each card that answers your question, such as "Port" or "Breaks rules"      |
| **Filter**         | One button for each verdict, with a count; select one to hide the other parts          |
| **Detail panel**   | What the selected part does, what to do with it, the target file, and the source lines |
| **Key code**       | Optional source lines in the detail panel, with syntax colours and a Copy button        |
| **Plan**           | Optional ordered next steps under the map                                             |
| **Demos**          | Optional interactive sections that run a JavaScript port of a key algorithm            |

The question decides the verdicts. With a target project, verdicts are about porting: "Port",
"Port the idea", "Target has it", "Breaks rules". Without one, the agent picks verdicts such as
"Core", "Support", "Risk", or "Dead code".

## Usage

Ask your agent:

- "Map this repo."
- "Map `<path or git URL>` for porting into this project."
- "Explain this codebase with an interactive HTML."

The agent asks only for what it cannot infer: the source, an optional target project, and the
question the page must answer.

## How it works

1. **Scan.** The agent cuts the source into 6 to 10 slices of 200 to 1600 lines and scans them in
   parallel with the smallest fast model. A git URL is cloned shallow and read as data, never run.
2. **Verify.** The agent reads the code itself for every demonstrated algorithm, every `file:line`
   reference, and every claim that decides a "Breaks rules" verdict.
3. **Write the data.** The findings go into one JSON file: steps, verdicts, parts, and an optional plan.
4. **Build.** `build.py` validates the data, lists every error at once, and fills `template.html`.
   The output is one self-contained HTML file with the fonts embedded.
5. **Show.** The agent previews the page in both themes, or gives you its path.

The page takes the host's theme variables when they exist and its own light and dark colours when
they do not. In T3 Code it renders inline in the chat. In Claude Code, Codex, and other agents it is
a local file that you open in a browser. Without a subagent tool, the agent scans the slices one
after another.

## Develop

```bash
python3 -m unittest discover -s tests -v                   # build, validation, escaping, sections, fonts
python3 -I skills/codebase-map/scripts/build.py \
  skills/codebase-map/assets/example.json -o /tmp/example.html   # build the example page
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules and for how to rebuild the screenshots.

## Layout

```text
skills/codebase-map/        installed by the skills CLI
  SKILL.md                  the instructions the agent follows
  scripts/build.py          validates the data and builds the page (standard library only)
  assets/template.html      the page: plain CSS and JavaScript, no framework
  assets/example.json       placeholder data that shows the format
  assets/fonts/             Allo, with its licence
  references/data-format.md every field of the data JSON
  references/demos.md       demo sections, the CSS classes, and the --t-* tokens
  references/icons.md       how to draw simple icons, and the logo rules
tests/                      validation, </script> escaping, --sections, --no-fonts
docs/images/                screenshots of the example page
```

The agent reads a file in `references/` only when a step in `SKILL.md` needs it.

## Limits

Subagents can be wrong. The agent verifies the claims that decide a verdict, but other text on the
page is a summary, not a proof. The skill never runs the scanned code, so it does not test runtime
behaviour. The page is a local file: the skill never publishes or uploads it. Pointer actions in
demos are not checked automatically.

## Credits and licences

- Code: [MIT](LICENSE).
- Font: [Allo](https://allo.joshpuckett.me/) by Josh Puckett, under the SIL Open Font License 1.1.
  See [`OFL.txt`](skills/codebase-map/assets/fonts/OFL.txt).
- Style: the template's CSS recreates component recipes from [coss ui](https://coss.com/ui) in
  plain CSS. coss ui is under the [MIT License](https://github.com/cosscom/ui/blob/main/LICENSE),
  Copyright (c) 2025 coss.com and Origin UI.
