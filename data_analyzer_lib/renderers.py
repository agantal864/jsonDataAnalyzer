from decimal import Decimal


def build_tree_lines(node, depth=0):
    lines = []
    indent = "  " * depth

    if isinstance(node, dict):
        for key, value in node.items():
            prefix = f"{indent}{'↳ ' if depth else ''}{key}"
            if isinstance(value, dict) and list(value.keys()) == ["array []"]:
                lines.append(f"{prefix} (array [])")
                lines.extend(build_tree_lines(value["array []"], depth + 1))
            elif isinstance(value, dict):
                lines.append(prefix)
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
        for value in values:
            lines.append(f"    - {format_text_value(value)}")
        sections.append("\n".join(lines))

    return sections
