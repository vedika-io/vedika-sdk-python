"""Agent mode preview: the request fields for your own tools.

Vedika switches agent mode on per API key; on any other key the API ignores
these fields. They need ``speed="pro-ultra"``.

``tools`` is a list of up to 16 dicts with ``name``, ``description`` and
``inputSchema`` (a JSON Schema object, every object with
``additionalProperties`` False). A turn that stops on your tools returns
``tool_calls`` (on the stream, also a ``tool_use`` event): run them, then ask the same question again with
``tool_turn_id`` and ``tool_results``, one dict for each call: ``toolUseId``,
``content`` (text or JSON, up to 12,000 characters) and, when the tool failed,
``isError``.
"""

from __future__ import annotations

from typing import Any, Dict


def answer_tool_fields(tools=None, tool_turn_id=None, tool_results=None) -> Dict[str, Any]:
    """The fields that are set, as wire fields. The API checks them."""
    fields: Dict[str, Any] = {}
    if tools:
        fields["tools"] = list(tools)
    if tool_turn_id:
        fields["toolTurnId"] = tool_turn_id
    if tool_results is not None:
        fields["toolResults"] = list(tool_results)
    return fields
