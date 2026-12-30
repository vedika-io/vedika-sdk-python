"""``run_tools`` against a local server: it runs the app's functions and sends their results back
until an answer asks for no tool."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

import pytest

from vedika import VedikaClient

BIRTH = {"datetime": "2000-01-01T00:00:00Z", "latitude": 0, "longitude": 0}


def _call(call_id, name, inputs=None, **more):
    return {"id": call_id, "name": name, "input": inputs or {}, **more}


def _stopped(turn, *calls):
    return {"response": "", "stopReason": "tool_use", "toolTurnId": turn, "toolUses": list(calls)}


@pytest.fixture
def api():
    requests, replies = [], []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            requests.append((body, self.headers.get("Idempotency-Key")))
            reply = json.dumps(replies[min(len(requests), len(replies)) - 1]).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(reply)))
            self.end_headers()
            self.wfile.write(reply)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    client = VedikaClient(api_key="vk_test_local", base_url=f"http://127.0.0.1:{server.server_port}", max_retries=0)
    yield SimpleNamespace(client=client, requests=requests, replies=replies)
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize(
    "question, key",
    [
        ("Where is my order?", None),
        ("mera order kha h, btaiye", "caller-key-0000001"),
        ("मेरा ऑर्डर कहाँ है?", None),
        ("என் ஆர்டர் எங்கே?", "caller-key-0000002"),
    ],
)
def test_the_functions_run_and_their_results_go_with_the_same_question(api, question, key):
    api.replies += [
        _stopped(
            "turn_first",
            _call("call_1", "order_status", {"order": "A-7"}),
            _call("call_2", "refund"),
            _call("call_3", "no_such_tool"),
            _call("call_4", "left_click", toolsetName="computer"),
        ),
        {"response": "Sent."},
    ]
    ran = []

    def order_status(inputs, call):
        ran.append(inputs)
        return {"state": "भेजा"}

    def refund(inputs, call):
        raise ValueError("refunds are closed")

    tools = [
        {"name": "order_status", "inputSchema": {"type": "object"}, "run": order_status},
        {"name": "refund", "inputSchema": {"type": "object"}, "run": refund},
        {"type": "computer_toolset_20260801", "run": lambda inputs, call: call["name"]},
    ]

    answer = api.client.run_tools(question, BIRTH, model="pro-ultra", tools=tools, idempotency_key=key)

    assert answer.answer == "Sent."
    assert ran == [{"order": "A-7"}]
    assert len(api.requests) == 2
    (first, first_key), (second, second_key) = api.requests
    assert (first["question"], first["birthDetails"], first["model"]) == (question, BIRTH, "pro-ultra")
    assert all("run" not in tool for tool in first["tools"])
    assert "toolTurnId" not in first
    assert second == {
        **first,
        "toolTurnId": "turn_first",
        "toolResults": [
            {"toolUseId": "call_1", "content": {"state": "भेजा"}},
            {"toolUseId": "call_2", "content": "ValueError('refunds are closed')", "isError": True},
            {"toolUseId": "call_3", "content": "Error: Tool 'no_such_tool' not found", "isError": True},
            {"toolUseId": "call_4", "content": "left_click"},
        ],
    }
    assert first_key and second_key and first_key != second_key
    if key:
        assert first_key == key


def test_max_iterations_stops_the_loop_and_hands_back_the_calls(api):
    api.replies += [_stopped("turn_1", _call("call_1", "again")), _stopped("turn_2", _call("call_1", "again"))]
    ran = []
    tools = [{"name": "again", "run": lambda inputs, call: ran.append(inputs)}]

    answer = api.client.run_tools("q", BIRTH, tools=tools, max_iterations=2)

    assert (len(api.requests), len(ran)) == (2, 1)
    assert answer.tool_calls["toolTurnId"] == "turn_2"


def test_with_no_max_iterations_the_loop_goes_on_until_no_tool_is_asked_for(api):
    api.replies += [_stopped(f"turn_{n}", _call("call_1", "again")) for n in range(12)] + [{"response": "done"}]
    tools = [{"name": "again", "run": lambda inputs, call: "once more"}]

    answer = api.client.run_tools("q", BIRTH, tools=tools)

    assert answer.answer == "done"
    assert len({key for _, key in api.requests}) == len(api.requests) == 13


def test_a_turn_answered_by_hand_goes_on_with_run_tools(api):
    api.replies += [_stopped("turn_2", _call("call_1", "again")), {"response": "done"}]
    tools = [{"name": "again", "run": lambda inputs, call: "once more"}]

    answer = api.client.run_tools(
        "q", BIRTH, tools=tools, tool_turn_id="turn_1", tool_results=[{"toolUseId": "call_0", "content": "by hand"}]
    )

    assert answer.answer == "done"
    sent = [(body["toolTurnId"], body["toolResults"][0]["content"]) for body, _ in api.requests]
    assert sent == [("turn_1", "by hand"), ("turn_2", "once more")]


def test_a_toolset_stops_at_its_first_failed_action(api):
    api.replies += [
        _stopped(
            "turn_first",
            _call("call_1", "left_click", toolsetName="computer"),
            _call("call_2", "type", toolsetName="computer"),
            _call("call_3", "navigate", toolsetName="browser"),
            _call("call_4", "note"),
        ),
        {"response": "done"},
    ]
    ran = []

    def run(inputs, call):
        ran.append(call["name"])
        if call["name"] == "left_click":
            raise ValueError("no such button")
        return "ok"

    tools = [
        {"type": "computer_toolset_20260801", "run": run},
        {"type": "browser_toolset_20260801", "run": run},
        {"name": "note", "run": run},
    ]

    api.client.run_tools("q", BIRTH, tools=tools)

    assert ran == ["left_click", "navigate", "note"]
    assert api.requests[1][0]["toolResults"] == [
        {"toolUseId": "call_1", "content": "ValueError('no such button')", "isError": True},
        {"toolUseId": "call_2", "content": "Not executed: an earlier computer action in this turn failed.", "isError": True},
        {"toolUseId": "call_3", "content": "ok"},
        {"toolUseId": "call_4", "content": "ok"},
    ]
