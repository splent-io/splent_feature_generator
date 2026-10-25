"""What the random wizard keeps in the session, and when the browser may
generate from it (UV-6): one schema for every write, the saved forms cut to
their own fields, and step 6 only once every step before it passed its
validator."""

import pytest

from splent_io.splent_feature_generator.params import FIELDS
from splent_io.splent_feature_generator.wizard import MAX_FORM_VALUE

STEP_FORMS = {
    1: {"num_models_val": "3", "seed": "7", "name_prefix": "fm"},
    2: {},
    3: {
        "num_features_min": "6",
        "num_features_max": "10",
        "max_tree_depth": "3",
        "dist_optional": "0.3",
        "dist_mandatory": "0.3",
        "dist_alternative": "0.2",
        "dist_or": "0.2",
    },
    4: {
        "num_constraints_min": "2",
        "num_constraints_max": "4",
        "extra_constraint_repr": "1",
        "vars_per_ctc_min": "1",
        "vars_per_ctc_max": "3",
        "prob_not": "0.2",
        "prob_and": "0.4",
        "prob_or": "0.2",
        "prob_implies": "0.2",
        "prob_equiv": "0.2",
    },
    5: {
        "random_attributes": "on",
        "min_attributes": "1",
        "max_attributes": "3",
        "dist_boolean": "1.0",
    },
    6: {"ensure_satisfiable": "on"},
}


def _post(client, step, nav="next", **changes):
    data = {**STEP_FORMS[step], **changes, "nav": nav}
    return client.post(f"/generator/random/step{step}", data=data)


def _through(client, last):
    for step in range(1, last + 1):
        response = _post(client, step)
        assert response.status_code == 302, (step, response.status_code)


def _session(client):
    with client.session_transaction() as session:
        return dict(session)


@pytest.fixture
def wizard(test_client):
    test_client.get("/generator")
    return test_client


def test_step_6_waits_for_the_steps_before_it(wizard):
    response = wizard.get("/generator/random/step6")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/generator/random/step1")


def test_a_step_waits_for_the_one_before_it(wizard):
    _through(wizard, 2)

    response = wizard.get("/generator/random/step4")

    assert response.headers["Location"].endswith("/generator/random/step3")


def test_params_json_names_the_steps_missing(wizard):
    _through(wizard, 2)

    response = wizard.get("/generator/random/params-json")

    assert response.status_code == 400
    assert response.get_json()["missing"] == [3, 4, 5]


def test_a_full_run_hands_the_browser_what_the_steps_accepted(wizard):
    _through(wizard, 6)

    response = wizard.get("/generator/random/params-json")

    assert response.status_code == 200
    params = response.get_json()
    assert set(params) <= set(FIELDS)
    assert params["NUM_MODELS"] == 3
    assert params["NAME_PREFIX"] == "fm"
    assert params["ENSURE_SATISFIABLE"] is True


def test_step_6_opens_after_steps_1_to_5(wizard):
    _through(wizard, 5)

    assert wizard.get("/generator/random/step6").status_code == 200


def test_a_name_prefix_that_makes_paths_is_refused(wizard):
    response = _post(wizard, 1, name_prefix="../outside")

    assert response.status_code == 200
    assert b"Name prefix may only have" in response.data
    assert "params" not in _session(wizard)


def test_previous_with_a_word_in_a_number_keeps_what_was_stored(wizard):
    """It used to apply the form as it came, and int() answered 500."""
    _through(wizard, 3)
    before = _session(wizard)["params"]

    response = _post(wizard, 3, nav="prev", num_features_min="many")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/generator/random/step2")
    assert _session(wizard)["params"] == before
    # The form as typed is kept, for when the visitor comes back.
    assert _session(wizard)["wizard"]["3"]["num_features_min"] == "many"


def test_previous_with_valid_values_stores_them(wizard):
    _through(wizard, 3)

    _post(wizard, 3, nav="prev", num_features_max="12")

    assert _session(wizard)["params"]["MAX_FEATURES"] == 12


def test_a_word_in_a_feature_cardinality_is_an_error_not_a_500(wizard):
    _through(wizard, 1)
    _post(wizard, 2, feature_cardinality="on", arithmetic_level="on")

    response = _post(
        wizard,
        3,
        prob_fc="0.1",
        min_feature_cardinality="two",
        max_feature_cardinality="5",
    )

    assert response.status_code == 200
    assert b"Feature cardinality must be a whole number." in response.data


def test_a_saved_form_keeps_only_the_fields_of_its_step(wizard):
    _through(wizard, 2)

    _post(
        wizard,
        3,
        num_features_min="x" * 10_000,
        injected="y" * 10_000,
        attr_name_0="not on step 3",
    )

    saved = _session(wizard)["wizard"]["3"]
    assert "injected" not in saved
    assert "attr_name_0" not in saved
    assert len(saved["num_features_min"]) == MAX_FORM_VALUE


def test_the_summary_is_drawn_from_the_draft_and_stores_nothing(wizard):
    _through(wizard, 1)
    before = _session(wizard)["params"]

    response = wizard.post(
        "/generator/random/summary-refresh/1",
        data={"num_models_val": "9", "name_prefix": "x" * 5000},
    )

    assert response.status_code == 200
    assert _session(wizard)["params"] == before


def test_changing_an_earlier_step_asks_the_later_ones_again(wizard):
    """Step 4 accepted its constraints against step 3's tree; a new tree
    sends the visitor through step 4 again before step 6 opens."""
    _through(wizard, 6)

    _post(wizard, 3, num_features_max="20")

    assert _session(wizard)["wizard_done"] == [1, 2, 3]
    response = wizard.get("/generator/random/step6")
    assert response.headers["Location"].endswith("/generator/random/step4")


def test_the_same_values_again_keep_the_later_steps(wizard):
    _through(wizard, 6)

    _post(wizard, 3)

    assert _session(wizard)["wizard_done"] == [1, 2, 3, 4, 5, 6]


def test_the_landing_starts_a_new_run(wizard):
    _through(wizard, 3)

    wizard.get("/generator")

    session = _session(wizard)
    assert not {"params", "wizard", "wizard_done"} & set(session)
