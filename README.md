# splent_feature_generator

The `generator` feature of a [SPLENT](https://splent.io) product line.

A SPLENT feature is a Python package that a product composes with others:
its models, routes, services, templates and hooks are registered when the
product starts. What this feature provides and requires is listed in the
`[tool.splent.contract]` section of `pyproject.toml`, which
`splent feature:contract --write` keeps in sync with the source.

## Use it in a product

```bash
splent feature:add splent_feature_generator
```

The pages (the landing, the six steps of the random generator and the LLM
generator) extend `shell('app')`, so a product that points the application
shell at another layout (`SPLENT_SHELL_APP`) moves them with it.

They are written in Bootstrap 5.2 and draw their icons with feather, and
take both from the shell: its stylesheet, `window.bootstrap` and
`window.feather`, as AdminKit brings them. The generator starts its own
tooltips and draws the icons of each step the wizard swaps in. What
Bootstrap has no class for (the list of steps, the sliders, the result
list, the UVL preview) is in `assets/css/generator.css`, which the pages
link themselves.

## In the browser

Both generators run in the visitor's browser, on the Pyodide runtime in
`assets/js/pyodide/` and the wheels next to it (`WHEELS` in
`assets/js/scripts.js`), so a batch of models costs the server nothing.
python-sat is among them, the build Pyodide's own index lists for the
runtime shipped: it is what "Ensure satisfiable" asks, and each model then
says whether the solver found it satisfiable, found it not to be after 20
tries, or could not check it. `assets/js/wheels.LICENSE` has the terms of
the wheels that carry none of their own, and of the SAT solvers compiled
into python-sat.

The random wizard keeps its parameters in the session, only the keys and
limits `params.py` declares, and opens step 6 once every step before it
passed its validator.

## Menus

generator registers one entry in the framework's menu registry.

| Key | Section | Order | Icon | Opens | Shown to |
|-----|---------|-------|------|-------|----------|
| `generator` | `site` | 40 | `cpu` | `/generator`, and is current on every generator page | Everyone |

A product hides or reorders it by key in its `[tool.splent.layout.menu]`.
The generator has no sidebar hook any more: a shell that still fills its
sidebar from `layout.sidebar.top` shows no Generate models entry until it
draws the registry.

## Develop

```bash
splent feature:test splent_feature_generator
splent feature:contract splent_feature_generator
```

## Release

```bash
splent feature:release splent_feature_generator --dry-run --bump patch
splent feature:release splent_feature_generator
```

The first command rehearses the release and changes nothing. The second
publishes it to the git forge and to PyPI, and a PyPI version is permanent.
