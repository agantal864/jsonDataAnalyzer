SCALAR_EVENTS = {"string", "number", "integer", "double", "boolean", "null"}
SUPPORTED_OUTPUT_TYPES = {"JSON", "TEXT"}
JSON_SCHEMA_KEY = "__schema__"
JSON_FIELD_VALUES_KEY = "__field_values__"
SCHEMA_COUNT_KEY = "__count__"
SCHEMA_TYPES_KEY = "__types__"
FIELD_VALUES_VALUES_KEY = "values"
FIELD_VALUES_COUNTS_KEY = "counts"
FIELD_VALUES_TYPES_KEY = "type"

USAGE = (
    "Usage:\n"
    "  python data_analyzer.py input_path JSON|TEXT "
    "[limit path] [add field.path [field.path ...]|ALL] "
    "[except field.path [field.path ...]] [--addcounts] [--addtypes]"
)
