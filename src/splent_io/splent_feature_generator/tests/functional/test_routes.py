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


_FROM_THE_PAGE = re.compile(rb'<(?:script|link)\b[^>]*(?:href|src)="(?P<url>[^"]+)"')
# A link that names the page, its canonical or alternate address, asks
# nothing of anyone.
_NAMES_THE_PAGE = re.compile(rb'<link\b[^>]*rel="(?:canonical|alternate)"')


@pytest.mark.parametrize("page", ["/generator/random/step1", "/generator/llm"])
def test_the_view_dialogs_codemirror_comes_from_the_feature(test_client, page):
    """CodeMirror comes from npm, in the feature's uvl_editor bundle: the
    page links its stylesheet and its script from the feature's dist/,
    asks no other site for anything, and the feature serves both."""
    response = test_client.get(page)
    assert response.status_code == 200
    urls = [
        m.group("url").decode()
        for m in _FROM_THE_PAGE.finditer(response.data)
        if not _NAMES_THE_PAGE.match(m.group(0))
    ]

    editor = [url for url in urls if "uvl_editor" in url]
    assert sorted(url.split("?")[0] for url in editor) == [
        "/generator/dist/uvl_editor.bundle.js",
        "/generator/dist/uvl_editor.css",
    ]
    for url in editor:
        assert test_client.get(url).status_code == 200, url
    assert not [url for url in urls if url.startswith(("http:", "https:", "//"))]
