# jsonDataAnalyzer

`jsonDataAnalyzer` is a command-line tool for analyzing JSON files and generating:

- schema skeletons in `TEXT` or `JSON`
- scalar field value summaries
- filtered output using `limit`, `add`, and `except`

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

This is especially useful when:

- the JSON file is too large to inspect comfortably by hand
- you only care about one branch of a nested structure
- you want both the shape of the data and the values found in that data
- you are reverse-engineering an unfamiliar export, API response, or dataset
- you want a quick summary before building transformations, validators, or ETL jobs

## Features

- Generate a schema skeleton from any JSON file
- Output results as plain text or JSON
- Limit analysis to a specific path
- Ignore a root array wrapper when matching `limit`, `add`, and `except`
- Add values for one field, multiple fields, or all scalar fields
- Exclude exact paths or whole path prefixes from added values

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

## Command Rules

- `TEXT` or `JSON` chooses the output format
- `limit <path>` restricts the schema and collected values to a specific path
- `add <path ...>` includes values for one or more paths
- `add ALL` includes values for every scalar field inside the current scope
- `except <path ...>` removes exact paths and descendant paths from the values gathered by `add`
- `except` only works when `add` is present
- `ALL` cannot be combined with specific `add` paths in the same command

## Path Behavior

- Paths use dot notation such as `parent.child.leaf`
- If the input JSON starts with an array, you do not need to include `array []` in `limit`, `add`, or `except`
- If you `add` a path that points to a nested object or array container, the tool infers the descendant scalar fields under that path

## Project Layout

```text
jsonDataAnalyzer/
├── data_analyzer.py
├── data_analyzer_lib/
│   ├── cli.py
│   ├── constants.py
│   ├── extractors.py
│   ├── path_utils.py
│   ├── renderers.py
│   └── writers.py
├── requirements.txt
└── pyproject.toml
```

## Future Features

- Counts: display frequency counts for scalar values
- Type inference: automatically detect and report data types
