"""python-sat, which "Ensure satisfiable" asks (D16).

It was missing from the browser: no wheel was served and nothing installed
it, and the engine counted the ImportError as a satisfiable model, so the
option did nothing. The wheel is now the build Pyodide publishes for the
runtime the feature ships, installed with the others. These tests read the
files as they are, so they need neither Pyodide nor python-sat.
"""

import hashlib
import json
import re
import zipfile
from pathlib import Path

_JS = Path(__file__).resolve().parents[2] / "assets" / "js"
_LOCK = json.loads((_JS / "pyodide" / "pyodide-lock.json").read_text())
_ENTRY = _LOCK["packages"]["python-sat"]
_WHEEL = _JS / _ENTRY["file_name"]


def _wheels() -> list[str]:
    scripts = (_JS / "scripts.js").read_text()
    block = re.search(r"const WHEELS = \[(.*?)\];", scripts, re.S).group(1)
    return re.findall(r'"([^"]+\.whl)"', block)


def test_the_wheel_is_the_one_pyodide_lists_for_its_runtime():
    assert _WHEEL.is_file(), f"{_WHEEL.name} is missing from assets/js"
    assert hashlib.sha256(_WHEEL.read_bytes()).hexdigest() == _ENTRY["sha256"]


def test_the_wheel_is_built_for_the_runtime_served():
    info = _LOCK["info"]
    python = "cp" + "".join(info["python"].split(".")[:2])
    tags = _WHEEL.name[: -len(".whl")].split("-")[-3:]
    assert tags == [python, python, f"pyodide_{info['abi_version']}_wasm32"]


def test_scripts_js_installs_it():
    assert _WHEEL.name in _wheels()


def test_every_wheel_scripts_js_installs_is_served():
    missing = [name for name in _wheels() if not (_JS / name).is_file()]
    assert not missing


def test_what_it_depends_on_is_installed_too():
    installed = {name.split("-")[0].lower() for name in _wheels()}
    assert {dep.replace("-", "_") for dep in _ENTRY["depends"]} <= installed


def test_its_license_and_its_solvers_are_shipped():
    with zipfile.ZipFile(_WHEEL) as whl:
        licenses = [n for n in whl.namelist() if n.endswith("licenses/LICENSE.txt")]
        assert licenses
        assert "MIT License" in whl.read(licenses[0]).decode()
    notice = (_JS / "wheels.LICENSE").read_text()
    assert _WHEEL.name in notice
    for solver in ("CaDiCaL", "Glucose 3.0", "Glucose 4.1", "MiniSat", "MergeSat"):
        assert solver in notice, solver


def test_the_wrapper_reports_what_the_solver_said():
    wrapper = (_JS / "fmgen_wrapper.py").read_text()
    assert '"satisfiable": gen.last_satisfiable' in wrapper
