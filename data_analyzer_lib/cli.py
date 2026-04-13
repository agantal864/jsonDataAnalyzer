import sys

from .constants import SUPPORTED_OUTPUT_TYPES, USAGE
from .extractors import (
    collect_all_field_values,
    collect_field_values,
    exclude_field_values,
    extract_skeleton_from_json,
)
from .path_utils import derive_output_path
from .writers import write_json_output, write_text_output


def print_output_path(output_path):
    print(f"output added to {output_path}")


def generate_output(input_path, output_type, limit_key=None, add_targets=None, except_targets=None):
    skeleton = extract_skeleton_from_json(input_path, limit_key=limit_key)
    output_path = derive_output_path(input_path, output_type, limit_key=limit_key)
    field_values = None

    if add_targets:
        if len(add_targets) == 1 and add_targets[0].upper() == "ALL":
            field_values = collect_all_field_values(input_path, limit_key=limit_key)
            if not field_values:
                raise ValueError(f"No scalar field values were found in {input_path}")
        else:
            field_values = {}
            for target in add_targets:
                matched_field_values = collect_field_values(
                    input_path,
                    target,
                    limit_key=limit_key,
                )
                field_values.update(matched_field_values)

        if except_targets:
            field_values = exclude_field_values(field_values, except_targets)
            if not field_values:
                raise ValueError("No field values remain after applying 'except'.")

    if output_type == "TEXT":
        write_text_output(output_path, skeleton, field_values=field_values)
    else:
        write_json_output(output_path, skeleton, field_values=field_values)

    print_output_path(output_path)


def parse_cli_args(argv):
    if len(argv) < 3:
        raise ValueError(USAGE)

    input_path = argv[1]
    output_type = argv[2].upper()
    if output_type not in SUPPORTED_OUTPUT_TYPES:
        raise ValueError("Output type must be TEXT or JSON.")

    limit_key = None
    add_targets = None
    except_targets = None
    index = 3

    while index < len(argv):
        token = argv[index].lower()

        if token == "limit":
            if limit_key is not None or index + 1 >= len(argv):
                raise ValueError(USAGE)
            limit_key = argv[index + 1]
            index += 2
            continue

        if token == "add":
            if add_targets is not None or index + 1 >= len(argv):
                raise ValueError(USAGE)
            add_targets = []
            index += 1
            while index < len(argv) and argv[index].lower() not in {"limit", "except"}:
                candidate = argv[index].rstrip(",")
                if candidate:
                    add_targets.append(candidate)
                index += 1

            if not add_targets:
                raise ValueError(USAGE)

            if "ALL" in {target.upper() for target in add_targets} and len(add_targets) > 1:
                raise ValueError("Use either 'add ALL' or specific field paths, not both.")
            continue

        if token == "except":
            if except_targets is not None or index + 1 >= len(argv):
                raise ValueError(USAGE)
            except_targets = []
            index += 1
            while index < len(argv) and argv[index].lower() not in {"limit", "add"}:
                candidate = argv[index].rstrip(",")
                if candidate:
                    except_targets.append(candidate)
                index += 1

            if not except_targets:
                raise ValueError(USAGE)
            continue

        raise ValueError(USAGE)

    if except_targets and not add_targets:
        raise ValueError("'except' can only be used together with 'add'.")

    return input_path, output_type, limit_key, add_targets, except_targets


def main(argv=None):
    argv = argv or sys.argv
    try:
        input_path, output_type, limit_key, add_targets, except_targets = parse_cli_args(argv)
        generate_output(
            input_path,
            output_type,
            limit_key=limit_key,
            add_targets=add_targets,
            except_targets=except_targets,
        )
        return 0
    except Exception as error:
        print(error, file=sys.stderr)
        return 1
