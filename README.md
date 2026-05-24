# jsondiff-cli

Compare two JSON documents and print the structural differences with paths.
Keys that exist on only one side, changed scalars, and list items that shifted
are all reported relative to the document root.

## Quick start

```
python -m jsondiff.cli config/base.json config/live.json --ignore-keys ts
```

```
~ $.server.port: 8080 -> 9090
+ $.server.timeout: 30
- $.features.legacy: True
~ $.hosts[1]: 'b.internal' -> 'c.internal'
```

The exit status is 0 when the documents match and 1 when differences were
found, so the command drops straight into a shell profile or a CI step.

## How it works

Both files are decoded with `json.load` and then walked in parallel. Objects
are visited key by key in sorted order, lists index by index, and a mismatched
type counts as a change instead of a crash. Each difference becomes a frozen
`DiffEntry` dataclass; the `DiffReport` around them handles ordering, limits
and rendering.

## Options

| Flag | Default | Meaning |
| --- | --- | --- |
| `--ignore-keys` | none | key names skipped at any depth, space separated |
| `--format` | `text` | `text` for one line per diff, `json` for machine output |
| `--limit` | `0` | cap printed entries, 0 means no cap |

## Output format

Text mode prints one entry per line:

- `+` key or item present only in the second document
- `-` key or item present only in the first document
- `~` value changed, shown as `old -> new`

JSON mode emits `{"entries": [...], "ignored": n}` so another script can read
it without parsing prose.

## Project layout

```
jsondiff/model.py    dataclasses for entries and reports
jsondiff/core.py     the recursive comparison
jsondiff/cli.py      argument parsing and exit codes
tests/               unittest coverage for both layers
```

## Development and tests

```
python -m unittest discover -s tests -v
```

The suite builds temporary JSON files, so nothing on disk needs to be prepared
first.

## Limitations

Key order is normalised away, so reordered objects compare equal. Numbers are
compared by value, meaning `1` and `1.0` match, while `true` and `1` do not.
License: MIT.
