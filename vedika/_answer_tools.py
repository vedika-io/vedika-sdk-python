"""The request fields for your own tools. They need ``speed="pro-ultra"``.

``tools`` is a list of dicts with ``name`` (1 to 128 letters, digits, ``_`` or
``-``), ``description`` and ``inputSchema`` (any schema the model API takes).
A tool of the model API that your app runs has a ``type`` that starts with
``bash_``, ``text_editor_``, ``computer_``, ``browser_``, ``memory_`` or
``wait_``. The toolsets ``computer_toolset_20260801`` and
``browser_toolset_20260801`` take no ``name``, and each of their calls carries
``toolsetName``. Every other key of a
tool is sent as written. ``tool_choice`` says
which tool the model may or must call. A turn that stops on your tools returns
``tool_calls`` (on the stream, also a ``tool_use`` event): run them, then ask the same question again with
``tool_turn_id`` and ``tool_results``, one dict for each call: ``toolUseId``,
``content`` (text, content blocks or JSON) and, when the tool failed,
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
