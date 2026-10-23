"""The wizard's steps, drawn by the server.

The list of steps was Metronic's stepper markup (stepper-item,
stepper-icon, data-kt-stepper-element), which only Metronic's stylesheet
drew. The wizard has a URL per step, so the server knows which one is
open: index.html draws the list in markup of its own from current_step, a
step done with a check, the open one as the current step and the rest with
their number. The list lives inside #stepper_generator, the subtree
wizard-spa.js swaps on Next and Previous, so a step reached without a page
load shows the right one too.
"""

import re

import pytest

from .test_wizard_swap import FILLED

STEP = re.compile(
    r'<li class="gen-stepper-item is-(?P<state>\w+)"(?P<attrs>[^>]*)>'
    r"(?P<body>.*?)</li>",
    re.S,
)


@pytest.fixture
def client(test_app):
    with test_app.test_client() as c:
        yield c


def _steps(client, n):
    """Fill steps 1 to N-1 and return the list of step N's page."""
    for i, data in enumerate(FILLED[: n - 1], start=1):
        r = client.post(f"/generator/random/step{i}", data=data)
        assert r.status_code == 302, (i, r.status_code)
    r = client.get(f"/generator/random/step{n}")
    assert r.status_code == 200
    return list(STEP.finditer(r.get_data(as_text=True)))


@pytest.mark.parametrize("current", [1, 3, 6])
def test_the_list_marks_the_steps_done_the_current_and_those_to_come(client, current):
    steps = _steps(client, current)

    assert len(steps) == 6
    for i, step in enumerate(steps, start=1):
        checked = 'data-feather="check"' in step["body"]
        marked = 'aria-current="step"' in step["attrs"]
        if i < current:
            assert step["state"] == "completed"
            assert checked, f"step {i} is done and shows no check"
            assert f"Step {i}, done:" in step["body"]
        elif i == current:
            assert step["state"] == "current"
            assert marked
            assert not checked
        else:
            assert step["state"] == "pending"
            assert not checked
        assert marked == (i == current)


def test_the_list_is_inside_what_the_wizard_swaps(client):
    """A list outside #stepper_generator would stay on the step the page
    was loaded on while the form beside it moves on."""
    html = client.get("/generator/random/step1").get_data(as_text=True)

    assert html.index('class="gen-stepper"') > html.index('id="stepper_generator"')
