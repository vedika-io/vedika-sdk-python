"""Checks on the two parts of a request URL that come from the caller: the host and the path."""

from urllib.parse import quote

from .exceptions import InvalidInputError

# Characters a path segment may carry unescaped (RFC 3986 "pchar"), so that an
# ordinary id gives the same URL it always did.
_PCHAR = "!$&'()*+,;=:@"


def _is_loopback_host(host):
    """True only for genuine loopback: the literal ``localhost`` or a loopback IP
    (127.0.0.0/8, ::1). A DNS name that merely starts with "127." (e.g.
    ``127.attacker.invalid``) is NOT loopback and must not bypass the policy."""
    if not host:
        return False
    import ipaddress
    host = host.strip("[]")
    if host.lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _path_segment(name, value, *, route=False):
    """``value`` as one escaped URL path segment.

    With ``route=True`` the value names an operation (``score/overall``,
    ``dosha/grahan``): it may hold several segments, each held to the same rule.
    Raises ``InvalidInputError`` before anything is sent.
    """
    text = f"{value}" if isinstance(value, (str, int)) and not isinstance(value, bool) else ""
    if route:
        return "/".join(_path_segment(name, part) for part in text.split("/"))
    if text in ("", ".", "..") or "/" in text or "\\" in text:
        raise InvalidInputError(f"{name} is not a valid value for a URL path")
    return quote(text, safe=_PCHAR)
