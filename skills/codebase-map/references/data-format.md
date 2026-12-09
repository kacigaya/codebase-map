# Data format

`build.py` reads one JSON file and fills `template.html` with it. This page lists every field. [`assets/example.json`](../assets/example.json) shows a complete file. Paths on this page are relative to the skill folder.

```sh
python3 -I scripts/build.py map-data.json -o map.html
```

## Validation

`build.py` checks the whole file before it writes anything. It prints every error it finds, then exits with a non-zero status:

```text
invalid data:
- verdict 'port': tone must be one of success, warning, info, destructive, neutral
- part 'router': step must be an index from 0 to 3
```

Warnings do not stop the build. `build.py` prints a warning when a step has more than 6 parts or the map has more than 20 parts.

## Top level

The top level must be an object.

| Field | Type | Required | Rule |
|---|---|---|---|
| `title` | string | yes | Page title and `<h1>`. Name the source and the question. |
| `lead` | string | yes | One or two sentences under the title. |
| `steps` | list of strings | yes | 3 to 6 step names in flow order, each a short action, such as "Receive a request". Every step must have at least one part. |
| `verdicts` | list of objects | yes | 2 to 5 verdicts. See [Verdict](#verdict). |
| `parts` | list of objects | yes | 12 to 20 parts, at most 6 per step. See [Part](#part). |
| `initial` | string | no | The `id` of the part that opens first. If it is missing, the first part opens. |
| `labels` | object | no | Replaces the four row labels of the detail panel. See [Labels](#labels). |
| `plan` | object | no | An ordered list of next steps under the map. See [Plan](#plan). |
| `mapTitle` | string | no | Heading of the map. Default: "How it works". |
| `mapHint` | string | no | Text under the map heading. Default: "Each row is one step. Select a part to see what it does." |

`title`, `lead`, `steps`, `verdicts`, and `parts` must not be empty. The counts 3 to 6, 2 to 5, and 12 to 20 are guidelines from `SKILL.md`; `build.py` only warns above 6 parts per step and above 20 parts.

## Verdict

A verdict is a badge on each part. It answers the question of the map, such as "Port" or "Breaks rules".

| Field | Type | Required | Rule |
|---|---|---|---|
| `id` | string | yes | Unique among verdicts. Parts refer to it. |
| `label` | string | yes | Badge text. Two words at most. |
| `tone` | string | yes | One of `success`, `warning`, `info`, `destructive`, `neutral`. |

The filter bar above the map shows one button per verdict, with a count of its parts. The bar is hidden if there is only one verdict.

## Part

A part is one card in a step row. Select a card to open its detail panel under the row.

| Field | Type | Required | Rule |
|---|---|---|---|
| `id` | string | yes | Unique among parts. |
| `step` | integer | yes | Index into `steps`, from 0 to `len(steps) - 1`. |
| `name` | string | yes | Card title. |
| `verdict` | string | yes | The `id` of a verdict. |
| `what` | string | yes | What the part does. Two or three short sentences. |
| `forTarget` | string | no | The action first, then the reason: "Port. It has no dependencies." |
| `inTarget` | string | no | The target file that does this today, or "None". Shown in monospace. |
| `files` | list of strings | no | Verified source references, such as `src/rules/pricing.ts:20-140`. |

An empty `forTarget`, `inTarget`, or `files` hides its row in the detail panel.

## Labels

`labels` replaces the default labels of the four detail rows. Give only the keys you want to change.

| Key | Default |
|---|---|
| `what` | What it does |
| `forTarget` | Verdict |
| `inTarget` | In the target today |
| `files` | Source files |

`labels` must be an object.

## Plan

```json
{
  "title": "Order of work for Target app",
  "items": [
    { "title": "Pricing rules.", "text": "Port `pricing.ts` and its tests first." }
  ]
}
```

| Field | Type | Required | Rule |
|---|---|---|---|
| `title` | string | no | Heading. Default: "Next steps". |
| `items` | list of objects | yes | Each item needs `text`. `title` is optional and shows in bold before the text. |

If `plan` is missing or `items` is empty, the section is hidden.

## Text

All text is plain text. Text in backticks shows as code in `lead`, `mapHint`, `what`, `forTarget`, and plan item `text`. HTML in the data is not rendered. `build.py` escapes `<` in the embedded JSON, so `</script>` in the data cannot break the page.
