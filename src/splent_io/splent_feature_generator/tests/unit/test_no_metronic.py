"""No Metronic left in the feature's own templates, scripts and styles.

uvlhub's previous shell was Metronic, Keenthemes' commercial theme, and the
feature drew with it: keenicons (ki-*), its menu classes, its data-kt-
attributes and its KT* globals. The shell is AdminKit now, which has none of
them, so a leftover draws nothing (a blank icon, an unstyled menu) or calls a
global nobody defines, and its licence lets no product of the line ship it.
`splent check:vendor` looks for the same in a product and the releases it
pins; this guard keeps the working copy clean before there is a release.

The generator also wrote its pages with Metronic's own utility classes
(text-gray-700, badge-light-success, form-control-solid, symbol-label, the
stepper...), which AdminKit leaves unstyled, so the class lists are checked
for those too, and for the Bootstrap 5.3 classes AdminKit's Bootstrap 5.2
does not have.

It reads templates/, assets/ and the Python modules, which drew the sidebar
entry as markup, leaving out vendor/ (libraries the feature ships as they
come), the built dist/, the Pyodide runtime in assets/js/pyodide/ and these
tests, which name what they look for.
"""

import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[2]

PATTERNS = {
    "a keenicon": re.compile(r"(?<![\w-])ki-[a-z][\w-]*"),
    "a Metronic data attribute": re.compile(r"\bdata-kt-"),
    "a Metronic global": re.compile(r"\bKT[A-Z]\w*"),
    "a Metronic menu class": re.compile(
        r"(?<![\w-])menu-(?:item|link|title|icon|sub|arrow|bullet|content"
        r"|column|rounded|accordion)\b"
    ),
    "a Bootstrap 5.3 colour mode": re.compile(r"\bdata-bs-theme\b"),
}

# What a class list (class="...", className = "...", classList.add(...))
# may not hold: Metronic's utilities and components, and what only
# Bootstrap 5.3 has.
FOREIGN_CLASSES = {
    "a Metronic class": re.compile(
        r"text-gray-\d00|badge-light(?:-\w+)?|btn-light-\w+|bg-light-\w+"
        r"|btn-icon|btn-outline|form-(?:control|select)-solid|form-check-(?:solid|custom|sm)"
        r"|input-group-solid|symbol(?:-\w+)?|card-(?:bordered|toolbar|flush)"
        r"|separator(?:-\w+)?|fs-(?:[7-9]|\dx)|flex-(?:stack|center|row-fluid|row-auto)"
        r"|[wh]-(?:\w+-)?\d+px|mw-(?:\w+-)?\d+px|min-w-0|table-row-dashed"
        r"|stepper(?:-\w+)?|notice|path\d"
    ),
    "a Bootstrap 5.3 class": re.compile(
        r"\w+-subtle|(?:\w+-)+emphasis|z-\d|(?:bg|text)-body-\w+|fw-medium"
        r"|focus-ring(?:-\w+)?|icon-link(?:-\w+)?|object-fit-\w+|rounded-[45]"
        r"|border-opacity-\d+|link-(?:offset|underline)(?:-\w+)*"
    ),
}

CLASS_LISTS = (
    re.compile(r"""\bclass(?:Name)?\s*=\s*(["'`])(?P<classes>.*?)\1""", re.S),
    re.compile(r"""classList\.(?:add|remove|toggle)\((?P<classes>[^)]*)\)"""),
)

SKIPPED = {"tests", "vendor", "dist", "node_modules", "__pycache__", "pyodide"}
SUFFIXES = {".html", ".js", ".css", ".py"}


def _skipped(path):
    folders = path.relative_to(PACKAGE).parts[:-1]
    return bool(SKIPPED & set(folders)) or any(f.startswith(".") for f in folders)


def own_files():
    return sorted(
        path
        for path in PACKAGE.rglob("*")
        if path.is_file() and path.suffix in SUFFIXES and not _skipped(path)
    )


def _line(text, offset):
    return text.count("\n", 0, offset) + 1


def test_the_guard_reads_the_feature():
    read = {path.relative_to(PACKAGE).as_posix() for path in own_files()}

    assert "templates/generator/_macros.html" in read
    assert "templates/generator/index.html" in read
    assert "templates/generator/step6.html" in read
    assert "assets/js/llm-page.js" in read
    assert "assets/js/scripts.js" in read
    assert "assets/css/generator.css" in read
    assert "__init__.py" in read
    assert not any(
        name.startswith(("assets/vendor/", "assets/dist/", "assets/js/pyodide/"))
        for name in read
    )


def test_no_metronic_in_the_feature():
    found = []
    for path in own_files():
        text = path.read_text(encoding="utf-8")
        for what, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                found.append(
                    f"{path.relative_to(PACKAGE)}:{_line(text, match.start())}: "
                    f"{what} ({match.group()})"
                )

    assert not found, "Metronic left:\n" + "\n".join(found)


def test_class_lists_hold_bootstrap_5_2_and_the_features_own():
    found = []
    for path in own_files():
        text = path.read_text(encoding="utf-8")
        for class_list in CLASS_LISTS:
            for match in class_list.finditer(text):
                tokens = re.findall(r"[\w-]+", match.group("classes"))
                for token in tokens:
                    for what, pattern in FOREIGN_CLASSES.items():
                        if pattern.fullmatch(token):
                            found.append(
                                f"{path.relative_to(PACKAGE)}:"
                                f"{_line(text, match.start())}: {what} ({token})"
                            )

    assert not found, "Classes the shell does not style:\n" + "\n".join(found)
