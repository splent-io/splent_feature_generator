from flask_babel import lazy_gettext as _l
from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.nav.menu_registry import register_menu_item

generator_bp = create_blueprint(__name__)


def init_feature(app):
    register_menus()


def register_menus():
    """Generate models, in the site section of the application shell's sidebar.

    The generator runs in the visitor's browser and asks for no account, so
    the entry is for everyone, current on every page of the wizard and of
    the LLM generator. A product moves it with order = { generator = ... }
    in its [tool.splent.layout.menu], or drops it with hide.
    """
    register_menu_item(
        "generator",
        _l("Generate models"),
        endpoint="generator.landing",
        icon="cpu",
        section="site",
        order=40,
        match="generator.",
    )


def inject_context_vars(app):
    return {}
