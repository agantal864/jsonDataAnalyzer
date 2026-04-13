import ijson

from .constants import SCALAR_EVENTS
from .path_utils import normalize_lookup_path, normalize_tree_keys, path_has_prefix, split_lookup_path


def exclude_field_values(field_values, excluded_paths):
    filtered_field_values = {}

    for field_path, values in field_values.items():
        should_exclude = any(path_has_prefix(field_path, excluded_path) for excluded_path in excluded_paths)
        if not should_exclude:
            filtered_field_values[field_path] = values

    return filtered_field_values


def find_skeleton_subtree(node, path_segments):
    current = node

    for segment in path_segments:
        while isinstance(current, dict) and segment not in current and "array []" in current:
            current = current["array []"]

        if not isinstance(current, dict) or segment not in current:
            return None

        current = current[segment]

    return {path_segments[-1]: current}


def extract_skeleton_from_json(file_path, limit_key=None):
    full_skeleton = {}

    with open(file_path, "r") as source:
        for prefix, event, value in ijson.parse(source):
            if event != "map_key":
                continue

            keys = normalize_tree_keys(prefix)
            current = full_skeleton
            for key in keys:
                current = current.setdefault(key, {})
            current.setdefault(value, {})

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


def collect_all_field_values(file_path, limit_key=None):
    field_values = {}

    with open(file_path, "r") as source:
        for prefix, event, value in ijson.parse(source):
            if event not in SCALAR_EVENTS:
                continue

            normalized_path = normalize_lookup_path(prefix)
            if not normalized_path:
                continue

            if limit_key and not path_has_prefix(normalized_path, limit_key):
                continue

            values = field_values.setdefault(normalized_path, [])
            if value not in values:
                values.append(value)

    return field_values


def collect_field_values(file_path, field_path, limit_key=None):
    normalized_field_path = normalize_lookup_path(field_path)
    if not normalized_field_path:
        raise ValueError("Field path cannot be empty.")

    if limit_key and not path_has_prefix(normalized_field_path, limit_key):
        normalized_limit_key = normalize_lookup_path(limit_key)
        raise ValueError(
            f"Field path '{normalized_field_path}' is outside the limited path '{normalized_limit_key}'."
        )

    field_values = collect_all_field_values(file_path, limit_key=limit_key)
    values = field_values.get(normalized_field_path)

    if values:
        return {normalized_field_path: values}

    descendant_values = {}
    descendant_prefix = f"{normalized_field_path}."
    for path, path_values in field_values.items():
        if path.startswith(descendant_prefix):
            descendant_values[path] = path_values

    if descendant_values:
        return descendant_values

    raise ValueError(
        f"No scalar values were found for field path '{normalized_field_path}' in {file_path}"
    )
