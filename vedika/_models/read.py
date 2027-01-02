"""Reading a reply: a field that may be missing or carry another name."""

from typing import Any, Dict


def _dict(value: Any) -> Dict[str, Any]:
    """``value`` when it is an object, else an empty one."""
    return value if isinstance(value, dict) else {}


def _first(data: Dict[str, Any], *names: str, default: Any = None) -> Any:
    """The first of ``names`` that ``data`` holds with a value."""
    for name in names:
        if data.get(name) is not None:
            return data[name]
    return default


def _metadata_value(metadata: Dict[str, Any], key: str, kind: type) -> Any:
    """``metadata[key]`` when it has the expected JSON type, else None."""
    value = metadata.get(key)
    return value if isinstance(value, kind) else None
