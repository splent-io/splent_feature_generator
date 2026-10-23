"""The generator's entry in the menu registry.

The sidebar link was a hook in layout.sidebar.top drawn with Metronic's
menu markup, so only a Metronic shell could show it. generator now
registers Generate models in the site section instead, for visitors and
accounts alike, and the shell draws it with its own markup.
"""

import pytest
from flask import url_for
from flask_login import UserMixin, login_user
from splent_framework.hooks.template_hooks import get_template_hooks
from splent_framework.nav import menu_registry
from splent_framework.nav.menu_registry import get_menu_items, menu_sections


class _Account(UserMixin):
    """A signed-in, active account, without needing the product's auth."""

    id = 1
    active = True


@pytest.fixture
def own_menus(test_app, monkeypatch, no_access_policies):
    """The registry's verdict alone: no product hide or order, no policy."""
    monkeypatch.setitem(test_app.config, menu_registry.LAYOUT_MENU_CONFIG, {})


def _entries(test_client, path="/", signed_in=False):
    """{key: (section, entry)} of the sidebar on PATH."""
    with test_client.application.test_request_context(path):
        if signed_in:
            login_user(_Account())
        return {
            entry["key"]: (section["key"], entry)
            for section in menu_sections()
            for entry in section["entries"]
        }


def test_the_entry_is_registered(test_app):
    items = {item.key: item for item in get_menu_items()}

    item = items["generator"]
    assert item.section == "site"
    assert item.endpoint == "generator.landing"
    assert item.icon == "cpu"
    assert item.order == 40
    assert item.roles is None


def test_visitors_see_generate_models_in_the_site_section(test_client, own_menus):
    section, entry = _entries(test_client)["generator"]
    with test_client.application.test_request_context():
        landing = url_for("generator.landing")

    assert section == "site"
    assert entry["label"] == "Generate models"
    assert entry["url"] == landing
    assert entry["icon"] == "cpu"
    assert entry["active"] is False


def test_a_signed_in_account_sees_it_too(test_client, own_menus):
    section, _ = _entries(test_client, signed_in=True)["generator"]

    assert section == "site"


@pytest.mark.parametrize(
    "path", ["/generator", "/generator/random/step3", "/generator/llm"]
)
def test_it_is_current_on_every_generator_page(test_client, own_menus, path):
    entry = _entries(test_client, path)["generator"][1]

    assert entry["active"] is True
    assert entry["aria_current"] == "page"


def test_no_sidebar_hook_is_left(test_app):
    """A shell draws the registry or the slots. A hook kept beside the
    entry would show Generate models twice in a shell that draws both."""
    with test_app.app_context():
        hooks = get_template_hooks("layout.sidebar.top")

    assert not [
        hook
        for hook in hooks
        if getattr(hook, "__module__", "").startswith(
            "splent_io.splent_feature_generator"
        )
    ]
