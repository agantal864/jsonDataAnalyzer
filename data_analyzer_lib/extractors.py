from decimal import Decimal

import ijson

from .constants import (
    FIELD_VALUES_COUNTS_KEY,
    FIELD_VALUES_TYPES_KEY,
    FIELD_VALUES_VALUES_KEY,
    SCALAR_EVENTS,
    SCHEMA_COUNT_KEY,
    SCHEMA_TYPES_KEY,
)
from .path_utils import normalize_lookup_path, normalize_tree_keys, path_has_prefix, split_lookup_path


def exclude_field_values(field_values, excluded_paths):
    filtered_field_values = {}

    for field_path, values in field_values.items():
        should_exclude = any(path_has_prefix(field_path, excluded_path) for excluded_path in excluded_paths)
        if not should_exclude:
            filtered_field_values[field_path] = values

    return filtered_field_values


def _make_analysis_node():
    return {"count": 0, "types": {}, "children": {}}


def _ensure_analysis_node(root, keys):
    current = root

    for key in keys:
        current = current["children"].setdefault(key, _make_analysis_node())

    return current


def _record_node_type(node, inferred_type):
    if inferred_type:
        node["types"].setdefault(inferred_type, None)


def _infer_scalar_type(value, event):
    if event == "null" or value is None:
        return "null"
    if event == "boolean" or isinstance(value, bool):
        return "boolean"
    if event == "string" or isinstance(value, str):
        return "string"
    if event == "integer" or (isinstance(value, int) and not isinstance(value, bool)):
        return "integer"
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return "integer"
        return "number"
    if event in {"double", "number"} or isinstance(value, float):
        return "number"
    return event


def _describe_node_types(node):
    described_types = []

    if "array" in node["types"]:
        array_item_node = node["children"].get("array []")
        if array_item_node and array_item_node["types"]:
            item_types = "|".join(_describe_node_types(array_item_node))
            described_types.append(f"array<{item_types}>")
        else:
            described_types.append("array")

    for inferred_type in node["types"]:
        if inferred_type != "array":
            described_types.append(inferred_type)

    return described_types


def _export_analysis_tree(node, include_counts=False, include_types=False):
    exported_node = {}

    if include_counts and node["count"]:
        exported_node[SCHEMA_COUNT_KEY] = node["count"]

    if include_types and node["types"]:
        exported_node[SCHEMA_TYPES_KEY] = _describe_node_types(node)

    for child_key, child_node in node["children"].items():
        exported_node[child_key] = _export_analysis_tree(
            child_node,
            include_counts=include_counts,
            include_types=include_types,
        )

    return exported_node


def _analyze_json_structure(file_path):
    analysis_root = _make_analysis_node()

    with open(file_path, "r") as source:
        for prefix, event, value in ijson.parse(source):
            if event == "map_key":
                field_node = _ensure_analysis_node(
                    analysis_root,
                    normalize_tree_keys(prefix) + [value],
                )
                field_node["count"] += 1
                continue

            keys = normalize_tree_keys(prefix)
            if not keys:
                continue

            current_node = _ensure_analysis_node(analysis_root, keys)

            if event == "start_map":
                _record_node_type(current_node, "object")
            elif event == "start_array":
                _record_node_type(current_node, "array")
                current_node["children"].setdefault("array []", _make_analysis_node())
            elif event in SCALAR_EVENTS:
                _record_node_type(current_node, _infer_scalar_type(value, event))

            if keys[-1] == "array []" and event in SCALAR_EVENTS.union({"start_map", "start_array"}):
                current_node["count"] += 1

    return analysis_root


def _collect_scalar_field_details(file_path, limit_key=None):
    field_details = {}

    with open(file_path, "r") as source:
        for prefix, event, value in ijson.parse(source):
            if event not in SCALAR_EVENTS:
                continue

            normalized_path = normalize_lookup_path(prefix)
            if not normalized_path:
                continue

            if limit_key and not path_has_prefix(normalized_path, limit_key):
                continue

            summary = field_details.setdefault(
                normalized_path,
                {"values": [], "value_counts": {}, "types": {}},
            )
            if value not in summary["value_counts"]:
                summary["values"].append(value)
                summary["value_counts"][value] = 0
            summary["value_counts"][value] += 1
            summary["types"].setdefault(_infer_scalar_type(value, event), None)

    return field_details


def _export_field_details(field_details, include_counts=False, include_types=False):
    exported_details = {}

    for field_path, summary in field_details.items():
        if not include_counts and not include_types:
            exported_details[field_path] = summary["values"]
            continue

        exported_summary = {FIELD_VALUES_VALUES_KEY: summary["values"]}

        if include_counts:
            exported_summary[FIELD_VALUES_COUNTS_KEY] = [
                {"value": value, "count": summary["value_counts"][value]}
                for value in summary["values"]
            ]

        if include_types:
            exported_summary[FIELD_VALUES_TYPES_KEY] = list(summary["types"].keys())

        exported_details[field_path] = exported_summary

    return exported_details


def find_skeleton_subtree(node, path_segments):
    current = node

    for segment in path_segments:
        while isinstance(current, dict) and segment not in current and "array []" in current:
            current = current["array []"]

        if not isinstance(current, dict) or segment not in current:
            return None

        current = current[segment]

    return {path_segments[-1]: current}


def extract_skeleton_from_json(file_path, limit_key=None, include_counts=False, include_types=False):
    full_skeleton = _export_analysis_tree(
        _analyze_json_structure(file_path),
        include_counts=include_counts,
        include_types=include_types,
    )

    if not limit_key:
        return full_skeleton

    limit_segments = split_lookup_path(limit_key)
    if not limit_segments:
        raise ValueError("Limit path cannot be empty.")

    limited_skeleton = find_skeleton_subtree(full_skeleton, limit_segments)
    if limited_skeleton is None:
        normalized_limit_key = normalize_lookup_path(limit_key)
        raise ValueError(f"Limit path '{normalized_limit_key}' was not found in {file_path}")

    return limited_skeleton


def collect_all_field_values(file_path, limit_key=None, include_counts=False, include_types=False):
    return _export_field_details(
        _collect_scalar_field_details(file_path, limit_key=limit_key),
        include_counts=include_counts,
        include_types=include_types,
    )


def collect_field_values(file_path, field_path, limit_key=None, include_counts=False, include_types=False):
    normalized_field_path = normalize_lookup_path(field_path)
    if not normalized_field_path:
        raise ValueError("Field path cannot be empty.")

    if limit_key and not path_has_prefix(normalized_field_path, limit_key):
        normalized_limit_key = normalize_lookup_path(limit_key)
        raise ValueError(
            f"Field path '{normalized_field_path}' is outside the limited path '{normalized_limit_key}'."
        )

    all_field_details = _collect_scalar_field_details(file_path, limit_key=limit_key)
    values = all_field_details.get(normalized_field_path)

    if values:
        return _export_field_details(
            {normalized_field_path: values},
            include_counts=include_counts,
            include_types=include_types,
        )

    descendant_values = {}
    descendant_prefix = f"{normalized_field_path}."
    for path, path_values in all_field_details.items():
        if path.startswith(descendant_prefix):
            descendant_values[path] = path_values

    if descendant_values:
        return _export_field_details(
            descendant_values,
            include_counts=include_counts,
            include_types=include_types,
        )

    raise ValueError(
        f"No scalar values were found for field path '{normalized_field_path}' in {file_path}"
    )
