"""python-sat, which "Ensure satisfiable" asks (D16).

It was missing from the browser: no wheel was served and nothing installed
it, and the engine counted the ImportError as a satisfiable model, so the
option did nothing. The wheel is now the build Pyodide publishes for the
runtime the feature ships, declared in splent.vendored of
frontend/package.json, fetched by the release, checked against its sha256
and served from assets/dist/pyodide/ with the others. These tests read the
files as they are, so they need neither Pyodide nor python-sat; the ones
that read the runtime's lock or the wheel itself need a build (or, in a
checkout, frontend/node_modules).
"""

import hashlib
import json
import re
import zipfile
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve()
_FEATURE = _HERE.parents[2]
_FRONTEND = _HERE.parents[5] / "frontend"
_JS = _FEATURE / "assets" / "js"
_SERVED = _FEATURE / "assets" / "dist" / "pyodide"


def _first(*paths: Path) -> Path | None:
    return next((path for path in paths if path.is_file()), None)


def _package() -> dict:
    if not (_FRONTEND / "package.json").is_file():
        pytest.skip("frontend/ lives in the repository only")
    return json.loads((_FRONTEND / "package.json").read_text())


def _vendored() -> dict[str, dict]:
    return {entry["name"]: entry for entry in _package()["splent"]["vendored"]}


def _lock() -> dict:
    found = _first(
        _SERVED / "pyodide-lock.json",
        _FRONTEND / "node_modules" / "pyodide" / "pyodide-lock.json",
    )
    if found is None:
        pytest.skip("no build, and no frontend/node_modules: the runtime is npm's")
    return json.loads(found.read_text())


def _wheels() -> list[str]:
    scripts = (_JS / "scripts.js").read_text()
    block = re.search(r"const WHEELS = \[(.*?)\];", scripts, re.S).group(1)
    return re.findall(r'"([^"]+\.whl)"', block)


def test_the_wheel_is_the_one_pyodide_lists_for_its_runtime():
    listed = _lock()["packages"]["python-sat"]
    entry = _vendored()["python-sat"]
    assert entry["path"] == f"dist/pyodide/{listed['file_name']}"
    assert entry["sha256"] == listed["sha256"]
    assert entry["source"].endswith(
        f"/v{_lock()['info']['version']}/full/" + listed["file_name"]
    )


def test_the_wheel_is_built_for_the_runtime_served():
    info = _lock()["info"]
    python = "cp" + "".join(info["python"].split(".")[:2])
    name = _vendored()["python-sat"]["path"].rsplit("/", 1)[1]
    tags = name[: -len(".whl")].split("-")[-3:]
    assert tags == [python, python, f"pyodide_{info['abi_version']}_wasm32"]


def test_scripts_js_installs_it():
    assert _vendored()["python-sat"]["path"].rsplit("/", 1)[1] in _wheels()


def test_every_wheel_scripts_js_installs_is_declared_and_served():
    declared = {entry["path"] for entry in _vendored().values()}
    missing = [n for n in _wheels() if f"dist/pyodide/{n}" not in declared]
    assert not missing
    if _SERVED.is_dir():
        assert not [n for n in _wheels() if not (_SERVED / n).is_file()]


def test_the_packages_pyodide_loads_itself_are_the_ones_its_lock_names():
    lock = _lock()["packages"]
    for name in ("micropip", "packaging"):
        entry = _vendored()[name]
        assert entry["path"] == f"dist/pyodide/{lock[name]['file_name']}"
        assert entry["sha256"] == lock[name]["sha256"]


def test_what_it_depends_on_is_installed_too():
    depends = _lock()["packages"]["python-sat"]["depends"]
    installed = {name.split("-")[0].lower() for name in _wheels()}
    assert {dep.replace("-", "_") for dep in depends} <= installed


def test_its_license_and_its_solvers_are_shipped():
    entry = _vendored()["python-sat"]
    name = entry["path"].rsplit("/", 1)[1]
    wheel = _first(_SERVED / name, _FRONTEND / "vendored" / name)
    if wheel is None:
        pytest.skip("the wheel is fetched by feature:compile and the release")
    assert hashlib.sha256(wheel.read_bytes()).hexdigest() == entry["sha256"]
    with zipfile.ZipFile(wheel) as whl:
        licenses = [n for n in whl.namelist() if n.endswith("licenses/LICENSE.txt")]
        assert licenses
        assert "MIT License" in whl.read(licenses[0]).decode()
    notice_path = _package()["splent"]["licenseTexts"]["python-sat"]
    notice = (_FRONTEND / notice_path).read_text()
    for solver in ("CaDiCaL", "Glucose 3.0", "Glucose 4.1", "MiniSat", "MergeSat"):
        assert solver in notice, solver


def test_the_wrapper_reports_what_the_solver_said():
    wrapper = _first(
        _SERVED / "fmgen_wrapper.py", _FRONTEND / "pyodide" / "fmgen_wrapper.py"
    )
    assert wrapper is not None, "fmgen_wrapper.py is in frontend/pyodide/"
    assert '"satisfiable": gen.last_satisfiable' in wrapper.read_text()
