""":serve: a session's tensors over a WebSocket, to this machine and no one
else. The client here is the standard library's socket, as the server is."""
import base64
import http.client
import json
import os
import socket
import struct
import time

import numpy as np
import pytest

from sellab._repl import Repl


@pytest.fixture
def repl(capsys):
    r = Repl()
    yield r
    if r.live is not None:
        r.live.close()


NONE = object()         # no such header at all


class Socket:
    def __init__(self, live, token=None, origin=None, host=None):
        self.s = socket.create_connection(("127.0.0.1", live.port), timeout=20)
        me = f"127.0.0.1:{live.port}"
        self.s.sendall((
            f"GET /live?token={live.token if token is None else token} HTTP/1.1\r\nHost: {host or me}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            + ("" if origin is NONE else f"Origin: {origin or 'http://' + me}\r\n") +
            f"Sec-WebSocket-Key: {base64.b64encode(b'0123456789abcdef').decode()}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n").encode())
        self.f = self.s.makefile("rb")
        self.status = int(self.f.readline().split()[1])
        self.head = {}
        while (line := self.f.readline().strip()):
            k, _, v = line.decode().partition(": ")
            self.head[k.lower()] = v

    def frame(self):
        a, n = self.f.read(2)
        if n == 126:
            n, = struct.unpack(">H", self.f.read(2))
        elif n == 127:
            n, = struct.unpack(">Q", self.f.read(8))
        return a & 15, self.f.read(n)

    def tensor(self):
        kind, text = self.frame()
        assert kind == 1
        e = json.loads(text)
        if e.get("bytes"):
            kind, data = self.frame()
            assert kind == 2 and len(data) == e["bytes"]
            e["data"] = data
        return e

    def close(self):
        self.f.close()
        self.s.close()


def lines(r, *text):
    for t in text:
        r.feed(t)
        r.feed("")


def test_tensors_arrive_as_they_are_made(repl):
    lines(repl, "f = @[w: [3]] mean((w - 3)^2)", "f", ":serve")
    page = Socket(repl.live)
    assert page.status == 101
    # RFC 6455's answer to this key
    assert page.head["sec-websocket-accept"] == "BACScCJPNqyz+UBoqMH89VmURoA="
    # what was there before the page opened
    e = page.tensor()
    assert e["key"] == "f.w" and "solve f" in e["origin"]
    np.testing.assert_allclose(np.frombuffer(e["data"], "<f4"), 3, atol=1e-5)
    # a value, a volume, and a solve that replaces the last
    lines(repl, "x = 2.5", "x")
    assert (lambda e: (e["key"], e["value"]))(page.tensor()) == ("x", 2.5)
    lines(repl, "v[i: 0..2, j: 0..3, k: 0..4] = i + j + k", "v")
    e = page.tensor()
    assert (e["key"], e["shape"], e["dtype"], len(e["data"])) == ("v", [3, 4, 5], "uint8", 60)
    lines(repl, "f = @[w: [3]] mean((w - 4)^2)", "f")
    e = page.tensor()                       # the old one first, marked
    assert e["key"] == "f.w" and e["origin"].endswith("out of date")
    np.testing.assert_allclose(np.frombuffer(e["data"], "<f4"), 3, atol=1e-5)
    e = page.tensor()
    assert e["key"] == "f.w" and "out of date" not in e["origin"]
    np.testing.assert_allclose(np.frombuffer(e["data"], "<f4"), 4, atol=1e-5)
    # :new empties the page too, and :serve off says goodbye
    repl.feed(":new")
    assert page.tensor() == {"emptied": True}
    repl.feed(":serve off")
    assert page.frame()[0] == 8
    assert repl.live is None
    page.close()


def test_only_the_page_it_serves_gets_in(repl):
    repl.feed(":serve")
    live = repl.live
    assert live.httpd.server_address[0] == "127.0.0.1"
    for wrong in [dict(token="guess"), dict(token=""), dict(origin="https://example.com"), dict(origin="null"),
                  dict(origin=NONE),
                  dict(host="example.com")]:
        s = Socket(live, **wrong)
        assert s.status == 403, wrong
        s.close()
    assert live.pages == []


def ask(live, path, host=None, method="GET"):
    c = http.client.HTTPConnection("127.0.0.1", live.port, timeout=20)
    c.putrequest(method, path, skip_host=True)
    c.putheader("Host", host or f"127.0.0.1:{live.port}")
    c.endheaders()
    r = c.getresponse()
    body = r.read()
    c.close()
    return r.status, r.getheader("Content-Type"), body


