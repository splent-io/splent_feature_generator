"""The one schema of the random generator's parameters (UV-6).

``session["params"]`` is what the browser hands to fm_generator's
``Params(**params)`` inside Pyodide, through /generator/random/params-json.
Every path that writes it goes through :func:`clean_params`: the Next and
Previous of the six steps, the output options step 6 saves as they change,
and the draft the summary panel is drawn from. So the session only ever
holds keys Params has, each of its type and within the limits below, the
same limits the step validators (wizard.py) tell the visitor about.

Before, every path wrote what its form said: an anonymous visitor could
keep a NAME_PREFIX of any length in the session, a Previous with a word in
a number field answered 500, and a draft could leave a value no validator
had seen for Params to refuse in the browser.

A value of the wrong type is dropped, so Params' default applies. A number
out of its range is brought to the nearest limit. A key Params does not
have is dropped.
"""

import re
from dataclasses import dataclass

#: The most models one batch generates.
MAX_MODELS = 1000
#: The largest seed: what a 32-bit signed integer holds.
MAX_SEED = 2**31 - 1
#: The longest name prefix, and the characters it may have. The prefix
#: starts every file name in the ZIP, so a slash or a dot would make paths.
MAX_PREFIX = 64
PREFIX_SHAPE = re.compile(r"^[A-Za-z0-9_-]*$")
#: The most features, constraints, depth and variables a model asks for.
MAX_FEATURES = 10_000
#: The most attributes a model gets, randomly or by hand.
MAX_ATTRIBUTES = 1000
#: The most attributes the manual list holds, and the longest name.
MAX_MANUAL_ATTRIBUTES = 100
MAX_ATTRIBUTE_NAME = 64
ATTRIBUTE_TYPES = ("Boolean", "Integer", "Real", "String")
#: The longest min or max of a manual attribute, kept as typed.
MAX_BOUND_TEXT = 32
#: The most cardinalities a feature cardinality list holds.
MAX_CARDINALITIES = 10


@dataclass(frozen=True)
class Field:
    """One key of Params: its kind and, for numbers, its limits."""

    kind: str  # "int", "float", "bool", "str", "ints", "floats", "bools", "attributes"
    low: float | None = None
    high: float | None = None
    nullable: bool = False


def _int(low, high, nullable=False):
    return Field("int", low, high, nullable)


def _prob():
    return Field("float", 0.0, 1.0)


_BOOL = Field("bool")

FIELDS: dict[str, Field] = {
    # Step 1 · Batch
    "NUM_MODELS": _int(1, MAX_MODELS),
    "SEED": _int(1, MAX_SEED),
    "NAME_PREFIX": Field("str", 0, MAX_PREFIX),
    # Step 2 · Language levels
    "BOOLEAN_LEVEL": _BOOL,
    "ARITHMETIC_LEVEL": _BOOL,
    "TYPE_LEVEL": _BOOL,
    "GROUP_CARDINALITY": _BOOL,
    "FEATURE_CARDINALITY": _BOOL,
    "AGGREGATE_FUNCTIONS": _BOOL,
    "STRING_CONSTRAINTS": _BOOL,
    # Step 3 · Feature tree
    "MIN_FEATURES": _int(1, MAX_FEATURES),
    "MAX_FEATURES": _int(1, MAX_FEATURES),
    "MAX_TREE_DEPTH": _int(1, MAX_FEATURES),
    "DIST_OPTIONAL": _prob(),
    "DIST_MANDATORY": _prob(),
    "DIST_ALTERNATIVE": _prob(),
    "DIST_OR": _prob(),
    "DIST_GROUP_CARDINALITY": _prob(),
    "GROUP_CARDINALITY_MIN": _int(1, MAX_FEATURES),
    "GROUP_CARDINALITY_MAX": _int(1, MAX_FEATURES),
    "PROB_FEATURE_CARDINALITY": _prob(),
    "MIN_FEATURE_CARDINALITY": Field("ints", 0, MAX_FEATURES),
    "MAX_FEATURE_CARDINALITY": Field("ints", 0, MAX_FEATURES),
    # Step 4 · Constraints
    "MIN_CONSTRAINTS": _int(1, MAX_FEATURES),
    "MAX_CONSTRAINTS": _int(1, MAX_FEATURES),
    "EXTRA_CONSTRAINT_REPRESENTATIVENESS": _int(1, MAX_FEATURES),
    "MIN_VARS_PER_CONSTRAINT": _int(1, MAX_FEATURES),
    "MAX_VARS_PER_CONSTRAINT": _int(1, MAX_FEATURES),
    "PROB_NOT": _prob(),
    "PROB_AND": _prob(),
    "PROB_OR_CT": _prob(),
    "PROB_IMPLICATION": _prob(),
    "PROB_EQUIVALENCE": _prob(),
    "PROB_SUM": _prob(),
    "PROB_SUBSTRACT": _prob(),
    "PROB_MULTIPLY": _prob(),
    "PROB_DIVIDE": _prob(),
    "PROB_SUM_FUNCTION": _prob(),
    "PROB_AVG_FUNCTION": _prob(),
    "PROB_EQUALS": _prob(),
    "PROB_LESS": _prob(),
    "PROB_GREATER": _prob(),
    "PROB_LESS_EQUALS": _prob(),
    "PROB_GREATER_EQUALS": _prob(),
    "PROB_LEN_FUNCTION": _prob(),
    "CTC_DIST_BOOLEAN": _prob(),
    "CTC_DIST_INTEGER": _prob(),
    "CTC_DIST_REAL": _prob(),
    "CTC_DIST_STRING": _prob(),
    # Step 5 · Attributes
    "RANDOM_ATTRIBUTES": _BOOL,
    "MIN_ATTRIBUTES": _int(1, MAX_ATTRIBUTES, nullable=True),
    "MAX_ATTRIBUTES": _int(1, MAX_ATTRIBUTES, nullable=True),
    "DIST_BOOLEAN": _prob(),
    "DIST_INTEGER": _prob(),
    "DIST_REAL": _prob(),
    "DIST_STRING": _prob(),
    "ATTRIBUTES_LIST": Field("attributes"),
    "ATTRIBUTE_ATTACH_PROBS": Field("floats", 0.0, 1.0),
    "ATTRIBUTE_IN_CONSTRAINTS": Field("bools"),
    # Step 6 · Output
    "ENSURE_SATISFIABLE": _BOOL,
    "INCLUDE_FEATURE_COUNT_SUFFIX": _BOOL,
    "INCLUDE_CONSTRAINT_COUNT_SUFFIX": _BOOL,
}

