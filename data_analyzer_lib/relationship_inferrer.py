from __future__ import annotations

from pathlib import Path

import ijson


_MIN_OVERLAP = 10
_MIN_CARDINALITY = 10


def _normalize_path(prefix: str) -> str:
    parts = []
    for segment in prefix.split("."):
        if not segment or segment == "item":
            continue
        parts.append(segment)
    return ".".join(parts)


def _collect_field_values(file_path: str) -> dict[str, set]:
    field_values: dict[str, set] = {}

    with open(file_path, "r", encoding="utf-8") as fh:
        for prefix, event, value in ijson.parse(fh):
            if event not in {"string", "number", "integer"}:
                continue
            if value is None:
                continue
            path = _normalize_path(prefix)
            if not path:
                continue
            field_values.setdefault(path, set()).add(value)

    return field_values


def _parent(path: str) -> str:
    parts = path.rsplit(".", 1)
    return parts[0] if len(parts) > 1 else ""


def infer_relationships(file_path: str) -> list[dict]:
    field_values = _collect_field_values(file_path)

    candidates = {
        path: vals
        for path, vals in field_values.items()
        if len(vals) >= _MIN_CARDINALITY
    }

    paths = list(candidates.keys())
    relationships: list[dict] = []
    seen_pairs: set[frozenset] = set()

    for i in range(len(paths)):
        for j in range(i + 1, len(paths)):
            path_a = paths[i]
            path_b = paths[j]

            if _parent(path_a) == _parent(path_b):
                continue

            overlap = candidates[path_a] & candidates[path_b]
            if len(overlap) < _MIN_OVERLAP:
                continue

            pair = frozenset([path_a, path_b])
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)

            relationships.append(
                {
                    "pk_path": path_a,
                    "fk_path": path_b,
                    "matched": sorted(str(v) for v in overlap),
                    "match_count": len(overlap),
                }
            )

    relationships.sort(key=lambda r: (-r["match_count"], r["pk_path"], r["fk_path"]))
    return relationships


def format_relationships(relationships: list[dict], input_path: str) -> str:
    lines: list[str] = []
    lines.append(f"Inferred Relationships for: {input_path}")
    lines.append("=" * 60)

    if not relationships:
        lines.append("")
        lines.append("(No relationships found)")
        return "\n".join(lines)

    lines.append(f"Found {len(relationships)} relationship(s)")
    lines.append("")

    for rel in relationships:
        examples = rel["matched"][:5]
        example_str = ", ".join(f'"{v}"' for v in examples)
        if rel["match_count"] > 5:
            example_str += f", ... ({rel['match_count'] - 5} more)"
        lines.append(f"  {rel['pk_path']}  <->  {rel['fk_path']}")
        lines.append(f"    matched values : {rel['match_count']}  (e.g. {example_str})")
        lines.append("")

    return "\n".join(lines)


def derive_relationships_output_path(input_path: str) -> Path:
    stem = Path(input_path).stem
    output_dir = Path.cwd() / "output"
    return output_dir / f"{stem}_relationships.text"


def run_infer_relationships(input_path: str) -> Path:
    relationships = infer_relationships(input_path)
    report = format_relationships(relationships, input_path)
    output_path = derive_relationships_output_path(input_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    return output_path