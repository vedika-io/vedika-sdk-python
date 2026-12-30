"""The request fields for your own tools.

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
``isError``. ``run_tools`` does all of that for tools that have a ``run`` function.
"""

from __future__ import annotations

from typing import Any, Dict, List


def answer_tool_fields(tools=None, tool_turn_id=None, tool_results=None) -> Dict[str, Any]:
    """The fields that are set, as wire fields. The API checks them."""
    fields: Dict[str, Any] = {}
    if tools:
        # A tool's ``run`` function stays in your app.
        fields["tools"] = [
            {key: value for key, value in tool.items() if not (key == "run" and callable(value))} for tool in tools
        ]
    if tool_turn_id:
        fields["toolTurnId"] = tool_turn_id
    if tool_results is not None:
        fields["toolResults"] = list(tool_results)
    return fields


def run_tool_calls(tools: List[Dict[str, Any]], calls: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """One result for each call, in order: what the tool's ``run`` returned, or why there is none.

    As the model API asks, once an action of a toolset fails, its later actions in the turn are not run.
    """
    results, failed = [], set()
    for call in calls:
        toolset = call.get("toolsetName")
        if toolset in failed:
            computer = "computer " if toolset == "computer" else ""
            text = f"Not executed: an earlier {computer}action in this turn failed."
            results.append({"toolUseId": call["id"], "content": text, "isError": True})
            continue
        # A toolset's call names its action: the tool is the toolset.
        tool = next((
            tool for tool in tools
            if (str(tool.get("type", "")).startswith(f"{toolset}_toolset_") if toolset
                else tool.get("name") == call["name"])
        ), {})
        result: Dict[str, Any] = {"toolUseId": call["id"]}
        run = tool.get("run")
        if not callable(run):
            result.update(content=f"Error: Tool '{call['name']}' not found", isError=True)
        else:
            try:
                result["content"] = run(call.get("input"), call)
            except Exception as error:  # the model is told, and goes on
                result.update(content=repr(error), isError=True)
        if toolset and result.get("isError"):
            failed.add(toolset)
        results.append(result)
    return results
