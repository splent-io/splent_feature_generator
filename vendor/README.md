# fm_generator (vendored)

uvlhub's in-tree fork of fm_generator, the random UVL feature-model
generator. The feature never imports it at runtime: the browser installs
`assets/js/fm_generator-0.0.1-py3-none-any.whl` into Pyodide and runs it
there. This source is what that wheel is built from, and what the engine
and contract tests exercise.

Install it in the development container to run those tests; without it they
are skipped:

```bash
pip install -e ./vendor        # from the feature root
```

After changing the source, rebuild the wheel the browser loads:

```bash
pip wheel ./vendor --no-deps -w src/splent_io/splent_feature_generator/assets/js
```
