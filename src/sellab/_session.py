"""The sellab session: a live sel program built one definition at a time.

sel itself rightly rejects two definitions of one name; the session keeps
one block per name (redefining replaces, in the block's original position,
so order-sensitive programs stay valid) and rebuilds the Program on every
change -- rebuilding is sub-millisecond, solves are the cost. Witnesses
are cached and all invalidated on any change (coarse but correct; a
dependency graph can refine it later). A definition is free; referencing
its name solves it.
"""
from __future__ import annotations

import re

_NAME = re.compile(r"^\s*([A-Za-z_][A-Za-z_0-9]*)")


def stmt_key(block: str) -> tuple[str, str]:
    """(kind, name) for a top-level sel statement block: h0 = ... is
    ('def', 'h0'); h0 via newton ... is ('via', 'h0'); f(x) = ... is
    ('def', 'f')."""
    m = _NAME.match(block)
    if not m:
        raise ValueError(f"not a definition: {block[:40]!r}")
    name = m.group(1)
    rest = block[m.end():].lstrip()
    if rest.startswith("via") or rest.startswith("disc"):
        return ("via", name)
    return ("def", name)


class Session:
    def __init__(self, data=None, config=None):
        self.blocks: dict[tuple[str, str], str] = {}   # (kind, name) -> source
        self.order: list[tuple[str, str]] = []
        self.data = dict(data or {})
        self.config = config
        self.warm = False
        self._program = None
        self._witnesses: dict[str, object] = {}
        self._starts: dict[str, dict] = {}             # for :warm re-solves
        self._user_starts: dict[str, object] = {}      # :start expressions

    # ------------------------------------------------------------- program
    @property
    def source(self) -> str:
        return "\n".join(self.blocks[k] for k in self.order) + "\n"

    def _invalidate(self, name: str | None = None):
        """The program always rebuilds; witnesses survive unless `name`
        (or anything depending on it, textually and transitively) is one
        of theirs. define() of a brand-new name keeps every witness --
        sel is define-before-use, so nothing existing can mention it."""
        self._program = None
        if name is None:
            self._witnesses.clear()
            return
        affected = self._dependents(name)
        for n in list(self._witnesses):
            if n in affected:
                del self._witnesses[n]

    def _dependents(self, name: str) -> set[str]:
        """Names whose blocks mention `name`, transitively. A textual
        word-boundary search over-approximates real dependence, which is
        the safe direction for invalidation."""
        affected = {name}
        changed = True
        while changed:
            changed = False
            for (_, n), src in self.blocks.items():
                if n in affected:
                    continue
                if any(re.search(rf"\b{re.escape(a)}\b", src) for a in affected):
                    affected.add(n)
                    changed = True
        return affected

    @property
    def program(self):
        if self._program is None:
            import sel
            self._program = sel.Program(self.source, data=self.data or None,
                                        config=self.config)
        return self._program

    # ----------------------------------------------------------- mutation
    def try_define(self, block: str) -> tuple[str, str]:
        """define(), but parsed immediately and rolled back on failure, so
        the REPL can offer a continuation prompt instead of keeping a
        broken block."""
        key = stmt_key(block)
        existed, old = key in self.blocks, self.blocks.get(key)
        in_order = key in self.order
        self.define(block)
        try:
            self.program                     # parse now
        except Exception:
            if existed:
                self.blocks[key] = old
            else:
                del self.blocks[key]
                if not in_order:
                    self.order.remove(key)
            self._invalidate()
            raise
        return key

    def define(self, block: str) -> tuple[str, str]:
        """Add or replace one top-level statement. Replacement keeps the
        original position, so later definitions still see it."""
        key = stmt_key(block)
        new = key not in self.blocks
        if not new and self.blocks[key] == block.rstrip():
            return key                      # a true no-op changes nothing
        if new:
            self.order.append(key)
        self.blocks[key] = block.rstrip()
        if new and self._program is not None:
            # bind into the live program: same evaluator, same store, so
            # published solutions stay visible -- the REPL's core move
            # (solve h0, then define h1 chaining on it). On any failure,
            # fall back to a rebuild.
            try:
                self._bind_live(self.blocks[key])
            except Exception:
                self._program = None
        elif new:
            pass                            # program builds lazily
        else:
            self._invalidate(key[1])
        return key

    def _bind_live(self, block: str):
        import sel.nodes as N
        from sel.parser import parse
        from sel.values import Thunk

        p = self._program
        for stmt in parse(block):
            if isinstance(stmt, N.Def):
                # a user definition replaces any publication of the name
                if stmt.name in p.scope.vars:
                    del p.scope.vars[stmt.name]
                    p._published.discard(stmt.name)
                p.ev.bind_defs(p.globals, [stmt])
                p.stmts.append(stmt)
                v = p.globals.vars.get(stmt.name)
                if isinstance(v, Thunk) and v.node is not None:
                    p.def_origin[stmt.name] = v.node
            elif isinstance(stmt, N.Strategy):
                p.strategies.setdefault(stmt.target, []).append(stmt)
                p.stmts.append(stmt)
            else:
                raise ValueError("only definitions and via lines bind live")

    def load(self, path) -> list[tuple[str, str]]:
        """Load a .sel file as individual blocks (top-level statements
        start at column 0; continuation lines are indented)."""
        keys = []
        block: list[str] = []
        for line in open(path).read().splitlines():
            bare = line.split("--")[0].rstrip()
            if not bare.strip():
                continue
            if not line[0].isspace() and block:
                keys.append(self.define("\n".join(block)))
                block = []
            block.append(bare)
        if block:
            keys.append(self.define("\n".join(block)))
        return keys

    def set_data(self, name: str, value):
        self.data[name] = value
        self._invalidate()

    def set_start(self, name: str, expr: str):
        """A starting iterate for a function unknown, written as a sel
        expression over the integral's variables and projected onto the
        unknown's own Chebyshev discretization (degrees from the via
        line, domain from the integral) -- how a saddle at zero is
        escaped without leaving the REPL (schrodinger, bec)."""
        import numpy as np
        from numpy.polynomial import chebyshev as Ch

        import selplot

        label, ncoef = self._disc_of(name)
        degs = [n - 1 for n in ncoef]            # cheb(n) = n coefficients
        names, doms = self._int_axes(label)
        f = selplot.sel_lambda(self.program, expr, *names)
        pts = [np.cos(np.pi * np.arange(d + 1) / d) for d in degs]
        grids = np.meshgrid(*[0.5 * (b - a) * p + 0.5 * (b + a)
                              for p, (a, b) in zip(pts, doms)], indexing="ij")
        vals = np.asarray(f(*grids), dtype=float)
        if len(degs) == 1:
            coeffs = Ch.chebfit(pts[0], vals, degs[0])
        elif len(degs) == 2:
            c1 = np.apply_along_axis(lambda col: Ch.chebfit(pts[1], col, degs[1]), 1, vals)
            coeffs = np.apply_along_axis(lambda row: Ch.chebfit(pts[0], row, degs[0]), 0, c1)
        else:
            raise ValueError("starts cover 1D and 2D unknowns so far")
        self._user_starts[name] = coeffs
        # the start seeds the NEXT solve of that selection
        self._witnesses.pop(label, None)
        return coeffs

    def _disc_of(self, uname: str) -> tuple[str, tuple[int, ...]]:
        """(selection label, cheb degrees) for a function unknown, read
        from its via line's disc clause."""
        for (k, n), src in self.blocks.items():
            if k != "via":
                continue
            m = re.search(rf"\b{re.escape(uname)}\s*:\s*cheb\(([0-9,\s]+)\)", src)
            if m:
                return n, tuple(int(d) for d in m.group(1).split(","))
        raise ValueError(f"no via line discretizes '{uname}' (disc {uname}: cheb(...))")

    def _int_axes(self, label: str) -> tuple[list[str], list[tuple[float, float]]]:
        """The selection's integral variables and their domains."""
        import sel.nodes as N
        from sel.evaluator import walk

        p = self.program
        node = p[label].node
        for nn in walk(node.body):
            if isinstance(nn, N.Binder) and nn.kind == "int":
                names, doms = [], []
                for b in nn.binds:
                    dom = p.ev.eval(b.domain, p.scope)
                    names.append(b.name)
                    doms.append((float(p.ev.value(dom.lo)), float(p.ev.value(dom.hi))))
                return names, doms
        raise ValueError(f"'{label}' has no integral to read a domain from")

    # ------------------------------------------------------------ solving
    def names(self) -> list[str]:
        return [n for (k, n) in self.order if k == "def"]

    def selections(self) -> list[str]:
        return list(self.program.selections())

    def run(self, name: str):
        if name in self._witnesses:
            return self._witnesses[name]
        unknowns = {b.name for b in self.program[name].node.binds}
        start = {k: v for k, v in self._user_starts.items() if k in unknowns}
        if self.warm:
            start = {**start, **(self._starts.get(name) or {})}
        w = self.program.run(name, start=start or None)
        self._witnesses[name] = w
        self._starts[name] = self._warm_start(w)
        return w

    @staticmethod
    def _warm_start(w) -> dict:
        import numpy as np
        start = {}
        for name, val in w.values.items():
            inner = getattr(val, "fn", None)
            if inner is not None and hasattr(inner, "coefficients"):
                start[name] = np.asarray(inner.coefficients)
            elif not callable(val):
                start[name] = np.asarray(val)
        return start

    def eval(self, expr: str):
        return self.program.eval(expr)
