import sys

from .constants import SUPPORTED_OUTPUT_TYPES, USAGE
from .extractors import (
    collect_all_field_values,
    collect_field_values,
    exclude_field_values,
    extract_skeleton_from_json,
)
from .path_utils import derive_output_path
from .relationship_inferrer import run_infer_relationships
from .writers import write_json_output, write_text_output


def print_output_path(output_path):
    print(f"output added to {output_path}")


def infer_relationships(input_path):
    output_path = run_infer_relationships(input_path)
    print_output_path(output_path)


def generate_output(
    input_path,
    output_type,
    limit_key=None,
    add_targets=None,
    except_targets=None,
    add_counts=False,
    add_types=False,
):
    skeleton = extract_skeleton_from_json(
        input_path,
        limit_key=limit_key,
        include_counts=add_counts,
        include_types=add_types,
    )

    field_values = None

    if add_targets:
        if "ALL" in {t.upper() for t in add_targets}:
            field_values = collect_all_field_values(
                input_path,
                limit_key=limit_key,
                include_counts=add_counts,
                include_types=add_types,
            )
        else:
            field_values = {}
            for target in add_targets:
                field_values.update(
                    collect_field_values(
                        input_path,
                        target,
                        limit_key=limit_key,
                        include_counts=add_counts,
                        include_types=add_types,
                    )
                )

        if except_targets:
            field_values = exclude_field_values(field_values, except_targets)

    output_path = derive_output_path(input_path, output_type, limit_key=limit_key)

    if not field_values:
        field_values = None

    if output_type == "TEXT":
        write_text_output(output_path, skeleton, field_values=field_values)
    else:
        write_json_output(output_path, skeleton, field_values=field_values)

    print_output_path(output_path)


def parse_cli_args(argv):
    # Need at least: script + input_path + command  (3 tokens total)
    if len(argv) < 3:
        raise ValueError(USAGE)

    input_path = argv[1]

    if argv[2].lower() == "infer-relationship":
        return input_path, "INFER_RELATIONSHIP"

    output_type = argv[2].upper()
    if output_type not in SUPPORTED_OUTPUT_TYPES:
        raise ValueError("Output type must be TEXT or JSON.")

    limit_key = None
    add_targets = None
    except_targets = None
    add_counts = False
    add_types = False
    index = 3

    while index < len(argv):
        token = argv[index].lower()

        if token == "--addcounts":
            if add_counts:
                raise ValueError(USAGE)
            add_counts = True
            index += 1
            continue

        if token == "--addtypes":
            if add_types:
                raise ValueError(USAGE)
            add_types = True
            index += 1
            continue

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
            while index < len(argv) and argv[index].lower() not in {
                "limit", "except", "--addcounts", "--addtypes"
            }:
                candidate = argv[index].rstrip(",")
                if candidate:
                    add_targets.append(candidate)
                index += 1

            if not add_targets:
                raise ValueError(USAGE)

            if "ALL" in {t.upper() for t in add_targets} and len(add_targets) > 1:
                raise ValueError("Use either 'add ALL' or specific field paths, not both.")
            continue

        if token == "except":
            if except_targets is not None or index + 1 >= len(argv):
                raise ValueError(USAGE)
            except_targets = []
            index += 1
            while index < len(argv) and argv[index].lower() not in {
                "limit", "add", "--addcounts", "--addtypes"
            }:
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

    return input_path, output_type, limit_key, add_targets, except_targets, add_counts, add_types


def main(argv=None):
    argv = argv or sys.argv
    try:
        parsed = parse_cli_args(argv)
        if len(parsed) == 2 and parsed[1] == "INFER_RELATIONSHIP":
            infer_relationships(parsed[0])
            return 0
        input_path, output_type, limit_key, add_targets, except_targets, add_counts, add_types = parsed
        generate_output(
            input_path,
            output_type,
            limit_key=limit_key,
            add_targets=add_targets,
            except_targets=except_targets,
            add_counts=add_counts,
            add_types=add_types,
        )
        return 0
    except Exception as error:
        print(error, file=sys.stderr)
        return 1