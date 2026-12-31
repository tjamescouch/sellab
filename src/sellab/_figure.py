""":panel, :add and :figure -- a picture built a layer at a time.

    :panel the harmonic well ; x ; energy ; ylim=0..4
    :add curve Vh(x) ; x=-4..4 ; dashed
    :add curve u0(x) + 0.5 ; x=-4..4 ; as ground state
    :figure

A layer is sampled the moment it is added, from the answer as it stands, so
re-solving between two layers compares the two answers."""
from __future__ import annotations

import re

import numpy as np

KINDS = ("curve", "fill", "path", "points", "bars", "image", "lines", "stream", "arrows",
         "surface", "floor", "zero", "levels", "follow", "fixed")
FLAGS = {"dashed", "bar", "plain", "each", "logx", "logy", "equal", "bare", "down", "log",
         "path"}
NUMBERS = {"size", "width", "density", "base", "zoom", "n", "levels"}
WORDS = {"cmap", "color", "origin", "aspect", "smooth"}
RANGES = {"xlim", "ylim", "range"}


def _fields(text):
    """Split at semicolons that are not inside brackets."""
    out, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch in "([{") - (ch in ")]}")
        if ch == ";" and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    return out + [cur.strip()]


def _split(text):
    """Commas outside brackets."""
    return [p.strip() for p in re.split(r",(?![^\[(]*[\])])", text) if p.strip()]


