"""`:serve`: this session's tensors in the browser viewer, as they are made.

A web server for the viewer's own files and one WebSocket (RFC 6455), on
127.0.0.1 only and with nothing but the standard library. Three checks stand
between a session and other pages open in the same browser: the Host header
must be this server's (a name pointed at 127.0.0.1 is refused), a socket's
Origin must be the page served here, and it must give the token that is in
the address `:serve` prints. Nothing is read from the browser: it can look,
not run.

One tensor is two messages: its index entry as `_export.py` writes them
(JSON text, `bytes` being how many follow), then its bytes, if it has any.
"""
import base64
import hashlib
import hmac
import json
import pathlib
import secrets
import struct
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import numpy as np

from ._export import _pack
from ._image import Artifact

__all__ = ["Live"]

EXAMPLES = pathlib.Path(__file__).resolve().parents[2] / "examples"
_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
_TEXT, _BINARY, _CLOSE, _PING, _PONG = 1, 2, 8, 9, 10
_QUIET = 20.0       # seconds without news before a ping, so a dead page is noticed


def _frame(kind: int, data: bytes) -> bytes:
    n = len(data)
    size = (bytes([n]) if n < 126 else b"\x7e" + struct.pack(">H", n) if n < 1 << 16
            else b"\x7f" + struct.pack(">Q", n))
    return bytes([0x80 | kind]) + size + data


def _message(key, art) -> tuple[bytes, ...]:
    fields, data = _pack(np.asarray(art.value, dtype=np.float64))
    head = {"key": key, "origin": art.origin, **fields, "bytes": len(data)}
    text = _frame(_TEXT, json.dumps(head, allow_nan=False).encode())
    return (text, _frame(_BINARY, data)) if data else (text,)


class _Page:
    """One browser tab: what it has not been sent yet, latest value only."""

    def __init__(self):
        self.waiting: dict = {}
        self.news = threading.Condition()
        self.over = False

    def put(self, key, frames):
        with self.news:
            if key is None:
                self.waiting.clear()        # the session was emptied
            self.waiting.pop(key, None)
            self.waiting[key] = frames
            self.news.notify()

    def end(self):
        with self.news:
            self.over = True
            self.news.notify()

    def take(self, seconds):
        with self.news:
            if not self.waiting and not self.over:
                self.news.wait(seconds)
            got, self.waiting = list(self.waiting.values()), {}
            return got, self.over


class Live:
    """The server and what it has sent. `update(session)` after each input."""

    def __init__(self, port: int = 0):
        if not (EXAMPLES / "viewer" / "index.html").exists():
            raise FileNotFoundError(
                "the viewer is not in the installed package: run sellab from a "
                "checkout of the repository to use :serve")
        self.token = secrets.token_urlsafe(16)
        self.session = None
        self.values: dict = {}              # what the prompt evaluated and printed
        self.seen: dict = {}                # key -> the Artifact last sent
        self.frames: dict = {}              # key -> its frames, for a page that opens later
        self.pages: list[_Page] = []
        self.lock = threading.Lock()
        live = self

        class Handler(_Handler):
            owner = live

        self.httpd = _Server(("127.0.0.1", port), Handler)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}/viewer/#live={self.token}"

    def update(self, session):
        """Send what is new or changed since the last call."""
        if session is not self.session:     # :new
            self.values, self.session = {}, session
        for text, art in list(self.values.items()):
            if art.stale is None and art.reads and not session.rests(text, art.reads):
                old = Artifact(text, art.raw, origin=art.origin + ", out of date")
                old.stale, self.values[text] = "", old
        now = {**self.values, **session.artifacts}
        with self.lock:
            if any(k not in now for k in self.seen):
                self.seen, self.frames = {}, {}
                for p in self.pages:
                    p.put(None, (_frame(_TEXT, b'{"emptied": true}'),))
            for key, art in now.items():
                if self.seen.get(key) is art:
                    continue
                try:
                    frames = _message(key, art)
                except (TypeError, ValueError):     # not numbers: nothing to draw
                    continue
                self.seen[key] = art
                self.frames[key] = frames
                for p in self.pages:
                    p.put(key, frames)

    def value(self, session, text, array, said="", reads=()):
        """A value the prompt was asked for; `update` sends it. `said` names
        the solves it was read from, `reads`, each with its verdict."""
        if session is not self.session:
            self.values, self.session = {}, session
        self.values[text] = Artifact(text, array, origin="value" + (f", from {said}" if said else ""))
        self.values[text].reads = tuple(reads)

    def join(self) -> _Page:
        page = _Page()
        with self.lock:
            for key, frames in self.frames.items():
                page.put(key, frames)
            self.pages.append(page)
        return page

    def leave(self, page):
        with self.lock:
            if page in self.pages:
                self.pages.remove(page)

    def close(self):
        with self.lock:
            for p in self.pages:
                p.end()
        self.httpd.shutdown()
        self.httpd.server_close()


