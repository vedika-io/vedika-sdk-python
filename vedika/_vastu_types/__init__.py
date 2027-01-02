"""Vastu request and response shapes (TypedDict), one file per subject.

These classes (over 1,000) took a large share of every `import vedika` to build, so
vedika.client loads this package on first use of a shape (module __getattr__, PEP 562).
`from vedika.client import VastuAssessmentsRequest` and `vedika.client.VastuAssessmentsRequest`
keep working. `response_data` is generated; do not edit it by hand.
"""

from __future__ import annotations

from typing import Any, Dict

from . import capture, checks, jobs, plans, portfolio, properties, response_data, responses, rooms, scores, shared
from .capture import *  # noqa: F401,F403
from .checks import *  # noqa: F401,F403
from .jobs import *  # noqa: F401,F403
from .plans import *  # noqa: F401,F403
from .portfolio import *  # noqa: F401,F403
from .properties import *  # noqa: F401,F403
from .response_data import *  # noqa: F401,F403
from .responses import *  # noqa: F401,F403
from .rooms import *  # noqa: F401,F403
from .scores import *  # noqa: F401,F403
from .shared import *  # noqa: F401,F403

_FILES = (shared, response_data, capture, plans, jobs, rooms, checks, scores, properties, portfolio, responses)


def exported() -> Dict[str, Any]:
    """Every shape defined here, by name (what vedika.client re-exports)."""
    return {name: shape for file in _FILES for name, shape in vars(file).items() if name.lstrip("_").startswith("Vastu")}


globals().update(exported())
