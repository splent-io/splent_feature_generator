"""
Functional tests for splent_feature_generator.

The wizard itself is covered by test_wizard_flow.py; these check what the
product sees around it: the sidebar entry and the CSRF token the wizard form
needs now that SPLENT protects every POST.
"""

from flask import url_for


def test_index_is_reachable(test_client):
    response = test_client.get("/generator")
    assert response.status_code == 200


def test_sidebar_links_generator(test_client):
    with test_client.application.test_request_context():
        href = url_for("generator.landing")
    response = test_client.get("/")
    assert b"Generate models" in response.data
    assert f'href="{href}"'.encode() in response.data


def test_wizard_form_carries_csrf_token(test_client):
    response = test_client.get("/generator/random/step1")
    assert response.status_code == 200
    assert b'name="csrf_token"' in response.data