class _Server(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        """A page that goes away in the middle of a download is no news, and
        the terminal is the prompt's: the base class prints a traceback."""


class _Handler(SimpleHTTPRequestHandler):
    owner: Live
    protocol_version = "HTTP/1.1"
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".mjs": "text/javascript", ".wasm": "application/wasm",
                      ".sel": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8"}

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(EXAMPLES), **kw)

    def log_message(self, *a):              # the prompt is the user's
        pass

    def translate_path(self, path):
        """The notebook page reads the labs' recipes, beside examples/."""
        found = super().translate_path(path)
        courses = EXAMPLES / "courses"
        if pathlib.Path(found).is_relative_to(courses):
            found = str(EXAMPLES.parent / "courses" / pathlib.Path(found).relative_to(courses))
        return found

    def send_head(self):
        try:
            return super().send_head()
        except ValueError:                  # a name no file can have, as %00
            self.send_error(404)
            return None

    def _hosts(self):
        return {f"127.0.0.1:{self.owner.port}", f"localhost:{self.owner.port}"}

    def do_HEAD(self):
        if self.headers.get("Host") not in self._hosts():
            self.send_error(403)
            return
        super().do_HEAD()

    def do_GET(self):
        if self.headers.get("Host") not in self._hosts():
            self.send_error(403)
        elif urlsplit(self.path).path == "/live":
            self._socket()
        else:
            super().do_GET()

    def list_directory(self, path):
        self.send_error(404)

    def _socket(self):
        given = (parse_qs(urlsplit(self.path).query).get("token") or [""])[0]
        origin = self.headers.get("Origin", "")
        key = self.headers.get("Sec-WebSocket-Key")
        if origin not in {f"http://{h}" for h in self._hosts()} or \
                not hmac.compare_digest(given.encode(), self.owner.token.encode()):
            self.send_error(403)
            return
        if not key or self.headers.get("Upgrade", "").lower() != "websocket":
            self.send_error(400)
            return
        self.send_response(101)
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", base64.b64encode(
            hashlib.sha1((key + _GUID).encode()).digest()).decode())
        self.close_connection = True
        page = self.owner.join()            # before the answer: a page told yes is on the list
        try:
            self.end_headers()
            threading.Thread(target=self._listen, args=(page,), daemon=True).start()
            while True:
                news, over = page.take(_QUIET)
                for frames in news:
                    for f in frames:
                        self.wfile.write(f)
                if over:
                    self.wfile.write(_frame(_CLOSE, struct.pack(">H", 1000)))
                    break
                if not news:
                    self.wfile.write(_frame(_PING, b""))
        except OSError:                     # the tab is gone
            pass
        finally:
            self.owner.leave(page)

    def _listen(self, page):
        """A page has nothing to say but goodbye; that, or silence cut
        short, or anything longer than a control message, ends it."""
        try:
            while True:
                head = self.rfile.read(2)
                if len(head) < 2 or not head[1] & 0x80 or head[1] & 0x7F > 125:
                    break
                self.rfile.read(4 + (head[1] & 0x7F))
                if head[0] & 0x0F not in (_PING, _PONG):
                    break
        except (OSError, ValueError):
            pass
        page.end()
