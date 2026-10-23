"""A step's script has to live inside what wizard-spa.js swaps.

wizard-spa.js keeps the Pyodide runtime alive across the wizard by posting
each step with fetch and swapping #stepper_generator for the one in the
answer, and then running again the scripts the new subtree holds. A script
outside it, in the wizard_scripts block, only runs when its step is the
page loaded, not when Next or Previous swaps the step in.
"""

from html.parser import HTMLParser

import pytest

FILLED = [
    {"num_models_val": "3", "seed": "42", "name_prefix": "fm"},
    {},
    {
        "num_features_min": "5",
        "num_features_max": "20",
        "max_tree_depth": "5",
        "dist_optional": "0.3",
        "dist_mandatory": "0.3",
        "dist_alternative": "0.2",
        "dist_or": "0.2",
        "nav": "next",
    },
    {
        "num_constraints_min": "1",
        "num_constraints_max": "5",
        "extra_constraint_repr": "1",
        "vars_per_ctc_min": "1",
        "vars_per_ctc_max": "3",
        "prob_not": "0.3",
        "prob_and": "0.4",
        "prob_or": "0.2",
        "prob_implies": "0.2",
        "prob_equiv": "0.2",
        "nav": "next",
    },
    {
        "random_attributes": "on",
        "min_attributes": "1",
        "max_attributes": "3",
        "dist_boolean": "1.0",
        "dist_integer": "0.0",
        "dist_real": "0.0",
        "dist_string": "0.0",
        "nav": "next",
    },
]

VOID = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}  # fmt: skip


class _Scripts(HTMLParser):
    """The text of each script, inside the swap root or outside it."""

    def __init__(self):
        super().__init__()
        self.depth = 0
        self.root_depth = None  # depth of #stepper_generator while it is open
        self.inside = []
        self.outside = []
        self._script = None

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.depth += 1
        if dict(attrs).get("id") == "stepper_generator":
            self.root_depth = self.depth
        if tag == "script":
            self._script = []

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if tag == "script" and self._script is not None:
            where = self.inside if self.root_depth is not None else self.outside
            where.append("".join(self._script))
            self._script = None
        if self.root_depth == self.depth:
            self.root_depth = None
        self.depth -= 1

    def handle_data(self, data):
        if self._script is not None:
            self._script.append(data)


@pytest.fixture
def client(test_app):
    with test_app.test_client() as c:
        yield c


def _open_step(client, n):
    """Fill steps 1 to N-1 and parse step N as the browser gets it."""
    for i, data in enumerate(FILLED[: n - 1], start=1):
        r = client.post(f"/generator/random/step{i}", data=data)
        assert r.status_code == 302, (i, r.status_code)
    r = client.get(f"/generator/random/step{n}")
    assert r.status_code == 200
    page = _Scripts()
    page.feed(r.get_data(as_text=True))
    page.close()
    return page


@pytest.mark.parametrize(
    ("step", "marker"),
    [
        (5, "add-attribute-btn"),  # the manual attributes of step 5
        (6, "generate-btn"),  # the Generate button of step 6
    ],
)
def test_a_steps_script_runs_when_the_wizard_swaps_it_in(client, step, marker):
    page = _open_step(client, step)

    assert any(marker in script for script in page.inside)
    assert not any(marker in script for script in page.outside)
