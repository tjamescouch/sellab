"""Stage 2 of selplot: a chosen subject becomes a plain plot spec.

A PlotSpec is data: the kind, the sampled values, labels, and the
evidence line. No matplotlib here, so subject choice and sampling are
testable without comparing images.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ._inspect import Description, inspect


@dataclass
class PlotSpec:
    kind: str                  # line | surface | heatmap | text
    title: str
    evidence: str
    x: np.ndarray | None = None
    y: np.ndarray | None = None
    z: np.ndarray | None = None       # surface / heatmap values
    xlabel: str = ""
    ylabel: str = ""
    text: str = ""
    warn: str = ""             # set when the solve did not converge
    extras: dict = field(default_factory=dict)


def _sample1(fn, a: float, b: float, n: int = 257) -> tuple[np.ndarray, np.ndarray]:
    xs = np.linspace(a, b, n)
    try:                                   # solved functions often vectorize
        ys = np.asarray(fn(xs), dtype=float)
        if ys.shape == xs.shape:
            return xs, ys
    except Exception:
        pass
    return xs, np.array([float(fn(x)) for x in xs])


def _sample2(fn, dom, n: int = 61) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    (a0, b0), (a1, b1) = dom
    xs = np.linspace(a0, b0, n)
    ys = np.linspace(a1, b1, n)
    try:                                   # grid-vectorized functions: one call
        X, Y = np.meshgrid(xs, ys)
        z = np.asarray(fn(X, Y), dtype=float)
        if z.shape == X.shape:
            return xs, ys, z
    except Exception:
        pass
    z = np.array([[float(fn(x, y)) for x in xs] for y in ys])
    return xs, ys, z


def spec(w, subject: str | None = None) -> PlotSpec:
    """Build the plot spec for a witness (or for one of its subjects)."""
    d: Description = inspect(w) if subject is None else __import__(
        "selplot"
    ).describe(w, subject)
    s, e = d.subject, d.evidence
    # None is a fixed-budget verdict (adam and friends): stated in the
    # evidence line, but not painted as a failure -- only False is
    warn = ("NOT CONVERGED -- this picture is not a solution"
            if e.converged is False else "")
    title = f"{s.name} -- {e.line()}"

    if s.kind == "fun1":
        (a, b) = s.domains[0]
        xs, ys = _sample1(s.fn, a, b)
        return PlotSpec("line", title, e.line(), x=xs, y=ys,
                        xlabel="x", ylabel=s.name, warn=warn)
    if s.kind == "fun2":
        xs, ys, z = _sample2(s.fn, s.domains)
        return PlotSpec("surface", title, e.line(), x=xs, y=ys, z=z,
                        xlabel="x", ylabel="y", warn=warn)
    if s.kind == "fun3":
        (a0, b0), (a1, b1), (a2, b2) = s.domains
        mid = 0.5 * (a2 + b2)
        fn3 = s.fn

        def fn(X, Y):
            return fn3(X, Y, mid + 0.0 * X)

        xs, ys, z = _sample2(fn, s.domains[:2])
        return PlotSpec("heatmap", f"{s.name} (mid-slice, 3rd var = {mid:g}) -- {e.line()}",
                        e.line(), x=xs, y=ys, z=z, xlabel="x", ylabel="y",
                        warn=warn, extras={"extent": (a0, b0, a1, b1)})
    if s.kind == "paths":
        v = np.asarray(s.value, dtype=float)
        if v.ndim == 2:
            lines = [v]
        elif v.shape[0] >= v.shape[1]:
            lines = [v[:, i, :] for i in range(v.shape[1])]  # [T, N, 2]
        else:
            lines = [v[k] for k in range(v.shape[0])]        # [K, T, 2]
        return PlotSpec("paths", title, e.line(), xlabel="x", ylabel="y",
                        warn=warn, extras={"lines": lines})
    if s.kind == "array":
        v = np.asarray(s.value, dtype=float)
        if v.size <= 32:
            # a small vector is a set of named quantities (weights, a
            # portfolio, gains), not a sampled curve: a line between its
            # entries draws an order that is not there
            return PlotSpec("bar", title, e.line(), x=np.arange(v.size), y=v,
                            xlabel="index", ylabel=s.name, warn=warn)
        return PlotSpec("line", title, e.line(), x=np.arange(v.size), y=v,
                        xlabel="index", ylabel=s.name, warn=warn,
                        extras={"steps": True})
    if s.kind == "matrix":
        return PlotSpec("heatmap", title, e.line(),
                        z=np.asarray(s.value, dtype=float), warn=warn)
    if s.kind == "alone":
        # one number has no shape to draw, but the objective around it does
        from ._views import landscape_spec
        try:
            return landscape_spec(w)
        except Exception:
            pass
    if s.kind in ("scalar", "alone"):
        return PlotSpec("text", title, e.line(),
                        text=f"{s.name} = {s.value:.8g}", warn=warn)
    # nothing selplot knows how to draw (3+ dimensional functions, deep
    # arrays): show the evidence as text rather than crash the session
    return PlotSpec("text", title, e.line(),
                    text=f"{s.name} ({s.kind}) has no 1D/2D picture yet\n{d.why}",
                    warn=warn)


def sel_lambda(target, expr: str, *params: str):
    """Compile a sel expression once into a grid-vectorized Python
    callable over the named parameters. A witness target evaluates in
    the solved selection's own scope (where-helpers visible); a program
    target sees published solutions."""
    import jax
    import jax.numpy as jnp
    from sel.parser import parse_expr

    if hasattr(target, "values") and hasattr(target, "converged"):   # witness
        if target.scope is None:
            raise ValueError("this witness keeps no scope to evaluate in")
        ev, env = target.scope
    else:                                                            # program
        ev, env = target.ev, target.scope
    f = ev.eval(parse_expr(f"\\{' '.join(params)}. ({expr})"), env)
    one = lambda *a: jnp.asarray(ev.value(f.call(ev, a)))  # noqa: E731

    def call(*arrays):
        ts = [jnp.asarray(a, dtype=jnp.float64) for a in arrays]
        if not any(t.ndim for t in ts):
            return np.asarray(one(*ts))
        shape = np.broadcast_shapes(*(t.shape for t in ts))
        flat = [jnp.broadcast_to(t, shape).ravel() for t in ts]
        out = jax.vmap(one)(*flat)
        return np.asarray(out).reshape(shape + out.shape[1:])

    call.point = one          # the traceable scalar form, for a gradient
    return call


def expr_spec(target, expr: str, domains_arg=None, n: int = 0, **domains) -> PlotSpec:
    """Sample any sel expression over one named domain (a line) or two
    (a heatmap): expr_spec(w, "g(r) / r", r=(0.02, 1)). Domains may come
    as a dict in `domains_arg` instead, so a variable named n (or any
    Python parameter name) still plots."""
    if domains_arg:
        domains = {**domains_arg, **domains}
    if len(domains) not in (1, 2):
        raise ValueError("give one domain (line) or two (heatmap), e.g. r=(0.02, 1)")
    names = list(domains)
    f = sel_lambda(target, expr, *names)
    if len(domains) == 1:
        (var, (a, b)), = domains.items()
        xs = np.linspace(float(a), float(b), n or 257)
        return PlotSpec("line", expr, f"{expr} over {var} in [{a:g}, {b:g}]",
                        x=xs, y=f(xs), xlabel=var, ylabel=expr)
    (v1, (a1, b1)), (v2, (a2, b2)) = domains.items()
    m = n or 121
    xs = np.linspace(float(a1), float(b1), m)
    ys = np.linspace(float(a2), float(b2), m)
    X, Y = np.meshgrid(xs, ys)
    return PlotSpec("heatmap", expr, f"{expr} over {v1}, {v2}",
                    z=f(X, Y), xlabel=v1, ylabel=v2,
                    extras={"extent": (float(a1), float(b1), float(a2), float(b2))})
