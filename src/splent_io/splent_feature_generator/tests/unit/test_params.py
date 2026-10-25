"""The one schema of the generator's parameters (params.py, UV-6): what the
session may hold, whatever a form or a draft posted."""

import pytest

from splent_io.splent_feature_generator.params import (
    FIELDS,
    MAX_FEATURES,
    MAX_MANUAL_ATTRIBUTES,
    MAX_PREFIX,
    MAX_SEED,
    clean_params,
)


def test_a_key_params_does_not_have_is_dropped():
    assert clean_params({"NUM_MODELS": 3, "__class__": "x", "evil": "y" * 10}) == {
        "NUM_MODELS": 3
    }


def test_anything_but_a_dict_is_nothing():
    assert clean_params(None) == {}
    assert clean_params(["NUM_MODELS"]) == {}


@pytest.mark.parametrize(
    "key, value",
    [
        ("NUM_MODELS", "5"),
        ("NUM_MODELS", True),
        ("NUM_MODELS", 2.5),
        ("DIST_OR", "0.2"),
        ("ARITHMETIC_LEVEL", "on"),
        ("NAME_PREFIX", 12),
        ("ATTRIBUTES_LIST", "[]"),
        ("SEED", None),
    ],
)
def test_a_value_of_the_wrong_type_is_dropped(key, value):
    assert clean_params({key: value}) == {}


@pytest.mark.parametrize(
    "key, value, kept",
    [
        ("NUM_MODELS", 0, 1),
        ("NUM_MODELS", 10**9, 1000),
        ("SEED", 10**40, MAX_SEED),
        ("MAX_FEATURES", 10**7, MAX_FEATURES),
        ("DIST_OR", 1.5, 1.0),
        ("PROB_NOT", -0.5, 0.0),
        ("MIN_ATTRIBUTES", 5000, 1000),
    ],
)
def test_a_number_out_of_range_is_brought_to_its_limit(key, value, kept):
    assert clean_params({key: value}) == {key: kept}


def test_a_whole_float_counts_as_an_int():
    assert clean_params({"NUM_MODELS": 4.0}) == {"NUM_MODELS": 4}


def test_min_and_max_attributes_may_be_none_in_manual_mode():
    assert clean_params({"MIN_ATTRIBUTES": None, "MAX_ATTRIBUTES": None}) == {
        "MIN_ATTRIBUTES": None,
        "MAX_ATTRIBUTES": None,
    }


def test_the_name_prefix_is_bounded_and_safe_for_a_file_name():
    assert clean_params({"NAME_PREFIX": " fm_v2-"}) == {"NAME_PREFIX": "fm_v2-"}
    assert clean_params({"NAME_PREFIX": "a" * 500}) == {"NAME_PREFIX": "a" * MAX_PREFIX}
    assert clean_params({"NAME_PREFIX": "../escape"}) == {}
    assert clean_params({"NAME_PREFIX": "a/b"}) == {}


def test_cardinality_lists_hold_whole_numbers_only():
    cleaned = clean_params(
        {"MIN_FEATURE_CARDINALITY": [2, "x", 3.5, 4], "MAX_FEATURE_CARDINALITY": 5}
    )
    assert cleaned == {"MIN_FEATURE_CARDINALITY": [2, 4]}


def test_manual_attributes_keep_only_what_the_engine_reads():
    cleaned = clean_params(
        {
            "ATTRIBUTES_LIST": [
                {
                    "name": " cost ",
                    "type": "Integer",
                    "min_value": "1",
                    "max_value": "9",
                    "attach_probability": 0.5,
                    "use_in_constraints": True,
                    "script": "<x>",
                },
                {"name": "on", "type": "Boolean", "value": [True, "no", False, True]},
                {"name": "bad", "type": "Vector"},
                "not a dict",
            ]
        }
    )
    assert cleaned["ATTRIBUTES_LIST"] == [
        {
            "name": "cost",
            "type": "Integer",
            "attach_probability": 0.5,
            "use_in_constraints": True,
            "min_value": "1",
            "max_value": "9",
        },
        {
            "name": "on",
            "type": "Boolean",
            "attach_probability": 1.0,
            "use_in_constraints": False,
            "value": [True, False],
        },
    ]


def test_the_manual_lists_are_bounded():
    many = [{"name": f"a{i}", "type": "Boolean"} for i in range(500)]
    cleaned = clean_params(
        {
            "ATTRIBUTES_LIST": many,
            "ATTRIBUTE_ATTACH_PROBS": [0.5] * 500,
            "ATTRIBUTE_IN_CONSTRAINTS": [True] * 500,
        }
    )
    assert len(cleaned["ATTRIBUTES_LIST"]) == MAX_MANUAL_ATTRIBUTES
    assert len(cleaned["ATTRIBUTE_ATTACH_PROBS"]) == MAX_MANUAL_ATTRIBUTES
    assert len(cleaned["ATTRIBUTE_IN_CONSTRAINTS"]) == MAX_MANUAL_ATTRIBUTES


def test_the_schema_names_fields_of_params():
    """Every key it keeps is a field of fm_generator's Params, so the
    browser's Params(**params) never meets a keyword it does not take."""
    pytest.importorskip("flamapy")  # dev-only, see vendor/README.md
    from dataclasses import fields

    from fm_generator.FMGenerator.models.config import Params

    assert set(FIELDS) <= {field.name for field in fields(Params)}
