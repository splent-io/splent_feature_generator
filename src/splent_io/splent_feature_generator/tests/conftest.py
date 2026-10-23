import sys
from pathlib import Path

from splent_framework.fixtures.fixtures import *  # noqa: F401,F403

# fm_generator is not a dependency of the feature: the browser installs its
# wheel, and its source lives in vendor/ at the repository root. Putting that
# directory first on the path runs the engine, contract and output tests
# wherever the tests run from a checkout, feature:test and the release gate
# included, against the source the wheel is built from. An installed feature
# has no vendor/, so there they still skip.
_VENDOR = Path(__file__).resolve().parents[4] / "vendor"
if (_VENDOR / "pyproject.toml").is_file() and str(_VENDOR) not in sys.path:
    sys.path.insert(0, str(_VENDOR))
