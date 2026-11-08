# fm_generator (vendored)

uvlhub's random UVL feature-model generator, kept in-tree. It came into
uvlhub with the random wizard (monolith commit 1da2fce) and was rewritten
there (7a58a6f). The feature never imports it at runtime: the browser
installs `fm_generator-<version>-py3-none-any.whl`, which the feature keeps
in `frontend/wheels/` and serves from `assets/dist/pyodide/`, into Pyodide
and runs it there. This source is what that wheel is built from, and what
the engine and contract tests exercise.

The tests need nothing installed for it: `tests/conftest.py` puts this
directory first on the path whenever they run from a checkout, so
`splent feature:test generator` and the release gate run them. Only an
installed feature, which has no `vendor/`, skips them.

## Rebuilding the wheel

A change to the source, or to anything the wheel carries (its metadata,
its license), needs a new version in `pyproject.toml`, so that one file
name always names one build. 0.0.1 is the build uvlhub 2.12.1 serves;
0.0.2 is the first one built here. 0.0.3 says what the SAT solver found
(`FmgeneratorModel.last_satisfiable`: True, False, or None when it was not
asked or could not answer, where 0.0.2 counted a missing solver as
satisfiable), and builds the manual attributes the wizard keeps as dicts.
0.0.4 declares flamapy 2.6.0, the release the browser installs. With the
version bumped, from the
feature root:

```bash
git rm frontend/wheels/fm_generator-*.whl
pip wheel ./vendor --no-deps -w frontend/wheels
sha256sum frontend/wheels/fm_generator-*.whl
```

Then put the new file name in `WHEELS` in `assets/js/scripts.js`, and the
new version, file name and sha256 in its entry of `splent.vendored` in
`frontend/package.json`, and recompile the bundle.
`tests/unit/test_vendor_wheel.py` fails until the wheel, its declaration,
its name in `WHEELS` and the source agree.

## License

fm_generator is free software under the GNU General Public License,
version 3 or (at your option) any later version (`GPL-3.0-or-later`).
`COPYING` holds the text, and the wheel carries it in its
`.dist-info/licenses`.

It is under the same license as the feature, because it cannot run
without flamapy, whose wheels declare GPL-3.0-or-later (they ship the
LGPL-3.0 text, an inconsistency of flamapy 2.5.0 and 2.6.0 themselves), and because it
belongs to the UVL layer, which the OpenHubs line licenses under
GPL-3.0-or-later while the generic hub core stays LGPL-3.0-or-later. Who
holds the copyright is not settled yet, so no holder is named here.

## Dependencies

The wheel declares `Requires-Dist: flamapy~=2.6.0`, the library it imports.
"Ensure satisfiable" also needs python-sat, which flamapy's pysat metamodel
imports: the browser installs the build Pyodide publishes for its runtime,
served next to this one, and the engine tests that ask a solver skip where
it is not installed.
In the browser that is metadata only: `scripts.js` installs every wheel
with `micropip.install(url, deps=False)`, so micropip never reads the
requirement and downloads nothing for it. flamapy 2.6.0 comes from the
wheels served next to this one. `pip install -e ./vendor` does honour it,
and installs flamapy when the environment lacks it.
