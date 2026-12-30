"""The sellab REPL loop.

A definition is free; typing a selection's name solves it and shows the
picture. Lines starting with ':' are commands. A definition that does
not parse yet opens a continuation prompt; an empty line ends the block
(matching sel's own layout, where continuations are indented).
"""
from __future__ import annotations

import pathlib
import re

from ._session import Session, stmt_key, strip_comment

HELP = """\
sellab -- type sel, see the picture

  name = @[...] ...      define (free; nothing solves yet)
  name via newton ...    attach a strategy
  name                   solve it (cached) and plot
  any sel expression     evaluate and print

  :plot [name]           plot the last witness, or that subject/name
  :plot expr ; v=a..b    plot any expression over a range
  :load file.sel         load a file as definitions
  :data name=0.88        bind a data symbol (bare :data lists what is bound)
  :use name|path         bind a registered dataloader's data, or load sel2rtl
                         *_traces.npz files (:use lists built-in loaders)
  :fixed fn(d) Q8.16 [bound=0.05]
                         compile and run a fixed-point build via sel2rtl
                         (optional extra sellab[rtl]), publishing scaled and
                         aligned traces; or sweep formats:
                         :fixed fn(d) frac=12..28 (9) [plot stall(x)] [ref expr]
  :start u = expr        starting iterate, as a sel expression
  :warm [on|off]         warm-start re-solves from the last witness
  :refine [fit] [tol]    re-solve on a ~1.5x finer Chebyshev basis + quadrature
                         and flag if the objective still moves (>= tol, 1e-4)
  :follow fit a=-6..4 (21) [plot expr] [ref expr]
                         ((17 log): log-spaced steps; ref draws the curve
                         the sweep should land on, dashed)
                         warm continuation: redefine a along the range,
                         re-solve fit from the previous solution, plot
                         the curve (objective, or expr) with verdicts
                         and its minimum marked
  :landscape [fit] [along w[0], w[1]] [; a..b, c..d]
                         the objective around the answer: one unknown as
                         a curve, two as a contour map, more along the two
                         directions it holds most weakly. Marks what breaks
                         a constraint, and any better point in view
  :contour expr ; x=a..b, y=c..d [arrows [vector expr]]
                         labelled isolines; arrows adds the gradient, or
                         the two-component expression you give
  :spectrum [fit | matrix expr]
                         sorted eigenvalues: a via-eigen solve's levels,
                         any other solve's curvature, or a matrix's own
  :resid [fit]           what the fit leaves over: its distribution, the
                         values in order, and the constraints' slack
  :hist expr             the same picture of any expression's values
  :cloud [fit, fit2]     a solved function of three variables as a 3D cloud
                         of points drawn from its square, coloured by sign;
                         several names draw side by side
  :hold [on|off]         overlay the next curves on one axes (matlab's
                         hold): :plot expr; v=a..b and :follow curves
                         stack up with a legend until :hold off
  :panel title ; xlabel ; ylabel [; options]
                         start a panel of a larger figure. Options, comma
                         separated: equal (one unit of x as long as one of
                         y, so a circle is round), xlim=a..b, ylim=a..b,
                         logx, logy, down (y grows downward), bare (no
                         axes), zoom=z (3D)
  :add curve expr ; x=a..b [; as name]
                         draw a layer on it: curve, fill, path, points, bars,
                         image, lines, stream, arrows, surface, floor, zero
                         (a surface f = 0), levels, or a follow sweep
  :figure [title]        show the panels side by side
  :artifacts             list every tensor the session has produced
  :step [name|i]         walk the artifact collection: scalars print,
                         vectors draw as lines, matrices as heatmaps,
                         volumes as a multiplanar reformat (CT-style)
  :rotate                re-slice the current artifact (transpose a
                         matrix, change a volume's through-plane axis)
  :slice [i|+|-|off]     scroll through a volume's slices one at a time
                         (off returns to the three-plane MPR);
                         :slice axis 2 [i|+|-] cuts across another axis (0, 1
                         and 2 are the last three, as :rotate left them),
                         :slice across 1,1,0 [d|+|-] across any direction,
                         d voxels from the centre
  :wl center width       imaging window (window/level): greys clip
                         outside it, so two images compare; :wl off
  :compare a ; b         two curves, matrices or volumes in one window, and their
                         difference (artifact names or sel expressions); h.w
                         alone is w of the solve h, here and in :data, but in
                         an expression a dot is a product, so h.w is h times w
  :cmap name             heatmap colormap (gray for a CT slice,
                         viridis is the default); :cmap default
  :defs                  list definitions
  :new                   fresh session: definitions, data, answers, :cmap, :wl,
                         :hold and a half-built :panel figure all go
  :save [file.png]       save the last figure
  :serve [port|off]      show every tensor in the browser viewer as it is made,
                         at an address on this machine only
  :dark / :light         figure background from here on
  :help                  this text
  :quit / :exit / :q     leave (so does ^C or ^D at the prompt)
"""


class Incomplete(Exception):
    """The input does not parse as a complete statement yet."""


