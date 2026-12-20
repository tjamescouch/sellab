"""Reading a line while plot windows stay alive, with a ^C that works.

While input() waits, Python hands control to the GUI toolkit's C loop. On
macOS that loop swallows ^C: the signal is only noted, and nothing looks at
the note until a key is pressed. So for the length of one input() the loop
here takes its place. It runs the windows from Python, where ^C is seen."""
from __future__ import annotations

import contextlib
import ctypes
import os
import select
import signal
import sys
import threading


def _run_windows(stop):
    """Let open windows repaint and respond until `stop()`."""
    from matplotlib import _pylab_helpers
    while not stop():
        manager = _pylab_helpers.Gcf.get_active()
        if manager is None:
            return
        manager.canvas.start_event_loop(0.02)


def _typed():
    return bool(select.select([sys.stdin], [], [], 0)[0])


@contextlib.contextmanager
def live_windows():
    """Around input(): windows live, ^C raises KeyboardInterrupt."""
    if os.name != "posix" or "matplotlib.pyplot" not in sys.modules:
        yield
        return
    slot = ctypes.c_void_p.in_dll(ctypes.pythonapi, "PyOS_InputHook")
    before, main = slot.value, threading.main_thread().ident
    caught, done = threading.Event(), threading.Event()

    def hook():
        try:
            _run_windows(lambda: caught.is_set() or _typed())
        except Exception:
            pass                        # a closing window must not end a line
        return 0

    def on_interrupt(signum, frame):
        """In the windows' loop an exception could not cross the C caller, so
        stop the loop and send the signal again, for readline's own wait."""
        inside = frame
        while inside is not None and inside.f_code is not hook.__code__:
            inside = inside.f_back
        if inside is None:
            signal.signal(signal.SIGINT, signal.SIG_IGN)    # once is enough
            raise KeyboardInterrupt
        if not caught.is_set():
            caught.set()
            slot.value = None
            threading.Thread(target=resend, daemon=True).start()

    def resend():
        # repeated, because one signal could land between two waits
        while not done.wait(0.03):
            signal.pthread_kill(main, signal.SIGINT)

    call = ctypes.CFUNCTYPE(ctypes.c_int)(hook)
    handler = signal.signal(signal.SIGINT, on_interrupt)
    slot.value = ctypes.cast(call, ctypes.c_void_p).value
    try:
        yield
    finally:
        done.set()
        slot.value = before
        signal.signal(signal.SIGINT, handler)


def drop_pending():
    """Forget typed-ahead lines: ^C in the middle of a paste stops the paste."""
    try:
        import termios
        termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except Exception:
        pass