def test_it_serves_the_viewer_and_nothing_above_it(repl):
    repl.feed(":serve")
    status, kind, body = ask(repl.live, "/viewer/")
    assert status == 200 and kind.startswith("text/html") and b"repl.mjs" in body
    assert repl.live.token.encode() not in body
    assert ask(repl.live, "/viewer/live.mjs")[1] == "text/javascript"
    assert ask(repl.live, "/viewer/sel2metal-wasm.wasm")[1] == "application/wasm"
    for method in ("GET", "HEAD"):
        assert ask(repl.live, "/viewer/", method=method)[0] == 200
        assert ask(repl.live, "/viewer/", host="example.com", method=method)[0] == 403
    # the notebook page linked from it finds its labs
    assert ask(repl.live, "/viewer/notebook.html")[0] == 200
    assert ask(repl.live, "/courses/physics-by-minimisation/lab05-bec/figures.txt")[0] == 200
    for path in ["/../pyproject.toml", "/%2e%2e/pyproject.toml", "/viewer/../../pyproject.toml", "/files/",
                 "/courses/../pyproject.toml", "/courses/%2e%2e/pyproject.toml", "/courses/"]:
        assert ask(repl.live, path)[0] == 404, path


def test_nothing_a_browser_does_prints_over_the_prompt(repl, capsys):
    repl.feed(":serve")
    capsys.readouterr()
    for path in ["/viewer/%00", "/viewer/%ed%a0%80"]:       # no file can have these names
        for method in ("GET", "HEAD"):
            assert ask(repl.live, path, method=method)[0] == 404, path
    # a tab reloaded in the middle of a download: the connection is reset
    for _ in range(3):
        s = socket.create_connection(("127.0.0.1", repl.live.port), timeout=20)
        s.sendall(f"GET /viewer/sel2metal-wasm.wasm HTTP/1.1\r\nHost: 127.0.0.1:{repl.live.port}\r\n\r\n".encode())
        s.recv(100)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
        s.close()
    time.sleep(0.5)
    assert ask(repl.live, "/viewer/")[0] == 200
    said = capsys.readouterr()
    assert said.out == "" and said.err == ""


def test_a_value_says_which_solve_it_was_read_from(repl):
    lines(repl, "bad = @[v: R -> R] int[x: 0..1] (v(x) - exp(3 x))^2\nbad via lbfgs(1) disc v: cheb(8)", "bad", ":serve")
    page = Socket(repl.live)
    assert page.tensor()["key"] == "bad.v"
    lines(repl, "v(0.5)")
    e = page.tensor()
    assert e["key"] == "v(0.5)"
    assert e["origin"] == "value, from bad (NOT CONVERGED)"     # short: a list cuts what is long
    lines(repl, "half = v(0.5) / 2", "half")
    assert "NOT CONVERGED" in page.tensor()["origin"]
    lines(repl, "1 + 1")                    # reads no solve
    assert page.tensor()["origin"] == "value"
    page.close()


def test_the_prompt_says_where_and_what_is_wrong(repl, capsys):
    repl.feed(":serve nonsense")
    assert "usage: :serve [port|off]" in capsys.readouterr().out
    repl.feed(":serve off")
    assert "nothing is being served" in capsys.readouterr().out
    with socket.socket() as taken:
        taken.bind(("127.0.0.1", 0))
        taken.listen()
        repl.feed(f":serve {taken.getsockname()[1]}")
    assert "cannot be used" in capsys.readouterr().out and repl.live is None
    repl.feed(":serve")
    first = capsys.readouterr().out
    assert f"http://127.0.0.1:{repl.live.port}/viewer/#live=" in first
    repl.feed(":serve")                     # again: the same address
    assert capsys.readouterr().out == first


def test_a_closed_tab_is_forgotten(repl):
    repl.feed(":serve")
    page = Socket(repl.live)
    assert page.status == 101 and len(repl.live.pages) == 1
    mask = os.urandom(4)
    page.s.sendall(bytes([0x88, 0x80]) + mask)      # a close frame, as a browser sends it
    assert page.frame()[0] == 8
    page.close()
    lines(repl, "x = 1", "x")
    for _ in range(100):
        if not repl.live.pages:
            break
        time.sleep(0.05)
    assert repl.live.pages == []
