from pathlib import Path


def normalize_tree_keys(prefix):
    keys = []
    for key in prefix.split("."):
        if not key:
            continue
        if key == "item":
            key = "array []"
        keys.append(key)
    return keys


def normalize_lookup_path(path):
    keys = []
    for key in path.split("."):
        key = key.strip()
        if not key or key in {"item", "array []"}:
            continue
        keys.append(key)
    return ".".join(keys)


def split_lookup_path(path):
    normalized_path = normalize_lookup_path(path)
    if not normalized_path:
        return []
    return normalized_path.split(".")


def path_has_prefix(path, prefix):
    normalized_path = normalize_lookup_path(path)
    normalized_prefix = normalize_lookup_path(prefix)

    if not normalized_prefix:
        return True
    if normalized_path == normalized_prefix:
        return True
    return normalized_path.startswith(f"{normalized_prefix}.")


def sanitize_filename_part(value):
    sanitized = []
    for char in value:
        if char.isalnum() or char in {"-", "_"}:
            sanitized.append(char)
        else:
            sanitized.append("_")
    return "".join(sanitized).strip("_")


def derive_output_path(input_path, output_type, limit_key=None):
    input_file = Path(input_path)
    output_dir = Path.cwd() / "output"
    suffix = ".text" if output_type == "TEXT" else ".json"
    filename = f"{input_file.stem}_output"
    if limit_key:
        filename = f"{filename}_limit_{sanitize_filename_part(limit_key)}"
    return output_dir / f"{filename}{suffix}"
