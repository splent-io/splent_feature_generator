"""The wheel the browser installs is the vendored source, built.

Pyodide installs assets/js/fm_generator-<version>-py3-none-any.whl and never
sees vendor/, so a source change that skips the rebuild in vendor/README.md
passes the engine tests and never reaches a user. The wheel served before
0.1.0 was such a build: its error messages were the Spanish ones the source
had already replaced. These tests read the wheel as a zip, so they need
neither flamapy nor fm_generator installed, except the import check.
"""

import importlib
import pkgutil
import re
import tomllib
import zipfile
from pathlib import Path

import pytest

_HERE = Path(__file__).resolve()
_FEATURE = _HERE.parents[2]
_VENDOR = _HERE.parents[5] / "vendor"

if not (_VENDOR / "pyproject.toml").is_file():
    pytest.skip("vendor/ lives in the repository only", allow_module_level=True)

_PROJECT = tomllib.loads((_VENDOR / "pyproject.toml").read_text())["project"]
_WHEEL_NAME = f"fm_generator-{_PROJECT['version']}-py3-none-any.whl"
_WHEEL = _FEATURE / "assets" / "js" / _WHEEL_NAME
_DIST_INFO = f"fm_generator-{_PROJECT['version']}.dist-info"


def _metadata() -> dict[str, list[str]]:
    with zipfile.ZipFile(_WHEEL) as whl:
        text = whl.read(f"{_DIST_INFO}/METADATA").decode()
    fields: dict[str, list[str]] = {}
    for line in text.split("\n\n", 1)[0].splitlines():
        key, _, value = line.partition(": ")
        fields.setdefault(key, []).append(value)
    return fields


def _vendored_sources() -> dict[str, bytes]:
    return {
        path.relative_to(_VENDOR).as_posix(): path.read_bytes()
        for path in (_VENDOR / "fm_generator").rglob("*.py")
        if "__pycache__" not in path.parts
    }


def test_wheel_is_the_one_scripts_js_installs():
    assert _WHEEL.is_file(), f"{_WHEEL_NAME} is missing; rebuild it (vendor/README.md)"
    scripts = (_FEATURE / "assets" / "js" / "scripts.js").read_text()
    wheels = re.search(r"const WHEELS = \[(.*?)\];", scripts, re.S).group(1)
    assert f'"{_WHEEL_NAME}"' in wheels
    assert _metadata()["Version"] == [_PROJECT["version"]]


def test_wheel_modules_are_the_vendored_source():
    with zipfile.ZipFile(_WHEEL) as whl:
        packaged = {
            name: whl.read(name)
            for name in whl.namelist()
            if name.startswith("fm_generator/") and name.endswith(".py")
        }
    sources = _vendored_sources()
    assert sorted(packaged) == sorted(sources)
    stale = [name for name, data in sources.items() if packaged[name] != data]
    assert not stale, f"rebuild the wheel (vendor/README.md), stale: {stale}"


def test_wheel_carries_its_license():
    metadata = _metadata()
    assert metadata["License-Expression"] == [_PROJECT["license"]]
    with zipfile.ZipFile(_WHEEL) as whl:
        for name in _PROJECT["license-files"]:
            packaged = whl.read(f"{_DIST_INFO}/licenses/{name}")
            assert packaged == (_VENDOR / name).read_bytes(), name


def test_every_vendored_module_imports(monkeypatch):
    """Two stubs imported a flamapy metamodel that never existed and went
    into every wheel unnoticed, because nothing imported them."""
    pytest.importorskip("flamapy")
    monkeypatch.syspath_prepend(str(_VENDOR))
    package = importlib.import_module("fm_generator")
    for module in pkgutil.walk_packages(package.__path__, "fm_generator."):
        importlib.import_module(module.name)
