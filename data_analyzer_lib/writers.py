import json

from .constants import JSON_FIELD_VALUES_KEY, JSON_SCHEMA_KEY
from .renderers import build_tree_lines, build_value_sections, make_json_safe


def write_text_output(output_path, skeleton, field_values=None):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_lines = build_tree_lines(skeleton)
    value_sections = build_value_sections(field_values or {})

    if value_sections:
        output_lines.append("")
        output_lines.append("\n\n".join(value_sections))

    output_path.write_text("\n".join(output_lines), encoding="utf-8")


def write_json_output(output_path, skeleton, field_values=None):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if field_values:
        payload = {
            JSON_SCHEMA_KEY: skeleton,
            JSON_FIELD_VALUES_KEY: field_values,
        }
    else:
        payload = skeleton

    with open(output_path, "w") as target:
        json.dump(make_json_safe(payload), target, indent=2)
