"""^C at the prompt while a plot window is open, in a real terminal. The
window is a stand-in whose event loop never ends by itself."""
import os
import signal
import sys
import time

import pytest

pty = pytest.importorskip("pty")

CHILD = '''
import signal, time
signal.signal(signal.SIGINT, signal.default_int_handler)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import readline
from sellab._prompt import live_windows
fig = plt.figure()
fig.canvas.start_event_loop = lambda t: time.sleep(t)
for _ in range(2):
    try:
        with live_windows():
            print("got", input("ready> "), flush=True)
    except KeyboardInterrupt:
        print("interrupted", flush=True)
time.sleep(0.2)                      # a stray signal would land here
print("same handler", signal.getsignal(signal.SIGINT) is signal.default_int_handler, flush=True)
'''


def read_until(fd, word, seconds=30):
    import select
    out, end = b"", time.time() + seconds
    while word not in out and time.time() < end:
        if select.select([fd], [], [], 0.1)[0]:
            try:
                out += os.read(fd, 4096)
            except OSError:
                break
    assert word in out, out
    return out


def test_one_press_ends_the_line_and_typing_still_works():
    pid, fd = pty.fork()
    if pid == 0:
        os.execv(sys.executable, [sys.executable, "-c", CHILD])
    try:
        read_until(fd, b"ready> ")
        time.sleep(0.3)
        os.write(fd, b"\x03")
        read_until(fd, b"interrupted", 5)
        os.write(fd, b"hello\n")
        read_until(fd, b"got hello", 5)
        read_until(fd, b"same handler True", 5)
    finally:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        os.waitpid(pid, 0)
        os.close(fd)
