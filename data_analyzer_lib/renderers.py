from decimal import Decimal

from .constants import (
    FIELD_VALUES_COUNTS_KEY,
    FIELD_VALUES_TYPES_KEY,
    FIELD_VALUES_VALUES_KEY,
    SCHEMA_COUNT_KEY,
    SCHEMA_TYPES_KEY,
)


def iter_schema_children(node):
    if not isinstance(node, dict):
        return []

    return [
        (key, value)
        for key, value in node.items()
        if key not in {SCHEMA_COUNT_KEY, SCHEMA_TYPES_KEY}
    ]


def build_schema_suffix(node, include_array_marker=False):
    suffix_parts = []

    if include_array_marker:
        suffix_parts.append("array []")

    if SCHEMA_COUNT_KEY in node:
        suffix_parts.append(f"count: {node[SCHEMA_COUNT_KEY]}")

    if SCHEMA_TYPES_KEY in node:
        suffix_parts.append(f"type: {', '.join(node[SCHEMA_TYPES_KEY])}")

    if not suffix_parts:
        return ""

    return f" ({', '.join(suffix_parts)})"


def build_tree_lines(node, depth=0):
    lines = []
    indent = "  " * depth

    if isinstance(node, dict):
        for key, value in iter_schema_children(node):
            prefix = f"{indent}{'↳ ' if depth else ''}{key}"
            child_items = iter_schema_children(value) if isinstance(value, dict) else []
            if isinstance(value, dict) and len(child_items) == 1 and child_items[0][0] == "array []":
                lines.append(f"{prefix}{build_schema_suffix(value, include_array_marker=True)}")
                lines.extend(build_tree_lines(child_items[0][1], depth + 1))
            elif isinstance(value, dict):
                lines.append(f"{prefix}{build_schema_suffix(value)}")
                lines.extend(build_tree_lines(value, depth + 1))
            else:
                lines.append(prefix)

    return lines


def format_text_value(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return str(value).lower()
    return str(value)


def make_json_safe(value):
    if isinstance(value, dict):
        return {key: make_json_safe(nested_value) for key, nested_value in value.items()}
    if isinstance(value, list):
        return [make_json_safe(item) for item in value]
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)
    return value


def build_value_sections(field_values):
    if not field_values:
        return []

    sections = []
    for field_path, values in field_values.items():
        field_name = field_path.split(".")[-1]
        header = f"'{field_name}' values ({field_path})"

        lines = [header]

        if isinstance(values, dict):
            inferred_types = values.get(FIELD_VALUES_TYPES_KEY)
            if inferred_types:
                lines.append(f"    type: {', '.join(inferred_types)}")

            counts = values.get(FIELD_VALUES_COUNTS_KEY)
            if counts:
                for count_entry in counts:
                    lines.append(
                        f"    - {format_text_value(count_entry['value'])} (count: {count_entry['count']})"
                    )
            else:
                for value in values.get(FIELD_VALUES_VALUES_KEY, []):
                    lines.append(f"    - {format_text_value(value)}")
        else:
            for value in values:
                lines.append(f"    - {format_text_value(value)}")

        sections.append("\n".join(lines))

    return sections
