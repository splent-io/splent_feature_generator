"""
Functional tests for splent_feature_generator.

The wizard itself is covered by test_wizard_flow.py and the menu entry by
test_menus.py; these check what the product sees around it: the CSRF token
the wizard form needs now that SPLENT protects every POST, the LLM
page's hub search, which only exists when the product serves explore and
hubfile, and the CodeMirror of the View dialogs, which the feature serves
itself.
"""

import re

import pytest


def test_index_is_reachable(test_client):
    response = test_client.get("/generator")
    assert response.status_code == 200


def test_wizard_form_carries_csrf_token(test_client):
    response = test_client.get("/generator/random/step1")
    assert response.status_code == 200
    assert b'name="csrf_token"' in response.data


_HUB_SEARCH_ENDPOINTS = ("explore.api_search", "hubfile.raw_uvl")


@pytest.fixture
def hub_search_served(test_client, monkeypatch):
    """Make both endpoints the seed picker calls exist, whatever the
    product under test installs. Only the lookup the page makes is faked."""
    for endpoint in _HUB_SEARCH_ENDPOINTS:
        monkeypatch.setitem(test_client.application.view_functions, endpoint, object())


def test_llm_page_offers_hub_search_when_explore_and_hubfile_serve_it(
    test_client, hub_search_served
):
    response = test_client.get("/generator/llm")
    assert response.status_code == 200
    assert b'id="llm_search"' in response.data


@pytest.mark.parametrize("missing", _HUB_SEARCH_ENDPOINTS)
def test_llm_page_drops_hub_search_without_explore_or_hubfile(
    test_client, hub_search_served, monkeypatch, missing
):
    """explore and hubfile are optional for the generator. Without either
    one the picker could only answer with errors, so it is not drawn, and
    the presets and a pasted seed still are."""
    monkeypatch.delitem(test_client.application.view_functions, missing)
    response = test_client.get("/generator/llm")
    assert response.status_code == 200
    assert b'id="llm_search"' not in response.data
    assert b'id="llm_presets"' in response.data
    assert b'id="llm_seed"' in response.data


_CODEMIRROR = re.compile(rb'(?:href|src)="(?P<url>[^"]*codemirror[^"]*)"')


@pytest.mark.parametrize("page", ["/generator/random/step1", "/generator/llm"])
def test_the_view_dialogs_codemirror_comes_from_the_feature(test_client, page):
    """CodeMirror ships in assets/vendor with its licence: the page links
    its two stylesheets and five scripts there, asks no other site for
    them, and the feature serves every one."""
    response = test_client.get(page)
    assert response.status_code == 200
    urls = [m.group("url").decode() for m in _CODEMIRROR.finditer(response.data)]

    assert len(urls) == 7
    for url in urls:
        assert url.startswith("/generator/vendor/codemirror-5.65.16/"), url
        assert test_client.get(url).status_code == 200, url