class Builder:
    """The figure being built in a session."""

    def __init__(self, repl):
        self.r, self.panels, self.evidence, self.warn = repl, [], {}, ""

    # -------------------------------------------------------------- parsing
    def _options(self, parts):
        """(domains, options, label) from the fields after the expression."""
        doms, opts, label = {}, {}, ""
        for part in parts:
            # a label runs to the end of its field, commas and all
            m = re.search(r"(?:^|,)\s*as\s+(.+)$", part)
            if m:
                label, part = m[1].strip(), part[:m.start()]
            for bit in _split(part):
                word, eq, val = bit.partition("=")
                word, val = word.strip(), val.strip()
                if not eq:
                    if word not in FLAGS:
                        raise ValueError(f"unknown option '{word}'")
                    opts[word] = True
                elif word in RANGES:
                    opts[word] = self.r._range(val)
                elif word == "view":
                    opts[word] = tuple(float(v) for v in val.split("/"))
                elif word in NUMBERS and ".." not in val:
                    opts[word] = int(self.r._num(val)) if word in ("n", "levels") else self.r._num(val)
                elif word in WORDS:
                    opts[word] = val
                else:
                    doms[word] = self.r._range(val)
        return doms, opts, label

    def panel(self, arg):
        from selplot._figure import Panel
        title, *rest = _fields(arg)
        # the two fields after the title name the axes; the rest are options
        names = [p for p in rest[:2]]
        _, opts, _ = self._options([p for p in rest[2:] if p])
        self.panels.append(Panel(title, *(names + ["", ""])[:2], opts))

    # ------------------------------------------------------------- sampling
    def _note(self, expr, bound=()):
        line, warn = self.r._evidence_for(expr, bound)
        for ln in line.splitlines():
            self.evidence[ln] = ln
        self.warn = self.warn or warn

    def _fn(self, expr, names):
        from selplot import sel_lambda
        self._note(expr, names)
        return sel_lambda(self.r._scope_for(expr, names), expr, *names)

    def _value(self, expr):
        w = self.r._scope_for(expr)
        if w is self.r.s.program:
            v = np.asarray(self.r._matrix(expr), dtype=float)
            self._note(expr)             # after: reading it may have solved it
            return v
        self._note(expr)
        from sel.parser import parse_expr
        ev, env = w.scope
        with self.r.s.quadrature_for(expr):
            return np.asarray(ev.value(ev.eval(parse_expr(expr), env)), dtype=float)

    def _line(self, expr, doms, opts):
        (v, (a, b)), = doms.items()
        n = int(opts.pop("n", 401))
        if opts.pop("log", False):
            if not (a > 0 and b > 0):
                raise ValueError("log-spaced sampling needs positive endpoints")
            t = np.geomspace(a, b, n)
        else:
            t = np.linspace(a, b, n)
        f = self._fn(expr, [v])
        try:
            with self.r.s.quadrature_for(expr):
                return t, np.asarray(f(t), dtype=float)
        except Exception as ex:
            if "racer" not in type(ex).__name__ + str(ex):
                raise
            # a solve inside the expression needs real numbers: one at a time
            with self.r.s.quadrature_for(expr):
                return t, np.array([np.asarray(f(s), dtype=float) for s in t])

    def _grid(self, expr, doms, n):
        (v1, (a1, b1)), (v2, (a2, b2)) = doms.items()
        x, y = np.linspace(a1, b1, n), np.linspace(a2, b2, n)
        with self.r.s.quadrature_for(expr):
            z = np.asarray(self._fn(expr, [v1, v2])(*np.meshgrid(x, y)), dtype=float)
        return x, y, z

    def add(self, arg):
        from selplot._figure import Layer, crossings
        kind, _, rest = arg.strip().partition(" ")
        if kind not in KINDS:
            raise ValueError(f"a layer is one of: {', '.join(KINDS)}")
        if not self.panels:
            self.panel("")
        if kind == "follow":
            return self._follow(rest)
        if kind == "fixed":
            return self._fixed(rest)
        expr, *parts = _fields(rest)
        doms, opts, label = self._options(parts)
        put = self.panels[-1].layers.append
        if kind == "levels":
            w = self.r._solved(expr)
            if getattr(w, "spectrum", None) is None:
                raise ValueError(f"'{expr}' was not solved via eigen, so it has no levels")
            y = np.asarray(w.spectrum, dtype=float)
            self._note(w.label)
            return put(Layer("points", np.arange(y.size), y, label=label, opts={"size": 28, **opts}))
        if kind in ("curve", "fill"):
            if doms:
                x, y = self._line(expr, doms, opts)
            else:
                e, vs, at = expr.partition(" vs ")
                y = self._value(e)
                x = self._value(at) if vs else np.arange(len(y))
            if y.ndim == 2:             # one curve for each column
                names = _split(label) or [""] * y.shape[1]
                for j in range(y.shape[1]):
                    put(Layer(kind, x, y[:, j], label=names[j] if j < len(names) else "", opts=opts))
                return
            return put(Layer(kind, x, y, label=label, opts=opts))
        if kind == "path":
            if not doms and " vs " in expr:
                ey, _, ex = expr.partition(" vs ")
                y, x = self._value(ey).ravel(), self._value(ex).ravel()
                if x.shape != y.shape:
                    raise ValueError(f"path coordinates have different lengths ({x.size} vs {y.size})")
                return put(Layer("path", x, y, label=label, opts=opts))
            p = self._line(expr, doms, opts)[1] if doms else self._value(expr)
            if p.ndim == 2:
                if p.shape[0] in (2, 3) and p.shape[1] > 3:
                    p = p.T
                p = p[None]
            if p.ndim != 3 or p.shape[-1] not in (2, 3):
                raise ValueError("a path needs (N, 2), (N, 3), [x, y], or y vs x")
            for i, q in enumerate(p):
                put(Layer("path", q[:, 0], q[:, 1], label=label if not i else "", opts=opts)
                    if q.shape[1] == 2 else Layer("path3", q, label=label if not i else "", opts=opts))
            return
        if kind == "points":
            e, _, keep = expr.partition(" where ")
            e, _, col = e.partition(" colored ")
            if " vs " in e:
                ey, _, ex = e.partition(" vs ")
                y, x = self._value(ey).ravel(), self._value(ex).ravel()
                if x.shape != y.shape:
                    raise ValueError(f"point coordinates have different lengths ({x.size} vs {y.size})")
                p = np.column_stack([x, y])
            else:
                p = self._value(e)
                if p.ndim == 2 and p.shape[0] in (2, 3) and p.shape[1] > 3:
                    p = p.T
                if p.ndim < 2 or p.shape[-1] not in (2, 3):
                    raise ValueError("points needs (N, 2), (N, 3), [x, y], or y vs x")
                p = p.reshape(-1, p.shape[-1])
            c = self._value(col).ravel() if col else None
            if keep:
                k = self._value(keep).ravel() > 0
                p, c = p[k], None if c is None else c[k]
            return put(Layer("points3", p, z=c, opts=opts) if p.shape[1] == 3
                       else Layer("points", p[:, 0], p[:, 1], c, label, opts))
        if kind == "bars":
            y = self._value(expr).ravel()
            if label:
                opts["names"], label = _split(label), ""
            return put(Layer("bars", np.arange(y.size), y, opts=opts))
        if kind == "zero":
            axes = [np.linspace(a, b, int(opts.pop("n", 44))) for a, b in doms.values()]
            with self.r.s.quadrature_for(expr):
                f = self._fn(expr, list(doms))(*np.meshgrid(*axes, indexing="ij"))
            return put(Layer("points3", crossings(np.asarray(f, dtype=float), axes), opts=opts))
        if kind == "surface" and expr.startswith("["):
            x, y, p = self._grid(expr, doms, int(opts.pop("n", 61)))
            return put(Layer("surface", p[..., 0], p[..., 1], p[..., 2], opts=opts))
        if not doms:
            if kind == "lines":
                z = self._value(expr)
                return put(Layer("lines", np.arange(z.shape[1]), np.arange(z.shape[0]), z, opts=opts))
            if kind != "image":
                raise ValueError(f"'{kind}' needs two ranges, e.g. x=0..1, y=0..1")
            return put(Layer("image", z=self._value(expr), label=label, opts=opts))
        if len(doms) != 2:
            raise ValueError(f"'{kind}' needs two ranges, e.g. x=0..1, y=0..1")
        x, y, z = self._grid(expr, doms, int(opts.pop("n", {"arrows": 18, "surface": 61}.get(kind, 121))))
        if kind in ("stream", "arrows"):
            if z.shape[2:] != (2,):
                raise ValueError(f"'{kind}' needs two components, e.g. [u, v]")
            z = (z[..., 0], z[..., 1])
        elif kind == "surface":
            x, y = np.meshgrid(x, y)
        elif kind == "image":
            opts["extent"] = (x[0], x[-1], y[0], y[-1])
        put(Layer(kind, x, y, z, label, opts))

    def _follow(self, rest):
        """follow fit a=0..4 (9) [plot expr] ; options: the sweep as points on
        a line, an open circle where a solve did not converge."""
        from selplot._figure import Layer
        head, *parts = _fields(rest)
        _, opts, label = self._options(parts)
        m = re.match(r"(\w+)\s+(\w+)\s*=\s*(\[.+?\]|.+?\(\d+(?:\s+log)?\))(?:\s+plot\s+(.+))?$", head)
        if not m:
            raise ValueError("usage: :add follow fit a=0..4 (9) [plot expr]")
        values = self.r._sweep_values(m[3])
        n = len(values)
        r = self.r.s.follow(m[1], m[2], values, expr=m[4])
        self.r.s.notes.clear()
        x = np.asarray(r.values, dtype=float)
        y = np.array([np.asarray(e, dtype=float) for e in r.evals]) if r.expr else np.asarray(r.objectives)
        ok = np.array([c is not False for c in r.converged])
        from selplot._inspect import tally
        self.evidence[f"{m[1]} over {m[2]}"] = f"{m[1]} over {m[2]}: {tally(r.witnesses)}"
        if note := r.reads_note():
            self.evidence[f"{m[1]} over {m[2]}"] += f"; {note}"
        if not ok.all():
            self.warn = f"NOT CONVERGED: {int((~ok).sum())} of the sweep's {n} points, left out"
        x, y = x[ok], y.reshape(n, -1)[ok]
        if opts.pop("path", False):     # the first value against the second
            x, y = y[:, 0], y[:, 1:]
        names = ([label] if y.shape[1] == 1 else _split(label)) or [""] * y.shape[1]
        for j in range(y.shape[1]):
            c = {"color": opts["color"]} if "color" in opts else {}
            put = self.panels[-1].layers.append
            put(Layer("curve", x, y[:, j], label=names[j] if j < len(names) else "", opts=dict(opts)))
            put(Layer("points", x, y[:, j], opts={"size": 18, "again": True, **c}))

    def _fixed(self, rest):
        """fixed rosen(d) frac=12..28 (9) [int=8] [plot stall(x)] [ref expr] ; options"""
        from selplot._figure import Layer
        from ._fixed import parse_fixed_command
        head, *parts = _fields(rest)
        _, opts, label = self._options(parts)
        spec = parse_fixed_command(head)
        if spec["kind"] != "sweep":
            raise ValueError(":add fixed takes a format sweep, e.g. :add fixed rosen(d) frac=12..28 (9) plot stall(x)")
        sw = self.r.s.fixed_sweep(
            spec["call"], spec["fracs"], int_bits=spec["int_bits"],
            width=spec["width"], bound=spec["bound"],
            register=spec["register"], metric=spec["metric"],
            ref=spec["ref"],
        )
        ys, built, beyond = sw.values()
        xs = np.asarray(sw.fracs, dtype=float)
        ok_x = np.array([x for x, y, b, by in zip(xs, ys, built, beyond)
                         if b and not by and y is not None], dtype=float)
        ok_y = np.array([y for y, b, by in zip(ys, built, beyond)
                         if b and not by and y is not None], dtype=float)
        put = self.panels[-1].layers.append
        c = {"color": opts["color"]} if "color" in opts else {}
        if ok_x.size:
            put(Layer("curve", ok_x, ok_y, label=label or f"{sw.metric}({sw.register})", opts=dict(opts)))
            put(Layer("points", ok_x, ok_y, opts={"size": 24, "again": True, **c}))
        top_x = np.array([x for x, y, b, by in zip(xs, ys, built, beyond)
                          if b and by and y is not None], dtype=float)
        top_y = np.array([y for y, b, by in zip(ys, built, beyond)
                          if b and by and y is not None], dtype=float)
        if top_x.size:
            put(Layer("points", top_x, top_y,
                      label=f"no stall within {int(top_y[0])}",
                      opts={"size": 36, **c}))
        if sw.refs:
            put(Layer("curve", xs, np.asarray(sw.refs, dtype=float),
                      label=f"ref: {sw.ref_expr}",
                      opts={"dashed": True, "color": "gray"}))
        n_ref = sum(not b for b in built)
        self.evidence[f"fixed {sw.call}"] = sw.summary()
        if n_ref:
            self.warn = f"{n_ref} format(s) in the sweep were REFUSED"

    # --------------------------------------------------------------- finish
    def finish(self, title):
        if not any(p.layers for p in self.panels):
            raise ValueError("nothing to draw yet; :add a layer first")
        lines = list(self.evidence.values())
        if len(lines) > 2:
            own = [ln.split(", but reads ")[0] for ln in lines]
            rest = sum(a != b and "NOT CONVERGED" not in a for a, b in zip(own, lines))
            own = [a for a, b in zip(own, lines) if a == b or "NOT CONVERGED" in a]
            bad = sum("NOT CONVERGED" in ln for ln in own)
            free = sum("no convergence verdict" in ln for ln in own)
            unsure = sum("NOT certified" in ln for ln in own)
            good = len(lines) - bad - free - unsure - rest
            lines = [f"{len(lines)} solves: " + ("all converged" if good == len(lines) else ", ".join(
                f"{k} {t}" for k, t in ((good, "converged"), (bad, "NOT CONVERGED"),
                                        (unsure, "converged but NOT certified"),
                                        (rest, "on an answer that is not plainly converged"),
                                        (free, "with no verdict (fixed budget)")) if k))]
        return "\n".join(([title] if title else []) + lines), self.warn
