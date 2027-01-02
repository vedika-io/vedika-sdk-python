"""Shared fixtures: retries never really sleep, and the waits are recorded."""

import socketserver

import pytest

import vedika._client.transport as transport

# The tests' local servers: `shutdown()` waits for `serve_forever` to look up, by default every half
# second, so every test with a server ended with that wait.
socketserver.BaseServer.serve_forever.__defaults__ = (0.01,)


class _FakeTime:
    def __init__(self):
        self.sleeps = []

    def sleep(self, seconds):
        self.sleeps.append(seconds)


@pytest.fixture(autouse=True, scope="session")
def quick_server_stop():
    """serve_forever looks for shutdown() every 500 ms by default, so each local test server cost up to half a second to close."""
    original = socketserver.BaseServer.serve_forever

    def serve_forever(self, poll_interval=0.005):
        original(self, poll_interval)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(socketserver.BaseServer, "serve_forever", serve_forever)
        yield


@pytest.fixture(autouse=True)
def sleeps(monkeypatch):
    """The waits `VedikaClient` asked for, in order. Nothing actually sleeps."""
    fake = _FakeTime()
    monkeypatch.setattr(transport, "time", fake)
    return fake.sleeps
