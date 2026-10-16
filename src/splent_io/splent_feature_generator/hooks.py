"""Template hooks for splent_feature_generator.

uvlhub lists "Generate models" in the sidebar for everyone, fourth after
Explore, Dashboard and Team. The pages load their own scripts (Pyodide and
the bundle are ES modules), so nothing goes into layout.scripts.
"""

from flask import request, url_for

from splent_framework.hooks.template_hooks import register_template_hook


def generator_sidebar_link():
    endpoint = request.endpoint or ""
    active = "active" if endpoint.startswith("generator.") else ""
    return f"""
    <div class="menu-item">
        <a class="menu-link {active}" href="{url_for("generator.landing")}">
            <span class="menu-icon">
                <i class="ki-duotone ki-abstract-26 fs-2">
                    <span class="path1"></span>
                    <span class="path2"></span>
                </i>
            </span>
            <span class="menu-title">Generate models</span>
        </a>
    </div>
    """


register_template_hook("layout.sidebar.top", generator_sidebar_link, order=40)
