# jsonDataAnalyzer

`jsonDataAnalyzer` is a command-line tool for analyzing JSON files and generating:

- schema skeletons in `TEXT` or `JSON`
- scalar field value summaries
- filtered output using `limit`, `add`, and `except`
- inferred cross-reference relationships between keys

It uses [`ijson`](https://github.com/ICRAR/ijson) for streaming reads, so it can work with large JSON files without loading the entire document into memory at once.

## Why It Is Useful

`jsonDataAnalyzer` is helpful when you need to understand the structure of a large JSON file quickly without manually opening and scrolling through the entire document.

Common use cases:

- Inspecting the schema of a very large JSON export
- Understanding what fields exist before writing code against the data
- Checking the possible values of fields without writing one-off scripts
- Focusing on one nested section of a large payload with `limit`
- Exploring one field, several fields, or every scalar field with `add`
- Removing noisy paths from the results with `except`
- Discovering which fields across different collections reference each other

This is especially useful when:

- the JSON file is too large to inspect comfortably by hand
- you only care about one branch of a nested structure
- you want both the shape of the data and the values found in that data
- you are reverse-engineering an unfamiliar export, API response, or dataset
- you want a quick summary before building transformations, validators, or ETL jobs
- you want to understand the implicit foreign-key relationships in a JSON export before loading it into a database

## Features

- Generate a schema skeleton from any JSON file
- Output results as plain text or JSON
- Limit analysis to a specific path
- Ignore a root array wrapper when matching `limit`, `add`, and `except`
- Add values for one field, multiple fields, or all scalar fields
- Optionally add field occurrence counts with `--addcounts`
- Optionally infer field types with `--addtypes`
- Exclude exact paths or whole path prefixes from added values
- Infer cross-reference relationships between keys across collections using value overlap

## Installation

Run from the `jsonDataAnalyzer/` directory:

```bash
python3 -m pip install -r requirements.txt
```

Requires Python 3.9 or later.

## Usage

Run from the `jsonDataAnalyzer/` directory:

### Generate output as text

```bash
python3 data_analyzer.py input.json TEXT
```

### Generate output as JSON

```bash
python3 data_analyzer.py input.json JSON
```

### Generate text output limited to one path

```bash
python3 data_analyzer.py input.json TEXT limit path.to.key
```

### Generate JSON output limited to one path

```bash
python3 data_analyzer.py input.json JSON limit path.to.key
```

### Generate text output and add values for one path

```bash
python3 data_analyzer.py input.json TEXT add path.to.key
```

### Generate JSON output and add values for one path

```bash
python3 data_analyzer.py input.json JSON add path.to.key
```

### Generate text output and add values for multiple paths

```bash
python3 data_analyzer.py input.json TEXT add path.one path.two path.three
```

### Generate JSON output and add values for multiple paths

```bash
python3 data_analyzer.py input.json JSON add path.one path.two path.three
```

### Generate text output and add values for all scalar fields

```bash
python3 data_analyzer.py input.json TEXT add ALL
```

### Generate JSON output and add values for all scalar fields

```bash
python3 data_analyzer.py input.json JSON add ALL
```

### Generate text output with schema counts and inferred types

```bash
python3 data_analyzer.py input.json TEXT --addcounts --addtypes
```

### Generate JSON output with added values, counts, and inferred types

```bash
python3 data_analyzer.py input.json JSON add path.to.key --addcounts --addtypes
```

### Generate limited text output and add values for one path

```bash
python3 data_analyzer.py input.json TEXT limit path.to.parent add path.to.parent.child
```

### Generate limited JSON output and add values for all scalar fields under the limit

```bash
python3 data_analyzer.py input.json JSON limit path.to.parent add ALL
```

### Generate text output, add all values, and exclude specific paths

```bash
python3 data_analyzer.py input.json TEXT add ALL except path.to.exclude another.path.to.exclude
```

### Generate JSON output, add specific paths, and exclude one of them

```bash
python3 data_analyzer.py input.json JSON add path.one path.two path.three except path.two
```

### Generate limited text output, add all matching values, and exclude nested paths

```bash
python3 data_analyzer.py input.json TEXT limit path.to.parent add ALL except path.to.parent.ignore_this
```

### Infer relationships between keys

```bash
python3 data_analyzer.py input.json infer-relationship
```

## Command References
| Token | Description |
|------|------------|
| `TEXT` \| `JSON` | Required second argument. Chooses the output format. |
| `limit <path>` | Restrict the schema and values to one path. Uses dot notation. Safe to use without array `[]` in the path even if the JSON root is an array. |
| `add <path ...>` | Include unique values for one or more specific fields. |
| `add ALL` | Include unique values for every scalar field in the current scope. |
| `except <path ...>` | Remove exact paths or entire path prefixes from the value output. Must be used together with `add`. |
| `--addcounts` | Annotate the schema with occurrence counts. Also adds value frequency counts when used with `add`. |
| `--addtypes` | Annotate the schema with inferred scalar types (`string`, `integer`, `number`, `boolean`, `null`, `array<T>`). Also annotates `add` output. |
| `infer-relationship` | Detect fields that share overlapping value sets across different collections. Writes `<filename>_relationships.text` to the output directory. |

## Command Rules

- `TEXT` or `JSON` chooses the output format
- `limit <path>` restricts the schema and collected values to a specific path
- `add <path ...>` includes values for one or more paths
- `add ALL` includes values for every scalar field inside the current scope
- `except <path ...>` removes exact paths and descendant paths from the values gathered by `add`
- `--addcounts` adds occurrence counts to the schema and value frequency counts to `add` output
- `--addtypes` adds inferred types to the schema and inferred scalar types to `add` output
- `except` only works when `add` is present
- `ALL` cannot be combined with specific `add` paths in the same command

## Path Behavior

- Paths use dot notation such as `parent.child.leaf`
- If the input JSON starts with an array, you do not need to include `array []` in `limit`, `add`, or `except`
- If you `add` a path that points to a nested object or array container, the tool infers the descendant scalar fields under that path

## Relationship Inference

The `infer-relationship` command detects implicit foreign-key-like links between fields across different collections in the JSON file. It works by:

1. Streaming through the file with `ijson` and collecting the unique values for every scalar field
2. Filtering out low-cardinality fields (fewer than 10 unique values) to avoid false positives from coincidental overlaps on common values.
3. Comparing value sets across fields from different parent paths — if two fields share at least 10 values, they are reported as related


## Project Layout

- Make sure the json input is in the same directory as data_analyzer.py

```text
jsonDataAnalyzer/
├── data_analyzer.py
├── data_analyzer_lib/
│   ├── cli.py
│   ├── constants.py
│   ├── extractors.py
│   ├── path_utils.py
│   ├── relationship_inferrer.py
│   ├── renderers.py
│   └── writers.py
├── requirements.txt
└── pyproject.toml
```