class Repl:
    def __init__(self, session: Session | None = None):
        self.s = session or Session()
        self.last_witness = None
        # :serve -- the browser viewer's server, which outlives a fresh start
        self.live = getattr(self, "live", None)
        self.last_fixed = None      # the last single :fixed build, for :save x.v
        self.last_name = None
        self.last_fig = None
        self.last_error = None
        self._buf: list[str] = []
        self._base = 0                  # indent of the open block's head
        self.hold = False               # matlab's hold: overlay curves
        self._build = None              # the figure :panel and :add are building
        self._hold_fig = None
        self._hold_axis = None
        self._step_idx = -1             # cursor into the artifact walk
        self.cmap = None                # :cmap -- heatmap colormap override
        self._xaxis = None              # a pasted `-- xaxis:` caption
        self.wl = None                  # :wl -- imaging window (center, width)

    def say(self, *a):
        print(*a)

    def _show_artifact(self, art, i, n):
        from ._image import image
        try:
            fig, text = image(art, cmap=self.cmap, wl=self.wl)
        except Exception as ex:
            self.say(f"cannot image {art.name}: {self._err_text(ex)}")
            return
        self.say(f"[{i + 1}/{n}] {text}")
        if art.stale is not None:
            self.say("!! out of date: a change has let go the solve or call it came from")
        if fig is not None:
            line, warn = self._claims(art.reads)
            if art.stale is not None:
                warn = "OUT OF DATE" + (f"; {warn}" if warn else "")
            self._head_evidence(fig, line, warn)
            self.last_fig = fig
            self._pop(fig)

    def _head_evidence(self, fig, line, warn):
        """What the solves behind a finished figure claim, above it."""
        if line:
            import textwrap
            wide = int(fig.get_figwidth() * 12)
            lines = [w for ln in line.splitlines() for w in textwrap.wrap(ln, wide)]
            old = fig.get_suptitle()
            grow = 0.17 * len(lines) + 0.05
            w, h = fig.get_size_inches()
            fig.set_size_inches(w, h + grow)
            for ax in fig.axes:
                p = ax.get_position(original=True)
                ax.set_position([p.x0, p.y0 * h / (h + grow), p.width,
                                 p.height * h / (h + grow)])
            fig.suptitle("\n".join(([old] if old else []) + lines), fontsize=9,
                         y=1 - 0.05 / (h + grow)).set_parse_math(False)
        if warn:
            self._stamp(fig, warn)

    def _xaxis_label(self):
        """The program's own name for the picture's axis: the last
        `-- xaxis: <label>` comment the paste carried."""
        return self._xaxis

    def _hold_plot(self, label, xs, ys, xlabel=None, style="-", evidence=("", ""),
                   verdicts=None):
        """One more curve on the held axes, legend and evidence growing as
        they stack: each solve the curves read keeps its line in the title,
        and one that stalled keeps its warning."""
        import matplotlib.pyplot as plt
        if self._hold_fig is None:
            self._hold_fig, self._hold_axis = plt.subplots(
                figsize=(7.6, 4.6), dpi=120)
            self._hold_axis.grid(True, alpha=0.25)
            self._hold_said, self._hold_warn = [], ""
        ax, (line, warn) = self._hold_axis, evidence
        curve, = ax.plot(xs, ys, style, lw=1.6, label=label)
        if verdicts is not None:
            self._verdict_points(ax, xs, ys, verdicts, curve.get_color())
        self._hold_said += [ln for ln in line.splitlines() if ln not in self._hold_said]
        self._hold_warn = self._hold_warn or warn
        self._set_title(ax, "\n".join(["hold: overlaid curves"] + self._hold_said))
        if xlabel:
            ax.set_xlabel(xlabel)
        for t in ax.legend(fontsize=9).get_texts():
            t.set_parse_math(False)
        self._hold_fig.tight_layout()
        if self._hold_warn:
            self._stamp(self._hold_fig, self._hold_warn)
        self.last_fig = self._hold_fig
        self.last_error = None
        self._pop(self._hold_fig)

    @staticmethod
    def _set_title(ax, text):
        import textwrap
        ax.set_title("\n".join(w for ln in text.splitlines()
                               for w in textwrap.wrap(ln, 88)), fontsize=9)
        ax.title.set_parse_math(False)

    @staticmethod
    def _verdict_points(ax, xs, ys, verdicts, color="#1f77b4"):
        """Filled: converged. Open and red: stalled. Grey square: a fixed
        budget, which has no verdict."""
        for x, y, c in zip(xs, ys, verdicts):
            if c is True:
                ax.scatter([x], [y], s=25, color=color, zorder=2)
            elif c is False:
                ax.scatter([x], [y], s=49, facecolors="none",
                           edgecolors="#d43d3d", linewidths=1.6, zorder=3)
            else:
                ax.scatter([x], [y], s=16, marker="s", color="#8c8c8c", zorder=2)

    @staticmethod
    def _stamp(fig, text):
        """A diverged solve's picture must say so on its face: saved or
        pasted later, the warning travels with it (live-fire 4: 'wonky
        graph results' were a stalled iterate drawn like an answer)."""
        from selplot._draw import stamp
        stamp(fig, text)

    def _say_verdict(self, w):
        from selplot._inspect import standing
        if standing(w) is False:
            note = self._why_not(w)
            self.say("!! NOT CONVERGED --", note)
        elif w.converged is True and getattr(w, "caveats", None):
            # sel's note-backed verdict: converged passed, but a note says
            # the number itself may be wrong -- say it where the picture is
            self.say("!! converged but NOT certified --",
                     "; ".join(w.caveats))

    def show(self, w, subject=None):
        import selplot
        if (subject is None and "picture" in self.s.names()
                and "picture" not in self.s.selections()):
            # the program names its own picture: draw that, not a guess
            try:
                self.plot_command("picture")
                self._say_verdict(w)
                return
            except Exception as ex:
                # fall back to the default, but say why: a broken
                # picture should not fail silently (sellab review)
                self.say("picture failed:",
                         str(ex).splitlines()[0][:100], "-- default plot")
        self.last_fig = selplot.plot(w, subject, cmap=self.cmap)
        self.last_error = None
        self._say_verdict(w)

    # ------------------------------------------------------------- commands
    def command(self, line: str):
        try:
            self._command(line)
        finally:
            self._to_viewer()

    def _to_viewer(self):
        """What the last input made, if a viewer is watching (:serve)."""
        if self.live is not None:
            self.live.update(self.s)

    def _command(self, line: str):
        cmd, _, arg = line[1:].partition(" ")
        arg = arg.strip()
        if cmd in ("q", "quit", "exit"):
            raise SystemExit(0)
        elif cmd == "help":
            self.say(HELP)
        elif cmd in ("new", "reset"):
            self.__init__()
            self.say("fresh session")
        elif cmd == "serve":
            self._serve(arg)
        elif cmd == "defs":
            for key in self.s.order:
                head, *rest = self.s.blocks[key].splitlines()
                self.say(head)
                for ln in rest:
                    self.say("  " + ln)
        elif cmd == "warm":
            self.s.warm = arg != "off" if arg else not self.s.warm
            self.say(f"warm starts {'on' if self.s.warm else 'off'}"
                     + (" (can change which local minimum you reach)"
                        if self.s.warm else ""))
        elif cmd == "load":
            keys = self.s.load(arg)
            try:
                m = re.search(r"--\s*xaxis:\s*(.+)",
                              pathlib.Path(arg).read_text())
                if m:
                    self._xaxis = m.group(1).strip()
            except OSError:
                pass
            self.say(f"loaded {len(keys)} definitions from {arg}")
        elif cmd == "data":
            import numpy as np
            if not arg:
                if not self.s.data:
                    self.say("no data bound")
                else:
                    for k in sorted(self.s.data):
                        v = np.asarray(self.s.data[k])
                        self.say(f"  {k}: {v.shape if v.ndim else float(v)}")
                return
            name, _, val = arg.partition("=")
            val, reads = val.strip(), ()
            try:
                value = float(val)                 # :data omega=0.88
            except ValueError:
                if val in self.s.artifacts:        # :data Wq=fit.attn0.Wq
                    # a trained tensor's dotted key is not a sel name
                    art = self.s.artifact(val)
                    value, reads = np.asarray(art.value), art.reads
                else:
                    value = np.load(val)           # :data y=path.npy
            self.s.set_data(name.strip(), value, reads)
            path = self._path_of(val)
            self.say(f"data {name.strip()} bound" + (f": {path}" if path else ""))
            self._say_moved(reads)
        elif cmd == "use":
            from . import _data
            if not arg:
                self.say("loaders: " + ", ".join(_data.names()))
            else:
                bound, starts = self.s.use(arg)
                # phrased as a sentence: the old "data for turing: n, U0,
                # ..." read like a line of sel source in a transcript
                shown = (", ".join(bound) if len(bound) <= 12
                         else ", ".join(bound[:10]) + f", ... ({len(bound)} total)")
                msg = f"{arg}: bound {len(bound)} names ({shown})"
                note = getattr(self.s, "_last_use_note", "")
                if note:
                    msg += f" -- {note}"
                if starts:
                    msg += "; starts: " + ", ".join(starts)
                hints = _data.display_hints(arg)
                if hints.get("cmap") and self.cmap is None:
                    self.cmap = hints["cmap"]
                    msg += f"; colormap: {self.cmap} (the loader's choice)"
                self.say(msg)
        elif cmd == "start":
            name, _, expr = arg.partition("=")
            c = self.s.set_start(name.strip(), expr.strip())
            n = name.strip()
            if self.s._start_is_projection(n):
                self.say(f"start for {n}: cheb{getattr(c, 'shape', ())} projected")
            else:
                self.say(f"start for {n}: shape {getattr(c, 'shape', ())} set")
        elif cmd == "save":
            if self.last_fig is None:
                self.say("nothing drawn yet")
                return
            path = arg or f"{self.last_name or 'sellab'}.png"
            if path.endswith(".v"):
                run = self.last_fixed
                if run is None or not run.verilog:
                    self.say("no Verilog to save: " + (
                        f"{run.name} was refused" if run is not None
                        else ":fixed fn(d) Q8.16 builds one first"))
                    return
                with open(path, "w") as out:
                    out.write(run.verilog)
                self.say(f"wrote {path}, the module of {run.name}")
                return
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
        elif cmd == "refine":
            self.refine_command(arg)
        elif cmd == "follow":
            self.follow_command(arg)
        elif cmd == "fixed":
            self.fixed_command(arg)
        elif cmd in ("landscape", "contour", "spectrum", "resid", "hist", "cloud"):
            try:
                sp = getattr(self, f"_{cmd}_view")(arg)
            except Exception as ex:
                self.say(f"cannot draw that: {self._err_text(ex)}")
                return
            finally:
                self._drain_notes()
            from selplot._draw import draw
            self.say(sp.extras["say"])
            self.last_fig = draw(sp, cmap=self.cmap)
            self.last_error = None
            self._pop(self.last_fig)
        elif cmd in ("panel", "add", "figure"):
            self._figure_command(cmd, arg)
        elif cmd == "hold":
            self.hold = arg != "off" if arg else not self.hold
            if not self.hold:
                self._hold_fig = self._hold_axis = None
            self.say(f"hold {'on -- curves overlay until :hold off' if self.hold else 'off'}")
        elif cmd == "artifacts":
            if not self.s.artifacts:
                self.say("no artifacts yet -- solve something, or bind data")
                return
            for i, (k, a) in enumerate(self.s.artifacts.items()):
                cur = "->" if i == self._step_idx else "  "
                self.say(f"{cur} {i}: {k}  -- {a.describe()}  [{a.origin}]")
        elif cmd == "step":
            arts = list(self.s.artifacts.values())
            if not arts:
                self.say("no artifacts yet -- solve something, or bind data")
                return
            if arg:
                keys = list(self.s.artifacts)
                if arg.isdigit() and int(arg) < len(arts):
                    self._step_idx = int(arg)
                else:
                    hits = [i for i, k in enumerate(keys)
                            if k == arg or k.endswith("." + arg)]
                    if not hits:
                        self.say(f"no artifact '{arg}' (:artifacts lists them)")
                        return
                    self._step_idx = hits[0]
            else:
                self._step_idx = (self._step_idx + 1) % len(arts)
            self._show_artifact(arts[self._step_idx],
                                self._step_idx, len(arts))
        elif cmd == "rotate":
            arts = list(self.s.artifacts.values())
            if not arts or self._step_idx < 0:
                self.say(":step to an artifact first, then :rotate re-slices it")
                return
            art = arts[self._step_idx % len(arts)]
            nd = art.value.ndim
            if nd < 2:
                self.say(f"{art.name} is rank {nd}; nothing to rotate")
                return
            art.rot = (art.rot + 1) % nd
            self._show_artifact(art, self._step_idx, len(arts))
        elif cmd == "slice":
            arts = list(self.s.artifacts.values())
            if not arts or self._step_idx < 0:
                self.say(":step to a volume first, then :slice scrolls it")
                return
            art = arts[self._step_idx % len(arts)]
            if art.value.ndim < 3:
                self.say(f"{art.name} is rank {art.value.ndim}; "
                         ":slice scrolls volumes (rank 3 up)")
                return
            from ._image import _unit
            plane, normal, cut, move = art.plane, art.normal, art.cut, arg
            try:
                m = re.fullmatch(r"axis\s+([0-2])\s*(.*)", arg)
                if m:
                    if normal is not None or plane != int(m[1]):
                        cut = None
                    plane, normal, move = int(m[1]), None, m[2]
                m = re.fullmatch(r"across\s+([^\s,]+)\s*,\s*([^\s,]+)\s*,\s*([^\s,]+)\s*(.*)", arg)
                if m:
                    way = tuple(self._num(c) for c in m.groups()[:3])
                    _unit(way)
                    if normal != way:
                        cut = None
                    normal, move = way, m[4]
                middle = (0 if normal is not None
                          else art.rotated().shape[-3:][plane] // 2)
                if move == "off":
                    plane, normal, cut = 0, None, None
                elif move in ("", "+", "-"):
                    cut = middle if cut is None else cut + (-1 if move == "-" else 1)
                else:
                    cut = int(move)
            except (ValueError, TypeError) as ex:
                self.say(str(ex) if "direction" in str(ex) else
                         ":slice takes an index, +, -, or off, after `axis 0`, `axis 1`, "
                         "`axis 2` or `across a,b,c` for another plane")
                return
            art.plane, art.normal, art.cut = plane, normal, cut
            self._show_artifact(art, self._step_idx, len(arts))
        elif cmd == "wl":
            if arg == "off" or not arg:
                self.wl = None
                self.say("window off -- images autoscale again")
                return
            try:
                c, w = (float(x) for x in arg.split())
                if w <= 0:
                    raise ValueError
            except ValueError:
                self.say(":wl center width (width > 0), or :wl off")
                return
            self.wl = (c, w)
            self.say(f"window {c:g} \u00b1 {w / 2:g} -- images now share it")
            if self._step_idx >= 0 and self.s.artifacts:
                arts = list(self.s.artifacts.values())
                self._show_artifact(arts[self._step_idx % len(arts)],
                                    self._step_idx, len(arts))
        elif cmd == "compare":
            from ._image import compare
            parts = [p.strip() for p in arg.split(";")]
            if len(parts) != 2 or not all(parts):
                self.say("usage: :compare a ; b")
                return
            try:
                fig, text = compare(*(self._matrix(p) for p in parts),
                                    names=parts, cmap=self.cmap, wl=self.wl)
            except Exception as ex:
                self.say(f"cannot compare: {self._err_text(ex)}")
                return
            finally:
                self._drain_notes()
            line, warn = self._evidence_for(f"[({parts[0]}), ({parts[1]})]")
            line = "\n".join([*self._paths(*parts), *line.splitlines()])
            for ln in line.splitlines() + ([f"!! {warn}"] if warn else []):
                self.say(ln)
            self.say(text)
            self._head_evidence(fig, line, warn)
            self.last_fig = fig
            self.last_error = None
            self._pop(fig)
        elif cmd == "cmap":
            if arg in ("", "default"):
                self.cmap = None
                self.say("colormap: viridis (the default)")
                return
            import matplotlib.pyplot as plt
            try:
                plt.get_cmap(arg)
            except ValueError:
                self.say(f"no colormap '{arg}' (gray, bone, magma, ...)")
                return
            self.cmap = arg
            self.say(f"colormap: {arg}")
            if self._step_idx >= 0 and self.s.artifacts:
                arts = list(self.s.artifacts.values())
                self._show_artifact(arts[self._step_idx % len(arts)],
                                    self._step_idx, len(arts))
        else:
            self.say(f"unknown command :{cmd} (:help lists them)")

    def _path_of(self, what: str) -> str:
        """`w of the solve h` for `h.w` standing alone, where it names that
        solve's unknown; "" for all else. In an expression it is a product."""
        label, _, unknown = what.partition(".")
        art = self.s.artifacts.get(what)
        solved = any(w.label == label for w in getattr(art, "reads", ()))
        return f"{unknown} of the solve {label}" if unknown and solved else ""

    def _paths(self, *parts) -> list[str]:
        """The same as evidence lines, for what is read whole."""
        return [f"{p}: {said}" for p in dict.fromkeys(parts) if (said := self._path_of(p))]

    def _matrix(self, what: str):
        """An artifact by name (as :step finds it), else a sel expression."""
        import numpy as np
        arts = self.s.artifacts
        # several selections may solve for the same name: the last one asked
        # for is the one meant
        own = f"{getattr(self.last_witness, 'label', None)}.{what}"
        found = [k for k in ([own] if own in arts else []) + list(arts)
                 if k in (own, what) or k.endswith("." + what)]
        for key in found:
            if arts[key].stale is None:
                return arts[key].value
        if found and "." in what:               # by its key, it is that one or none
            return self.s.artifact(found[0]).value
        return np.asarray(self.s.program.ev.value(self.s.eval(what)))

    # ------------------------------------------------------ the views
    def _solved(self, name: str):
        """The witness a view is about: a selection by name (solved if it
        has not been), or the last one."""
        if not name:
            if self.last_witness is None:
                raise ValueError("nothing solved yet; name a selection")
            return self._last()
        if name not in self.s.selections():
            known = ", ".join(self.s.selections()) or "none yet"
            raise ValueError(f"'{name}' is not a selection; there are: {known}")
        return self.s.run(name)

    def _last(self):
        """The last witness, solved again if a change has let it go."""
        w = self.last_witness
        if getattr(w, "out_of_date", False):
            w = self.last_witness = self.s.run(w.label)
        return w

    def _range(self, text: str):
        a, dots, b = text.partition("..")
        if not dots:
            raise ValueError(f"'{text.strip()}' is not a range like -1..1")
        a, b = self._num(a), self._num(b)
        if not a < b:
            raise ValueError(f"the range {a:g}..{b:g} is empty")
        return a, b

    def _serve(self, arg: str):
        from ._serve import Live
        if arg == "off":
            if self.live is None:
                self.say("nothing is being served")
                return
            self.live.close()
            self.live = None
            self.say("the viewer is no longer served")
            return
        if arg and not (arg.isdigit() and int(arg) < 65536):
            raise ValueError("usage: :serve [port|off]")
        if self.live is None:
            try:
                self.live = Live(int(arg or 0))
            except OSError as ex:
                if isinstance(ex, FileNotFoundError):
                    raise
                raise ValueError(f"port {arg} cannot be used: {ex.strerror}") from None
        elif arg and int(arg) != self.live.port:
            raise ValueError(f"already served on port {self.live.port}: :serve off first")
        self.say(f"open {self.live.url}\n(this machine only; every tensor shows there as it is made)")

    def _landscape_view(self, arg: str):
        from selplot import landscape_spec
        head, _, ranges = arg.partition(";")
        name, _, along = re.sub(r"(^|\s)along\s", r"\1;", head, count=1).partition(";")
        # commas inside W[0, 1] belong to the name
        names = [n.strip() for n in re.split(r",(?![^\[]*\])", along) if n.strip()]
        names = [re.sub(r"\s*,\s*", ", ", n) for n in names]
        window = [self._range(r) for r in ranges.split(",")] if ranges.strip() else None
        return landscape_spec(self._solved(name.strip()), names or None, window)

    def _contour_view(self, arg: str):
        from selplot import contour_spec
        m = re.match(r"(?P<e>.+);(?P<d>.+?)(?:\barrows\b(?P<a>.*))?$", arg, re.S)
        if m is None or "=" not in m["d"]:
            raise ValueError("usage: :contour expr ; x=a..b, y=c..d [arrows [vector expr]]")
        doms = {}
        for part in m["d"].split(","):
            var, _, rng = part.partition("=")
            doms[var.strip()] = self._range(rng)
        expr = m["e"].strip()
        arrows = None if m["a"] is None else (m["a"].strip() or True)
        # one expression that reads what both do
        both = f"[({expr}), {arrows}]" if isinstance(arrows, str) else expr
        sp = contour_spec(self._scope_for(both, doms), expr, doms, arrows)
        return self._with_evidence(sp, both, doms)

    def _spectrum_view(self, arg: str):
        from selplot import spectrum_spec
        if not arg or arg in self.s.selections():
            return spectrum_spec(self._solved(arg))
        return self._with_evidence(spectrum_spec(self._matrix(arg), arg), arg, paths=(arg,))

    def _resid_view(self, arg: str):
        from selplot import resid_spec
        return resid_spec(self._solved(arg))

    def _hist_view(self, arg: str):
        from selplot import hist_spec
        if not arg:
            raise ValueError("usage: :hist expr")
        values = self._matrix(arg)
        line, warn = self._evidence_for(arg)
        return hist_spec(values, arg, "\n".join([*self._paths(arg), *line.splitlines()]), warn)

    def _cloud_view(self, arg: str):
        from selplot import cloud_spec
        return cloud_spec(*[self._solved(n.strip()) for n in arg.split(",")])

    def _figure_command(self, cmd: str, arg: str):
        from ._figure import Builder
        self._build = self._build or Builder(self)
        try:
            if cmd != "figure":
                getattr(self._build, cmd)(arg)
                return
            title, warn = self._build.finish(arg)
        except Exception as ex:
            self.last_error = str(ex)
            self.say(f"cannot draw that: {self._err_text(ex)}")
            return
        finally:
            self._drain_notes()
        from selplot._figure import draw_figure
        panels, self._build = self._build.panels, None
        self.last_fig = draw_figure(panels, title, warn)
        self.last_error = None
        self.say(title.splitlines()[-1] if title else f"{len(panels)} panels")
        if warn:
            self.say("!!", warn)
        self._pop(self.last_fig)

    def _scope_for(self, expr: str, bound=()):
        """Where to read an expression: `_home`, with what it rests on solved
        again if a change has let it go."""
        from ._session import names_read
        self.s._weights.settle(names_read(expr) - set(bound))
        return self._last() if self._home(expr, bound) is self.last_witness else self.s.program

    def _home(self, expr: str, bound=()):
        """Where an expression's names live: the program, or the last
        witness when it names one of that selection's own where-helpers
        (soapfilm's surface u)."""
        w, p = self.last_witness, self.s.program
        if getattr(w, "scope", None) is None:
            return p
        from ._session import names_read
        names = names_read(expr) - set(bound)
        # a helper wins over a sel builtin of the same name (H is entropy),
        # but not over the session's own definition
        from selplot._inspect import _where_defs
        mine = set(self.s.names())
        try:
            helpers = {d.name for d in _where_defs(w.scope[0].prog, w.label)} - mine
        except Exception:
            helpers = set()
        local = {n for n in names if w.scope[1].has(n)
                 and (n in helpers or not p.scope.has(n))}
        return w if local else p

    def _evidence_for(self, expr: str, bound=()):
        """(evidence lines, warning) of every solve an expression reads."""
        return self._claims(self._solves_read(expr, bound))

    def _read_from(self, expr: str) -> str:
        """What an expression's value was read from, short enough for a list:
        `bad (NOT CONVERGED)`, the stalled ones first."""
        from selplot._inspect import standing, verdict_of
        found = sorted(self._solves_read(expr), key=lambda w: standing(w) is not False)
        return ", ".join(f"{w.label} ({verdict_of(w)})" for w in found)

    def _solves_read(self, expr: str, bound=()) -> list:
        """Every solve an expression reads, directly or through the
        session's definitions; an unrelated one is not among them. `bound`
        names are the plot's own variables."""
        # an artifact's key names one solve's tensor, whoever has its name now
        keys = [k for k in re.findall(r"[A-Za-z_]\w*(?:\.\w+)+", expr) if k in self.s.artifacts]
        for k in keys:
            expr = re.sub(rf"(?<![\w.]){re.escape(k)}(?![\w.])", "0", expr)
        from ._session import names_read
        names = names_read(expr) - set(bound)
        found = [w for k in keys for w in self.s.artifacts[k].reads] + self.s.sources(names)
        w = self.last_witness
        if w is not None and self._home(expr, bound) is w:
            found.append(w)              # one of its own where-helpers
        return list({id(w): w for w in found}.values())

    @staticmethod
    def _claims(witnesses):
        """(evidence lines, warning) of these solves."""
        import selplot
        said = [selplot.describe(w).evidence for w in witnesses]
        return ("\n".join(e.line() for e in said),
                next((e.warn for e in said if e.warn), ""))

    def _with_evidence(self, sp, expr: str, bound=(), paths=()):
        """The plot spec of an expression, carrying what its solves claim."""
        line, warn = self._evidence_for(expr, bound)
        line = "\n".join([*self._paths(*paths), *line.splitlines()])
        if line:
            sp.title, sp.evidence, sp.warn = f"{sp.title}\n{line}", line, warn
        return sp

    def follow_command(self, arg: str):
        """:follow fit a = -6 .. 4 (21) [plot expr] -- warm continuation
        along a parameter, with its own plot: the curve over the swept
        value, each point carrying its solve's verdict."""
        import numpy as np
        m = re.match(r"\s*(\w+)\s+(\w+)\s*=\s*(.+?)\s*$", arg or "")
        if not m:
            self.say("usage: :follow <selection> <name> = a .. b (n) [plot <expr>] [ref <expr>]")
            return
        target, name, rest = m.group(1), m.group(2), m.group(3)
        expr = ref = None
        rm = re.search(r"\sref\s+(.+)$", rest)
        if rm:
            ref, rest = rm.group(1).strip(), rest[:rm.start()].strip()
        pm = re.search(r"\bplot\s+(.+)$", rest)
        if pm:
            expr, rest = pm.group(1).strip(), rest[:pm.start()].strip()
        values = self._sweep_values(rest)
        if values is None:
            self.say("usage: :follow <selection> <name> = a .. b (n [log]) [plot <expr>]")
            return
        import time
        t0 = time.time()
        try:
            r = self.s.follow(target, name, values, expr=expr, ref=ref)
        except Exception as ex:
            self.say(f"error: {self._err_text(ex)}")
            return
        finally:
            self._drain_notes()
        ok = sum(1 for c in r.converged if c is True)
        bad = sum(1 for c in r.converged if c is False)
        rest = len(r.converged) - ok - bad
        uncert = sum(1 for w, c in zip(r.witnesses, r.converged)
                     if c is True and getattr(w, "caveats", None))
        self.say(f"followed {target} over {len(r.values)} values of {name}: "
                 f"{ok} converged"
                 + (f" ({uncert} uncertified)" if uncert else "")
                 + f", {bad} not"
                 + (f", {rest} fixed-budget" if rest else "")
                 + f" ({time.time() - t0:.1f} s)")
        self._say_follow_issues(name, r)
        if r.ref:
            ys = [float(np.asarray(e)) for e in r.evals] if r.expr else r.objectives
            gaps = [abs(y - z) for y, z in zip(ys, r.refs)]
            k = int(np.argmax(gaps))
            self.say(f"largest gap to {r.ref}: {gaps[k]:.3g} at {name} = {r.values[k]:g}")
        self.last_witness, self.last_name = r.witnesses[-1], target
        if self.hold:
            ys = ([float(np.asarray(e)) for e in r.evals]
                  if r.expr else r.objectives)
            line, warn = self._follow_evidence(r)
            self._hold_plot(f"{target} over {name}"
                            + (f": {r.expr}" if r.expr else ""),
                            r.values, ys, xlabel=name, verdicts=r.converged,
                            evidence=(f"{target} over {name}: {line}", warn))
            if r.ref:
                self._hold_plot(f"ref: {r.ref}", r.values, r.refs, xlabel=name,
                                style="--")
            return
        self.last_fig = self._follow_fig(r)
        self.last_error = None
        self._pop(self.last_fig)

    def _sweep_values(self, text: str):
        """The values of `[1, 2, 5]`, `a..b (n)` or `a..b (n log)`; None when
        the text is neither."""
        import numpy as np
        if text.startswith("[") and text.endswith("]"):
            values = [self._num(s) for s in text[1:-1].split(",") if s.strip()]
            if not values:
                raise ValueError("a sweep needs at least one value")
            return values
        m = re.match(r"(.+?)\.\.(.+?)(?:\((\d+)(\s+log)?\))?\s*$", text)
        if not m:
            return None
        a, b, n = self._num(m[1]), self._num(m[2]), int(m[3] or 11)
        if n < 1:
            raise ValueError("a sweep needs at least one value")
        if not m[4]:
            return list(np.linspace(a, b, n))
        # a regularization path wants log spacing (research review)
        if a <= 0 or b <= 0:
            raise ValueError("log spacing needs positive endpoints")
        return list(np.geomspace(a, b, n))

    def fixed_command(self, arg: str):
        from ._fixed import draw_fixed, draw_fixed_sweep, parse_fixed_command
        try:
            spec = parse_fixed_command(arg)
            if spec["kind"] == "single":
                run = self.s.fixed(spec["call"], spec["fmt"],
                                   bound=spec["bound"], register=spec["register"])
                self.last_fixed = run
                self.say(run.verdict_line())
                fig = draw_fixed(run)
                self.last_name = run.name
            else:
                sw = self.s.fixed_sweep(
                    spec["call"], spec["fracs"], int_bits=spec["int_bits"],
                    width=spec["width"], bound=spec["bound"],
                    register=spec["register"], metric=spec["metric"],
                    ref=spec["ref"],
                )
                self.say(sw.summary())
                fig = draw_fixed_sweep(sw)
                self.last_name = spec["call"].split("(")[0]
        except Exception as ex:
            self.last_error = self._err_text(ex)
            self.say(f"error: {self.last_error}")
            return
        self.last_fig = fig
        self.last_error = None
        self._pop(fig)

    def _follow_fig(self, r):
        import matplotlib.pyplot as plt
        import numpy as np
        ys = ([float(np.asarray(e)) for e in r.evals]
              if r.expr else r.objectives)
        fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=120)
        ax.plot(r.values, ys, "-", color="#1f77b4", lw=1.4, zorder=1)
        if r.ref:
            ax.plot(r.values, r.refs, "--", color="#5a5a5a", lw=1.4, zorder=1.5,
                    label=f"ref: {r.ref}")
            for t in ax.legend(fontsize=9).get_texts():
                t.set_parse_math(False)
        self._verdict_points(ax, r.values, ys, r.converged)
        # the swept curve's minimum, marked: the number a researcher runs
        # a sweep to find (the H2+ bond was exactly this point). Only a
        # minimum the sweep brackets is one: the lowest point of a curve that
        # is still falling at the end of the range is where the range stops,
        # not a minimum, and is not marked. The label goes under the point,
        # where the curve cannot be.
        # A stalled solve's value is not a point of the curve, so it neither
        # is the minimum nor brackets one.
        stands = [k for k, (y, c) in enumerate(zip(ys, r.converged))
                  if c is not False and np.isfinite(y)]
        at = int(np.argmin([ys[k] for k in stands])) if stands else 0
        if 0 < at < len(stands) - 1:
            i = stands[at]
            ax.plot([r.values[i]], [ys[i]], "*", color="#e07a1f", ms=14,
                    zorder=4)
            ax.annotate(f"min: {r.name} = {r.values[i]:g}, {ys[i]:.6g}",
                        (r.values[i], ys[i]), textcoords="offset points",
                        xytext=(0, -14), ha="center", va="top", fontsize=9,
                        color="#b35900")
            ax.margins(y=0.18)             # room for the label under the curve
        vs = np.asarray(r.values, dtype=float)
        if np.all(vs > 0) and vs.max() / vs.min() > 100.0:
            ax.set_xscale("log")           # a log-spaced path reads as one
        ax.set_xlabel(r.name)
        ax.set_ylabel(r.expr or f"objective of {r.target}")
        line, warn = self._follow_evidence(r)
        self._set_title(ax, f"follow {r.target}: {r.name} from {r.values[0]:g} "
                            f"to {r.values[-1]:g}\n{line}")
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        if warn:
            self._stamp(fig, warn)
        return fig

    @staticmethod
    def _follow_evidence(r):
        """(evidence line, warning) of a sweep: its verdicts counted, and
        the objective's range."""
        from selplot._inspect import tally
        ws = [w for w in r.witnesses if w is not None]
        lo, hi = min(r.objectives), max(r.objectives)
        methods = " / ".join(dict.fromkeys(str(w.method) for w in ws))
        line = f"objective {lo:.6g} to {hi:.6g} via {methods}, {tally(ws)}"
        note = r.reads_note()
        line += f"; {note}" if note else ""
        bad = sum(1 for c in r.converged if c is False)
        if bad:
            return line, (f"NOT CONVERGED at {bad} of {len(r.values)} values (open red): "
                          "stalled iterates, not solutions")
        return line, "NOT CONVERGED: the ref curve reads a stalled iterate" if r.ref_stalled() else ""

    @staticmethod
    def _why_not(w) -> str:
        """Why a solve is not a solution: its own stall, or one it read."""
        from selplot._inspect import upstream
        note = str(getattr(w, "note", "") or getattr(w, "reason", "") or "").strip()
        if w.converged is False:
            return note
        bad = [u.label for u in upstream(w) if u.converged is False]
        return f"it reads {', '.join(bad)}, which did not converge"

    @staticmethod
    def _clean_witness_note(w) -> str:
        raw = str(getattr(w, "note", "") or "").strip().lstrip(";").strip()
        if raw:
            return raw
        if getattr(w, "caveats", None):
            return "; ".join(w.caveats)
        if getattr(w, "reason", None):
            return f"stopped on {w.reason}"
        return "solver did not converge"

    def _say_follow_issues(self, pname: str, r) -> None:
        failed: dict[str, list[float]] = {}
        caveated: dict[str, list[float]] = {}
        from selplot._inspect import standing
        note = r.reads_note()
        for v, w, c in zip(r.values, r.witnesses, r.converged):
            if c is False:
                why = (self._clean_witness_note(w) if w.converged is False
                       else self._why_not(w) if standing(w) is False else note)
                failed.setdefault(why, []).append(v)
            elif c is True and getattr(w, "caveats", None):
                why = self._clean_witness_note(w)
                caveated.setdefault(why, []).append(v)

        def _fmt_vals(vs: list[float]) -> str:
            shown = ", ".join(f"{x:g}" for x in vs[:4])
            if len(vs) > 4:
                shown += f", ... ({len(vs)} values)"
            return f"{pname} = {shown}"

        for why, vs in failed.items():
            self.say(f"!! not converged at {_fmt_vals(vs)}: {why}")
        for why, vs in caveated.items():
            self.say(f"!! converged but NOT certified at {_fmt_vals(vs)}: {why}")
        if note and note not in failed:
            self.say(f"!! {note}")

    def refine_command(self, arg: str):
        """:refine [selection] [tol] -- re-solve on a finer Chebyshev basis
        and quadrature to verify the discretization itself is converged."""
        parts = arg.split() if arg else []
        target = None
        tol = 1e-4
        for tok in parts:
            try:
                tol = float(tok)
            except ValueError:
                target = tok
        if not target:
            if not self.last_name:
                self.say("nothing solved yet; usage: :refine <selection> [tol]")
                return
            target = self.last_name
        try:
            r = self.s.refine(target, tol=tol)
        except Exception as ex:
            self.say(f"cannot refine: {self._err_text(ex)}")
            return
        finally:
            self._drain_notes()
        self.say(str(r))
        for w in r.witnesses:                # each level read the same answers
            w.reads = self.s.reads_of(target, w)
        self.last_fig = self._refine_fig(r)
        self.last_error = None
        self._pop(self.last_fig)

    @staticmethod
    def _refine_fig(r):
        import matplotlib.pyplot as plt
        keys = list(r.ladders)
        labels = [", ".join(f"{k}={r.ladders[k][i]}" for k in keys)
                  for i in range(len(r.witnesses))]
        xs = list(range(len(labels)))
        ys = [float(y) for y in r.objectives]
        fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=120)
        ax.plot(xs, ys, "-o", color="#1f77b4", lw=1.6, ms=6)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, rotation=12 if len(labels) > 2 else 0,
                           fontsize=9)
        ax.set_ylabel(f"objective of {r.name}")
        verdict = ("resolved" if r.resolved
                   else f"NOT resolved (moved {r.moves[-1]:.1e} >= {r.tol:g})")
        from selplot._inspect import STALLED, standing, tally
        Repl._set_title(ax, f"refine {r.name}: {verdict}\nobjective {ys[-1]:.6g} via "
                            f"{r.witnesses[-1].method}, {tally(r.witnesses)}")
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        if any((c := standing(w)) is not None and not c for w in r.witnesses):
            Repl._stamp(fig, STALLED)
        return fig

    def _say_moved(self, witnesses):
        """With a value: which of the solves it was read from no longer have
        the network they were solved from."""
        from selplot._inspect import moved, upstream
        self._drain_notes()
        for label, net, other in dict.fromkeys(
                (u.label, *m) for w in witnesses for u in (w, *upstream(w)) for m in moved(u, w)):
            self.say(f"!! {label} and {other} rest on each other, and {other} has refitted {net} "
                     f"since {label} was solved: name {label} to solve it again")

    def _drain_notes(self):
        for note in self.s.notes:
            self.say("!!", note)
        self.s.notes.clear()

    @staticmethod
    def _pop(fig):
        """Actually show a drawn figure. draw() only builds it; without a
        show the macOS backend starts AppKit (the Dock icon) but never
        materializes a window, and the first window needs a longer event
        -loop pause than later ones."""
        import matplotlib
        if fig is None or "agg" in matplotlib.get_backend().lower():
            return fig
        import matplotlib.pyplot as plt
        plt.show(block=False)
        try:
            fig.canvas.manager.show()
        except Exception:
            pass
        plt.pause(0.25)
        return fig

    def _num(self, text: str) -> float:
        """A plot-range bound: a number, or any sel expression (2*pi)."""
        try:
            return float(text)
        except ValueError:
            import numpy as np
            return float(np.asarray(self.s.program.ev.value(self.s.eval(text))))

    def plot_command(self, arg: str):
        import selplot
        if not arg:
            if self.last_witness is None:
                self.say("nothing solved yet")
                return
            self.show(self._last())
            return
        if ";" in arg:          # :plot g(r)/r ; r=0.02..1  (or two domains)
            # the domain clause is the part after the LAST semicolon, so a
            # semicolon inside the expression (%[a; 0.5]) stays with it
            expr, _, doms = arg.rpartition(";")
            kw = {}
            for part in doms.split(","):
                var, _, rng = part.partition("=")
                a, _, b = rng.partition("..")
                kw[var.strip()] = (self._num(a), self._num(b))
            if self.hold and len(kw) == 1:
                import numpy as np
                (var, (a, b)), = kw.items()
                try:
                    xs = np.linspace(a, b, 481)
                    ys = self.s.sample(expr.strip(), **{var: xs})
                    self._hold_plot(expr.strip(), xs, np.asarray(ys, float),
                                    xlabel=var, evidence=self._evidence_for(expr, kw))
                except Exception as ex:
                    self.say(f"error: {self._err_text(ex)}")
                    self.last_error = str(ex)
                finally:
                    self._drain_notes()
                return
            from selplot._draw import draw
            from selplot._spec import expr_spec
            where = self._scope_for(expr, kw)
            sp = self._with_evidence(expr_spec(where, expr.strip(), kw), expr, kw)
            self._drain_notes()
            self.last_fig = draw(sp, cmap=self.cmap)
            self.last_error = None
            self._pop(self.last_fig)
            return
        if self.last_witness is not None and arg in [
                c.name for c in selplot.describe(self.last_witness).candidates]:
            self.show(self._last(), arg)      # a subject of the last witness
            return
        if arg not in self.s.selections() and (
                arg in self.s.names() or not arg.isidentifier()):
            # a plain name or any sel expression (V[3500], th * 2): a
            # value that evaluates to an array plots directly
            import numpy as np
            from selplot._draw import draw
            from selplot._spec import PlotSpec
            try:
                val = np.asarray(self.s.eval(arg))
            except Exception as ex:
                self.say(f"error: {str(ex).splitlines()[0]}")
                return
            from sellab._session import base_name
            if val.ndim == 2 and val.shape[1] == 2 and val.shape[0] >= 3:
                sp = PlotSpec(kind="paths", title=arg, evidence="",
                              xlabel="x", ylabel="y",
                              extras={"lines": [val]})
            elif val.ndim == 2:
                # rows are the first index: i runs down the y axis, j
                # across the x axis, as the matrix is written
                sp = PlotSpec(kind="heatmap", title=arg, evidence="",
                              x=np.arange(val.shape[1]),
                              y=np.arange(val.shape[0]), z=val,
                              xlabel="j", ylabel="i")
            elif val.ndim == 1:
                # a companion <name>_x tensor is the coordinate: the
                # right curve deserves a real axis, not an index (the
                # gallery review's last gap). A `-- xaxis: <label>`
                # comment in the program names it.
                xs, xlabel = np.arange(val.shape[0]), "i"
                xname = f"{base_name(arg)}_x" if arg.isidentifier() else None
                if xname and xname in self.s.names():
                    try:
                        xv = np.asarray(self.s.eval(xname))
                        if xv.shape == val.shape:
                            xs, xlabel = xv, self._xaxis_label() or xname
                    except Exception:
                        pass
                sp = PlotSpec(kind="line", title=arg, evidence="",
                              x=xs, y=val, xlabel=xlabel)
            else:
                self.say(f"{arg} = {val}")
                return
            self.last_fig = self._pop(draw(self._with_evidence(sp, arg), cmap=self.cmap))
            self.last_error = None
            return
        fn = self._published_fn(arg)
        if fn is not None:
            self.last_fig = self._pop(fn)
            self.last_error = None
            return
        w = self.s.run(arg)                        # a selection's name
        self._drain_notes()
        self.show(w)

    def _published_fn(self, name: str):
        """A published solved function (u after solving e): draw it over
        its own Chebyshev domain, or None when `name` is not one."""
        import numpy as np
        from selplot._draw import draw
        from selplot._spec import expr_spec
        try:
            p = self.s.program
            v = p.scope.vars.get(name)
            inner = getattr(v, "inner", v)
            a, b = float(inner.a), float(inner.b)
        except Exception:
            return None
        return draw(self._with_evidence(expr_spec(p, f"{name}(x)", {"x": (a, b)}), name))

    # ---------------------------------------------------------------- input
    @staticmethod
    def _err_text(e: Exception) -> str:
        """The error, plus an actionable hint for missing data or optional
        table/image dependencies."""
        msg = str(e)
        mod_name = getattr(e, "name", None)
        if "No module named 'pandas'" in msg or mod_name == "pandas":
            msg += "  (csv() needs pandas; install it with: pip install 'sellab[data]')"
        elif "No module named 'PIL'" in msg or mod_name == "PIL":
            msg += "  (images() needs Pillow; install it with: pip install 'sellab[data]')"
        elif "unknown name" in msg:
            msg += ("  (a pasted example's data lives in its run.py or "
                    "sidecar; define the missing name here, name = value, "
                    "and rerun)")
        return msg

    @staticmethod
    def _is_decl(text: str) -> bool:
        """A data declaration: a bare name, then ':' (Xin : [N, Din])."""
        return re.match(r"\s*[A-Za-z_][\w']*\s*:", text) is not None

    @staticmethod
    def _defines(text: str) -> bool:
        """True when the text's head is a definition: name, name(args) or
        name[idx], then a single '='. A comparison (a >= 1, a != 3) is a
        question to evaluate, never a redefinition that would silently
        delete a."""
        # name, name(args), name[idx] -- and name(args)[idx], a function
        # with an indexed result (ct's proj(x)[v, t] = ...)
        m = re.match(r"\s*[A-Za-z_][\w']*\s*(\([^()]*\))?\s*(\[[^\][]*\])?\s*", text)
        if not m:
            return False
        rest = text[m.end():]
        if rest.startswith("?"):
            return True       # a learnable def: bigram(v) ? Wt[v, v] = ...
        return rest.startswith("=") and not rest.startswith("==")

    def handle(self, text: str):
        """One complete input. Raises Incomplete when a definition does
        not parse yet and deserves a continuation prompt."""
        try:
            self._handle(text)
        finally:
            self._to_viewer()               # what it made, even if it then failed

    def _handle(self, text: str):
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
            # by name, one whose network has moved is solved again; a plot of it is not
            old = self.s._witnesses.get(bare)
            w = self.s.run(bare, start={} if getattr(old, "moved", None) else None)
            self._drain_notes()
            self.last_witness, self.last_name = w, bare
            from selplot._inspect import verdict_of
            said = verdict_of(w)
            self.say(f"{w.kind} {bare}: objective {float(w.objective):.6g} via "
                     f"{w.method}, {said} ({time.time() - t0:.1f} s)")
            self.show(w)
            return
        try:
            key = stmt_key(text)
            looks_def = (self._defines(text) or key[0] == "via"
                         or self._is_decl(text))
        except ValueError:
            looks_def = False
        if looks_def or re.match(r"\s*where\b", text):
            try:
                self.s.try_define(text)
            except Incomplete:
                raise
            except Exception as e:
                # an unparseable def might be an unfinished block
                raise Incomplete(str(e)) from e
            return
        try:
            import numpy as np
            v = self.s.eval(text)
            val = self.s.program.ev.value(v)
            arr = np.asarray(val) if not callable(val) else None
            if arr is not None and arr.ndim == 0:
                item = arr.item()
                shown = f"{item:g}" if isinstance(item, float) else repr(item)
            else:
                shown = repr(val)
            if shown.startswith("<builtin") and text.strip().isidentifier():
                # a bare builtin's repr answers nothing: say what it is,
                # and for `data` point at what people usually wanted
                shown += " -- a sel builtin, not a session value"
                if text.strip() == "data":
                    bound = sorted(self.s.data) if self.s.data else []
                    shown += ("; your session's bound data: "
                              + (", ".join(bound) if bound else "none")
                              + "  (:data lists it)")
            self.say(shown)
            self._say_moved(self._solves_read(text))
            if self.live is not None and arr is not None:
                self.live.value(self.s, " ".join(text.split()), arr,
                                self._read_from(text), self._solves_read(text))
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
        if strip_comment(line).strip() == "":
            # a comment line: as in a sel file, it neither closes the
            # open block nor evaluates -- but a structured `-- xaxis:`
            # caption is kept, so a pasted picture keeps its coordinate
            m = re.search(r"--\s*xaxis:\s*(.+)", line)
            if m:
                self._xaxis = m.group(1).strip()
            return
        line = strip_comment(line).rstrip()    # trailing comments too, so a
        # pasted file stores the same blocks Session.load stores; the
        # marker inside a string (csv("my--file.csv")) is not a comment
        if line[0].isspace():
            indent = len(line) - len(line.lstrip())
            if self._buf and indent > self._base:
                # deeper than the block's head: a layout continuation,
                # stored dedented to the head's column
                self._buf.append(line[self._base:])
                return
            # as deep as the head -- a uniformly indented paste -- or
            # shallower: a sibling statement, never a continuation
            base = indent
            line = line.lstrip()
        else:
            base = 0
        if line.lstrip().startswith(":"):
            # a completed block closes first (:start and friends act on
            # it) -- but an INCOMPLETE one is kept open and untouched,
            # so checking :defs mid-definition costs nothing and prints
            # no parse error
            if self._buf:
                text = "\n".join(self._buf)
                try:
                    self.handle(text)
                    self._buf = []
                except (SystemExit, KeyboardInterrupt):
                    raise
                except Exception:
                    pass               # still open: leave it as it was
            try:
                self.command(line.strip())
            except (SystemExit, KeyboardInterrupt):
                raise
            except Exception as e:
                self.last_error = str(e)
                self.say(f"error: {e}")
            return
        self.flush()                           # a sibling closes any block
        try:
            key = stmt_key(line)
            looks_def = (self._defines(line) or key[0] == "via"
                         or self._is_decl(line))
        except ValueError:
            looks_def = re.match(r"\s*where\b", line) is not None
        if looks_def or re.match(r"\s*where\b", line):
            self._base = base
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
        from ._prompt import drop_pending, live_windows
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
        # the word is blue, the '>' is not; \001/\002 tell readline the
        # escapes take no columns (GNU readline; libedit may show them,
        # so it gets the raw escapes, which it renders but miscounts
        # only while editing past the margin)
        esc = ("\x1b[34m", "\x1b[0m")
        try:
            import readline as _rl
            if "libedit" not in (getattr(_rl, "__doc__", "") or ""):
                esc = ("\001\x1b[34m\002", "\001\x1b[0m\002")
        except ImportError:               # stock Windows has no readline
            pass
        blue = f"{esc[0]}sel{esc[1]}> "
        self.say("sellab (sel REPL) -- :help for commands")
        while True:
            prompt = "  ... " if self._buf else "sel> "
            shown = "  ... " if self._buf else (blue if tty else prompt)
            try:
                import matplotlib.pyplot as plt
                if plt.get_fignums():   # let open windows repaint; never
                    plt.pause(0.02)     # called bare (it would open one)
            except KeyboardInterrupt:   # ^C in the tick = ^C at the prompt
                self.say("")
                self.flush()
                break
            except Exception:
                pass
            try:
                if tty:
                    with live_windows():
                        line = input(shown)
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
                if tty:
                    drop_pending()      # and what is left of a paste
                self.say("^C -- interrupted")
