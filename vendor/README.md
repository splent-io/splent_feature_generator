# fm_generator (vendored)

DiversoLab's random UVL feature-model generator, kept in-tree. The feature
never imports it at runtime: the browser installs
`assets/js/fm_generator-0.0.1-py3-none-any.whl` into Pyodide and runs it
there. This source is what that wheel is built from, and what the engine
and contract tests exercise.

The tests need nothing installed for it: `tests/conftest.py` puts this
directory first on the path whenever they run from a checkout, so
`splent feature:test generator` and the release gate run them. Only an
installed feature, which has no `vendor/`, skips them.

After changing the source, rebuild the wheel the browser loads:

```bash
pip wheel ./vendor --no-deps -w src/splent_io/splent_feature_generator/assets/js
```

The wheel's file name carries the version in `pyproject.toml`, and
`assets/js/scripts.js` lists that file name in `WHEELS`, so a new version
means updating that list and recompiling the bundle.

## License

Copyright (C) DiversoLab, Universidad de Sevilla.

fm_generator is free software, licensed like the feature under the GNU
Lesser General Public License, version 3 or (at your option) any later
version (`LGPL-3.0-or-later`). `COPYING` and `COPYING.LESSER` hold the
texts, and the wheel carries both in its `.dist-info/licenses`.

## Dependencies

The wheel declares `Requires-Dist: flamapy~=2.5.0`, the library it imports.
In the browser that is metadata only: `scripts.js` installs every wheel
with `micropip.install(url, deps=False)`, so micropip never reads the
requirement and downloads nothing for it. flamapy 2.5.0 comes from the
wheels served next to this one. `pip install -e ./vendor` does honour it,
and installs flamapy when the environment lacks it.
