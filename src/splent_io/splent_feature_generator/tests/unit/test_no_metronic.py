"""No Metronic left in the feature's own templates, scripts and styles.

The line's previous shell was Metronic, Keenthemes' commercial theme, and
the feature drew with it: keenicons (ki-*), its menu classes, its data-kt-
attributes and its KT* globals. The shell is AdminKit now, which has none of
them, so a leftover draws nothing (a blank icon, an unstyled menu) or calls a
global nobody defines, and its licence lets no product of the line ship it.
`splent check:vendor` looks for the same in a product and the releases it
pins; this guard keeps the working copy clean before there is a release.

The generator also wrote its pages with Metronic's own utility classes
(text-gray-700, badge-light-success, form-control-solid, symbol-label, the
stepper...), which AdminKit leaves unstyled, so the class lists are checked
for those too, and for the Bootstrap 5.3 classes AdminKit's Bootstrap 5.2
does not have. A script often picks a class in an expression rather than
in the class list itself (`ok ? "text-bg-success" : "text-bg-danger"`, or
a variable it adds later), so every string literal of the scripts and of
the Jinja tags is checked as well.

It reads templates/, assets/ and the Python modules, which drew the sidebar
entry as markup, leaving out vendor/ (libraries the feature ships as they
come), the built dist/, which serves the Pyodide runtime in dist/pyodide/,
and these tests, which name what they look for.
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

# The string literals of a script, comments left out so that an apostrophe
# in one opens no string. A class picked in a ternary or kept in a variable
# is in one of them, wherever it ends up.
STRING_LITERALS = re.compile(
    r"""//[^\n]*|/\*.*?\*/"""
    r"""|"(?P<double>(?:\\.|[^"\\\n])*)\""""
    r"""|'(?P<single>(?:\\.|[^'\\\n])*)'"""
    r"""|`(?P<backtick>(?:\\.|[^`\\])*)`""",
    re.S,
)
SCRIPTS = re.compile(r"<script\b[^>]*>(?P<code>.*?)</script>", re.S)
JINJA_TAGS = re.compile(r"\{\{.*?\}\}|\{%.*?%\}", re.S)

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


def _foreign_classes(classes):
    """The tokens of ``classes`` the shell does not style, with what each is."""
    for token in re.findall(r"[\w-]+", classes):
        for what, pattern in FOREIGN_CLASSES.items():
            if pattern.fullmatch(token):
                yield what, token


def _code(path, text):
    """The script code of a file, with the offset where each piece starts."""
    if path.suffix == ".js":
        yield 0, text
    elif path.suffix == ".html":
        for match in SCRIPTS.finditer(text):
            yield match.start("code"), match.group("code")
        for match in JINJA_TAGS.finditer(text):
            yield match.start(), match.group()


def _foreign_in_literals(code):
    """(offset, what, token) for each foreign class in the literals of ``code``."""
    for match in STRING_LITERALS.finditer(code):
        literal = next(
            (
                group
                for group in match.group("double", "single", "backtick")
                if group is not None
            ),
            None,
        )
        if literal is None:
            continue
        for what, token in _foreign_classes(literal):
            yield match.start(), what, token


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
                for what, token in _foreign_classes(match.group("classes")):
                    found.append(
                        f"{path.relative_to(PACKAGE)}:"
                        f"{_line(text, match.start())}: {what} ({token})"
                    )

    assert not found, "Classes the shell does not style:\n" + "\n".join(found)


def test_the_guard_reads_classes_picked_in_expressions():
    code = """
        // don't count 'badge-light-info' in a comment
        badge.className = "badge " + (ok ? "badge-light-success" : "text-bg-danger");
        const cls = r.organic ? 'text-bg-success' : 'bg-light-warning';
        load.className = `btn btn-sm ${cached ? "btn-light-primary" : ""}`;
        tile.classList.add(cls, "text-bg-secondary");
    """

    tokens = [token for _, _, token in _foreign_in_literals(code)]

    assert tokens == ["badge-light-success", "bg-light-warning", "btn-light-primary"]


def test_string_literals_of_scripts_hold_no_foreign_class():
    found = []
    for path in own_files():
        text = path.read_text(encoding="utf-8")
        for start, code in _code(path, text):
            for offset, what, token in _foreign_in_literals(code):
                found.append(
                    f"{path.relative_to(PACKAGE)}:"
                    f"{_line(text, start + offset)}: {what} ({token})"
                )

    assert not found, "Classes the shell does not style:\n" + "\n".join(found)