_DROP = object()


def _number(value, cast, field: Field):
    """``value`` as ``cast`` within the field's limits, or _DROP."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return _DROP
    if cast is int and isinstance(value, float):
        if not value.is_integer():
            return _DROP
    number = cast(value)
    if number != number:  # NaN
        return _DROP
    if field.low is not None:
        number = max(cast(field.low), number)
    if field.high is not None:
        number = min(cast(field.high), number)
    return number


def _attribute(raw) -> dict | None:
    """A manual attribute as the wizard writes it, kept only with the keys
    and shapes fm_generator's attribute_from_dict reads."""
    if not isinstance(raw, dict):
        return None
    name = raw.get("name")
    kind = raw.get("type")
    if not isinstance(name, str) or kind not in ATTRIBUTE_TYPES:
        return None
    attribute = {"name": name.strip()[:MAX_ATTRIBUTE_NAME], "type": kind}
    probability = _number(raw.get("attach_probability"), float, _prob())
    attribute["attach_probability"] = 1.0 if probability is _DROP else probability
    attribute["use_in_constraints"] = raw.get("use_in_constraints") is True
    if kind == "Boolean":
        values = raw.get("value")
        attribute["value"] = (
            [v for v in values if isinstance(v, bool)][:2]
            if isinstance(values, list)
            else []
        )
    else:
        for key in ("min_value", "max_value"):
            bound = raw.get(key)
            attribute[key] = (
                str(bound)[:MAX_BOUND_TEXT]
                if isinstance(bound, (str, int, float)) and not isinstance(bound, bool)
                else None
            )
    return attribute


def _value(field: Field, value):
    """``value`` cleaned for ``field``, or _DROP."""
    if value is None:
        return None if field.nullable else _DROP
    if field.kind == "bool":
        return value if isinstance(value, bool) else _DROP
    if field.kind == "int":
        return _number(value, int, field)
    if field.kind == "float":
        return _number(value, float, field)
    if field.kind == "str":
        if not isinstance(value, str):
            return _DROP
        text = value.strip()[: int(field.high)]
        return text if PREFIX_SHAPE.match(text) else _DROP
    if not isinstance(value, list):
        return _DROP
    if field.kind == "ints":
        items = [_number(v, int, field) for v in value[:MAX_CARDINALITIES]]
        return [v for v in items if v is not _DROP]
    if field.kind == "floats":
        items = [_number(v, float, field) for v in value[:MAX_MANUAL_ATTRIBUTES]]
        return [v for v in items if v is not _DROP]
    if field.kind == "bools":
        return [v is True for v in value[:MAX_MANUAL_ATTRIBUTES]]
    attributes = [_attribute(v) for v in value[:MAX_MANUAL_ATTRIBUTES]]
    return [a for a in attributes if a is not None]


def clean_params(raw) -> dict:
    """The keys of ``raw`` that Params has, each of its type and within its
    limits. Anything else is left out."""
    if not isinstance(raw, dict):
        return {}
    cleaned = {}
    for key, value in raw.items():
        field = FIELDS.get(key)
        if field is None:
            continue
        value = _value(field, value)
        if value is not _DROP:
            cleaned[key] = value
    return cleaned
