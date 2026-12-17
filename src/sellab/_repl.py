"""The sellab REPL loop.

A definition is free; typing a selection's name solves it and shows the
picture. Lines starting with ':' are commands. A definition that does
not parse yet opens a continuation prompt; an empty line ends the block
(matching sel's own layout, where continuations are indented).
"""
from __future__ import annotations

from ._session import Session, stmt_key

HELP = """\
sellab -- type sel, see the picture

  name = @[...] ...      define (free; nothing solves yet)
  name via newton ...    attach a strategy
  name                   solve it (cached) and plot
  any sel expression     evaluate and print

  :plot [name]           plot the last witness, or that subject/name
  :plot expr ; v=a..b    plot any expression over a range
  :load file.sel         load a file as definitions
  :data name=0.88        bind a data symbol (number or .npy path)
  :start u = expr        starting iterate, as a sel expression
  :warm [on|off]         warm-start re-solves from the last witness
  :defs                  list definitions
  :save [file.png]       save the last figure
  :dark / :light         figure background from here on
  :help                  this text
  :quit                  leave
"""


class Incomplete(Exception):
    """The input does not parse as a complete statement yet."""


class Repl:
    def __init__(self, session: Session | None = None):
        self.s = session or Session()
        self.last_witness = None
        self.last_name = None
        self.last_fig = None
        self.last_error = None
        self._buf: list[str] = []

    def say(self, *a):
        print(*a)

    @staticmethod
    def _stamp_unconverged(fig):
        """A diverged solve's picture must say so on its face: saved or
        pasted later, the warning travels with it (live-fire 4: 'wonky
        graph results' were a stalled iterate drawn like an answer)."""
        fig.text(0.5, 0.012, "NOT CONVERGED -- a stalled iterate, not a solution",
                 ha="center", va="bottom", fontsize=9, color="#d43d3d",
                 fontweight="bold")

    def show(self, w, subject=None):
        import selplot
        self.last_fig = selplot.plot(w, subject)
        self.last_error = None
        if w.converged is False:
            note = str(getattr(w, "note", "") or getattr(w, "reason", "") or "").strip()
            self.say("!! NOT CONVERGED --", note)
            if self.last_fig is not None:
                self._stamp_unconverged(self.last_fig)

    # ------------------------------------------------------------- commands
    def command(self, line: str):
        cmd, _, arg = line[1:].partition(" ")
        arg = arg.strip()
        if cmd in ("q", "quit", "exit"):
            raise SystemExit(0)
        elif cmd == "help":
            self.say(HELP)
        elif cmd == "defs":
            for key in self.s.order:
                self.say(self.s.blocks[key].splitlines()[0])
        elif cmd == "warm":
            self.s.warm = arg != "off" if arg else not self.s.warm
            self.say(f"warm starts {'on' if self.s.warm else 'off'}"
                     + (" (can change which local minimum you reach)"
                        if self.s.warm else ""))
        elif cmd == "load":
            keys = self.s.load(arg)
            self.say(f"loaded {len(keys)} definitions from {arg}")
        elif cmd == "data":
            import numpy as np
            name, _, val = arg.partition("=")
            val = val.strip()
            try:
                value = float(val)                 # :data omega=0.88
            except ValueError:
                value = np.load(val)               # :data y=path.npy
            self.s.set_data(name.strip(), value)
            self.say(f"data {name.strip()} bound")
        elif cmd == "start":
            name, _, expr = arg.partition("=")
            c = self.s.set_start(name.strip(), expr.strip())
            self.say(f"start for {name.strip()}: cheb{getattr(c, 'shape', ())} projected")
        elif cmd == "save":
            if self.last_fig is None:
                self.say("nothing drawn yet")
                return
            path = arg or f"{self.last_name or 'sellab'}.png"
            if self.last_error is not None:
                self.say(f"warning: the last solve errored ({self.last_error}); "
                         "this is the PREVIOUS figure")
            self.last_fig.savefig(path, dpi=160,
                                  facecolor=self.last_fig.get_facecolor())
            self.say(f"wrote {path}")
        elif cmd in ("dark", "light"):
            import matplotlib.pyplot as plt
            plt.style.use("dark_background" if cmd == "dark" else "default")
            self.say(f"{cmd} figures from here on")
        elif cmd == "plot":
            self.plot_command(arg)
        else:
            self.say(f"unknown command :{cmd} (:help lists them)")

    def plot_command(self, arg: str):
        import selplot
        if not arg:
            if self.last_witness is None:
                self.say("nothing solved yet")
                return
            self.show(self.last_witness)
            return
        if ";" in arg:          # :plot g(r)/r ; r=0.02..1  (or two domains)
            expr, _, doms = arg.partition(";")
            kw = {}
            for part in doms.split(","):
                var, _, rng = part.partition("=")
                a, _, b = rng.partition("..")
                kw[var.strip()] = (float(a), float(b))
            self.last_fig = selplot.plot(self.s.program, expr.strip(), **kw)
            self.last_error = None
            if self.last_witness is not None and self.last_fig is not None:
                import selplot as _sp
                e = _sp.describe(self.last_witness).evidence
                ax = self.last_fig.axes[0]
                ax.set_title(f"{ax.get_title()}\n{self.last_name} -- {e.line()}",
                             fontsize=10)
                if self.last_witness.converged is False:
                    self._stamp_unconverged(self.last_fig)
            return
        if self.last_witness is not None and arg in [
                c.name for c in selplot.describe(self.last_witness).candidates]:
            self.show(self.last_witness, arg)      # a subject of the last witness
            return
        if arg in self.s.names() and arg not in self.s.selections():
            # a plain name: a solved grid or a 1-D array plots directly
            import numpy as np
            from selplot._draw import draw
            from selplot._spec import PlotSpec
            val = np.asarray(self.s.eval(arg))
            if val.ndim == 2:
                sp = PlotSpec(kind="heatmap", title=arg, evidence="",
                              x=np.arange(val.shape[0]),
                              y=np.arange(val.shape[1]), z=val,
                              xlabel="i", ylabel="j")
                self.last_fig = draw(sp)
                return
            if val.ndim == 1:
                sp = PlotSpec(kind="line", title=arg, evidence="",
                              x=np.arange(val.shape[0]), y=val, xlabel="i")
                self.last_fig = draw(sp)
                return
            self.say(f"{arg} = {val}")
            return
        self.show(self.s.run(arg))                 # a selection's name

    # ---------------------------------------------------------------- input
    @staticmethod
    def _err_text(e: Exception) -> str:
        """The error, plus one hint when it is a missing-data name: a
        pasted example's data usually lives in its run.py or sidecar."""
        msg = str(e)
        if "unknown name" in msg:
            msg += ("  (a pasted example's data lives in its run.py or "
                    "sidecar; define the missing name here, name = value, "
                    "and rerun)")
        return msg

    @staticmethod
    def _is_decl(text: str) -> bool:
        """A data declaration: a bare name, then ':' (Xin : [N, Din])."""
        import re
        return re.match(r"\s*[A-Za-z_][\w']*\s*:", text) is not None

    def handle(self, text: str):
        """One complete input. Raises Incomplete when a definition does
        not parse yet and deserves a continuation prompt."""
        text = text.rstrip()
        if not text:
            return
        if text.lstrip().startswith(":"):
            self.command(text.lstrip())
            return
        bare = text.strip()
        if bare in self.s.names() and bare in self.s.selections():
            import time
            t0 = time.time()
            w = self.s.run(bare)
            self.last_witness, self.last_name = w, bare
            verdict = ("converged" if w.converged
                       else "no convergence verdict (fixed budget)"
                       if w.converged is None else "NOT CONVERGED")
            self.say(f"{w.kind} {bare}: objective {float(w.objective):.6g} via "
                     f"{w.method}, {verdict} ({time.time() - t0:.1f} s)")
            self.show(w)
            return
        try:
            key = stmt_key(text)
            looks_def = "=" in text or key[0] == "via" or self._is_decl(text)
        except ValueError:
            looks_def = False
        if looks_def or text.lstrip().startswith("where"):
            try:
                self.s.try_define(text)
            except Incomplete:
                raise
            except Exception as e:
                # an unparseable def might be an unfinished block
                raise Incomplete(str(e)) from e
            return
        try:
            v = self.s.eval(text)
            self.say(repr(self.s.program.ev.value(v)))
        except Exception as e:
            self.last_error = str(e)
            self.say(f"error: {self._err_text(e)}")

    def feed(self, line: str):
        """One line of input (typed or pasted). Definitions buffer until
        the layout closes them -- a column-0 line or a blank line, as in
        sel files -- so a pasted multi-line block never lands early.
        Pasted transcript prompts (sel> , ...) are stripped; a bracketed
        paste (one read holding many lines) is fed line by line."""
        if "\n" in line or "\r" in line:
            for part in line.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
                self.feed(part)
            return
        for p in ("sel> ", "  ... ", "... "):
            if line.startswith(p):
                line = line[len(p):]
                break
        if not line.strip():
            self.flush()
            return
        if line.split("--")[0].strip() == "":
            return                             # a comment line: as in a sel
            # file, it neither closes the open block nor evaluates
        line = line.split("--")[0].rstrip()    # trailing comments too, so a
        # pasted file stores the same blocks Session.load stores
        if line[0].isspace():                  # continuation, by layout
            if self._buf:
                self._buf.append(line)
                return
            line = line.strip()                # stray indent: treat as typed
        self.flush()                           # column 0 closes any block
        if line.lstrip().startswith(":"):
            try:
                self.command(line.strip())
            except (SystemExit, KeyboardInterrupt):
                raise
            except Exception as e:
                self.last_error = str(e)
                self.say(f"error: {e}")
            return
        try:
            key = stmt_key(line)
            looks_def = "=" in line or key[0] == "via" or self._is_decl(line)
        except ValueError:
            looks_def = line.lstrip().startswith("where")
        if looks_def or line.lstrip().startswith("where"):
            self._buf = [line]                 # may grow; lands at close
            return
        try:
            self.handle(line)
        except (SystemExit, KeyboardInterrupt):
            raise
        except Exception as e:
            # a solve error, a bad file, a missing name: printed, never
            # fatal -- the session and its witnesses survive
            self.last_error = str(e)
            self.say(f"error: {self._err_text(e)}")

    def flush(self):
        """Close and execute the buffered block, if any."""
        if not self._buf:
            return
        text = "\n".join(self._buf)
        self._buf = []
        try:
            self.handle(text)
        except (SystemExit, KeyboardInterrupt):
            raise
        except Exception as e:
            self.last_error = str(e)
            self.say(f"error: {self._err_text(e)}")

    def loop(self):  # pragma: no cover -- interactive
        import sys
        tty = sys.stdin.isatty()
        if tty:
            try:
                # with GNU readline a multi-line paste then arrives as one
                # input() result instead of racing the prompt; libedit
                # (macOS default) ignores the binding harmlessly
                import readline
                readline.parse_and_bind("set enable-bracketed-paste on")
            except Exception:
                pass
        self.say("sellab (sel REPL) -- :help for commands")
        while True:
            prompt = "  ... " if self._buf else "sel> "
            try:
                if tty:
                    line = input(prompt)
                else:
                    line = input()
                    self.say(prompt + line)
            except (EOFError, KeyboardInterrupt):  # ^D or ^C at the prompt: leave
                self.say("")
                self.flush()
                break
            try:
                self.feed(line)
            except KeyboardInterrupt:
                # ^C mid-operation (usually a solve): cancel it, keep the
                # session and its witnesses
                self._buf = []
                self.say("^C -- interrupted")
