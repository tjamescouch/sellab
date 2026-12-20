"""Five questions about an answer, each a PlotSpec (no matplotlib here).

- landscape: is this the bottom? The objective around a witness.
- contour: a field over two variables as labelled isolines, with arrows.
- spectrum: the eigenvalues of a matrix, a witness's curvature, or its ladder.
- resid: what is left over, as a distribution and in order.
- cloud: a function of three variables, as points drawn from its square.

Each spec carries `extras["say"]`: the same finding in words, for the prompt.
"""
from __future__ import annotations

import numpy as np

from ._inspect import inspect
from ._spec import PlotSpec, sel_lambda

N1, N2 = 241, 61                    # samples along a line, per side of a plane


def problem_of(w):
    q = getattr(w, "problem", None)
    if q is None:
        raise ValueError(
            "this witness does not keep its problem: a min-max game has no single "
            "objective to look at, and selection-calculus 1.1.0 and older never kept it")
    return q


def _head(w):
    e = inspect(w).evidence
    warn = ("NOT CONVERGED -- this picture is not a solution"
            if e.converged is False else "")
    return e.line(), warn


# ------------------------------------------------------------------ landscape

def _axes_for(q, along):
    """[(label, unit direction, where the answer sits on it)], and a note."""
    n = q.point.size
    if along:
        out = []
        for name in along:
            if name not in q.names:
                some = ", ".join(q.names[:6]) + (", ..." if n > 6 else "")
                raise ValueError(f"no coordinate '{name}'; this problem has {some}")
            k = q.names.index(name)
            out.append((name, np.eye(n)[k], float(q.point[k])))
        return out, ""
    if n <= 2:
        return _axes_for(q, q.names)
    try:
        vals, dirs = q.curvature()
    except Exception as ex:
        raise ValueError(f"{str(ex).splitlines()[0]}; name one or two coordinates: "
                         f":landscape fit along {q.names[0]}, {q.names[1]}") from None
    if not len(vals):
        raise ValueError("the constraints leave no direction to move in")
    return ([(f"softest direction (curvature {vals[0]:.3g})", dirs[0], 0.0)]
            + [(f"next softest (curvature {v:.3g})", d, 0.0)
               for v, d in zip(vals[1:2], dirs[1:2])],
            f"{n} unknowns, seen along the directions the objective holds most weakly")


def landscape_spec(w, along=None, window=None) -> PlotSpec:
    """The objective around a witness: a curve along one direction, a contour
    map over two. `along`: one or two coordinate names (see w.problem.names);
    by default the unknowns themselves when there are one or two, and the two
    directions of least curvature otherwise. `window`: a (lo, hi) per axis.

    Points that break a constraint are marked, and equality constraints are
    followed: a slice is pulled back onto them. If the picture holds an
    allowed point better than the answer, it is marked, and said."""
    q = problem_of(w)
    if along and len(along) > 2:
        raise ValueError("a landscape is drawn along one or two coordinates")
    axes, note = _axes_for(q, along)
    if window and len(window) != len(axes):
        raise ValueError(f"{len(axes)} axes but {len(window)} ranges")
    reach = 1.5 * max(1.0, float(np.max(np.abs(q.point))))
    probes = None
    if window is None:
        window = [(c - reach, c + reach) for _, _, c in axes]
        if len(axes) == 1 and q.point.size == 1 and "unlocalized" in (w.caveats or []):
            # sel's flat-tail probes: the same points, out to one decade
            probes = float(q.point[0]) * np.array([1.37, 2.6, 5.3, 10.0])
            far = 1.05 * probes[-1]
            window = [tuple(sorted((-0.1 * far, far)))]
    size = N1 if len(axes) == 1 else N2
    # the answer is one of the samples, so the curve passes through it
    ticks = [np.unique(np.append(np.linspace(float(a), float(b), size), c))
             if a <= c <= b else np.linspace(float(a), float(b), size)
             for (a, b), (_, _, c) in zip(window, axes)]

    def points(*grids):
        X = np.broadcast_to(q.point, np.shape(grids[0]) + q.point.shape).copy()
        for g, (_, d, c) in zip(grids, axes):
            X = X + (np.asarray(g)[..., None] - c) * d
        return q.pull_back(X)

    X = points(*np.meshgrid(*ticks)) if len(axes) == 2 else points(ticks[0])
    f, viol = np.asarray(q.objective(X)), np.asarray(q.violation(X))
    allowed = np.isfinite(f) & (viol <= q.tolerance)
    sign = 1.0 if w.kind in ("argmin", "min") else -1.0
    word = "lower" if sign > 0 else "higher"
    fx = float(w.objective)
    better = None
    g = np.where(allowed, sign * f, np.inf)
    k = np.unravel_index(int(np.argmin(g)), g.shape)
    if g[k] < sign * fx - 1e-6 * (1.0 + abs(fx)):
        at = [ticks[0][k[0]]] if len(axes) == 1 else [ticks[0][k[1]], ticks[1][k[0]]]
        better = (*map(float, at), float(f[k]))
    ev, warn = _head(w)
    share = float(np.mean(~allowed))
    if better:
        where = ", ".join(f"{v:.4g}" for v in better[:-1])
        say = f"a {word} point is in view: {better[-1]:.6g} at {where}, against {fx:.6g}"
    else:
        say = f"nothing {word} than the answer in this window"
    if share:
        pct = f"{share:.0%}" if share >= 0.01 else "under 1%"
        say += f"; {pct} of it breaks a constraint or is undefined"
    title = f"{w.label}: the objective around the answer -- {ev}\n{say}"
    if note:
        title += f"\n{note}"
    extras = {"say": say, "answer": (*[c for _, _, c in axes], fx), "better": better,
              "better_word": word, "allowed": allowed,
              "inside": all(a <= c <= b for (a, b), (_, _, c) in zip(window, axes))}
    if probes is not None:
        extras["probes"] = (probes, np.asarray(q.objective(probes[:, None])))
    if len(axes) == 1:
        return PlotSpec("landscape", title, ev, x=ticks[0], y=f, xlabel=axes[0][0],
                        ylabel="objective", warn=warn, extras=extras)
    return PlotSpec("landscape", title, ev, x=ticks[0], y=ticks[1], z=f,
                    xlabel=axes[0][0], ylabel=axes[1][0], warn=warn, extras=extras)


# -------------------------------------------------------------------- contour

def contour_spec(target, expr: str, domains: dict, arrows=None, n: int = 121) -> PlotSpec:
    """Isolines of a sel expression over two named variables. `arrows=True`
    adds the expression's gradient; `arrows="[u, v]"` any pair of components."""
    import jax
    import jax.numpy as jnp
    if len(domains) != 2:
        raise ValueError("a contour needs two variables, e.g. x=-1..1, y=0..2")
    (v1, (a1, b1)), (v2, (a2, b2)) = domains.items()
    xs, ys = np.linspace(a1, b1, n), np.linspace(a2, b2, n)
    f = sel_lambda(target, expr, v1, v2)
    z = np.asarray(f(*np.meshgrid(xs, ys)), dtype=float)
    if z.shape != (n, n):
        raise ValueError(f"contours need a number at each point; '{expr}' has "
                         f"shape {z.shape[2:]}")
    extras, title = {}, expr
    if arrows:
        m = 18
        gx = a1 + (np.arange(m) + 0.5) * (b1 - a1) / m
        gy = a2 + (np.arange(m) + 0.5) * (b2 - a2) / m
        GX, GY = np.meshgrid(gx, gy)
        if arrows is True:
            one = f.point
            G = jax.vmap(jax.grad(lambda p: one(p[0], p[1])))(
                jnp.stack([GX.ravel(), GY.ravel()], axis=1))
            field, name = np.asarray(G).reshape(m, m, 2), "its gradient"
        else:
            field, name = np.asarray(sel_lambda(target, arrows, v1, v2)(GX, GY)), arrows
            if field.shape != (m, m, 2):
                raise ValueError(f"arrows need two components at each point; '{arrows}' "
                                 f"has shape {field.shape[2:]}")
        big = float(np.nanmax(np.hypot(field[..., 0], field[..., 1])))
        extras["arrows"] = (gx, gy, field[..., 0], field[..., 1])
        title += f"\narrows: {name}, longest {big:.3g}"
    k = np.unravel_index(int(np.nanargmin(z)), z.shape)
    j = np.unravel_index(int(np.nanargmax(z)), z.shape)
    extras["say"] = (f"{expr}: from {z[k]:.5g} at ({xs[k[1]]:.3g}, {ys[k[0]]:.3g}) "
                     f"to {z[j]:.5g} at ({xs[j[1]]:.3g}, {ys[j[0]]:.3g})")
    return PlotSpec("contour", title, "", x=xs, y=ys, z=z, xlabel=v1, ylabel=v2,
                    extras=extras)


# ------------------------------------------------------------------- spectrum

def degenerate(vals, rel: float = 1e-6) -> list:
    """Runs of equal eigenvalues, as (first index, count), count >= 2."""
    vals = np.asarray(vals, dtype=float)
    tol = rel * max(float(np.max(np.abs(vals))) * 1e-3, 1e-300)
    out, i = [], 0
    while i < len(vals):
        j = i + 1
        while j < len(vals) and vals[j] - vals[j - 1] <= max(tol, rel * abs(vals[j])):
            j += 1
        if j - i > 1:
            out.append((i, j - i))
        i = j
    return out


def spectrum_spec(obj, name: str = "", show: int = 12) -> PlotSpec:
    """Sorted eigenvalues. A witness solved via eigen shows its ladder, the
    lowest `show` levels; any other witness shows the curvature at the answer
    (negative: a saddle); a symmetric matrix its eigenvalues; any other matrix
    its singular values."""
    evidence = warn = ""
    total = None
    if hasattr(obj, "converged"):
        evidence, warn = _head(obj)
        name = name or obj.label
        if getattr(obj, "spectrum", None) is not None:
            vals, kind = np.asarray(obj.spectrum, dtype=float), "levels"
            if obj.kind in ("argmax", "max"):
                vals = vals[::-1]
            total = vals.size
            vals = np.sort(vals[:show] if obj.kind in ("argmin", "min") else vals[-show:])
        else:
            vals, kind = np.asarray(problem_of(obj).curvature()[0], dtype=float), "curvature"
            if not vals.size:
                raise ValueError("the constraints leave no direction to move in")
    else:
        M = np.asarray(obj, dtype=float)
        if M.ndim != 2:
            raise ValueError(f"a spectrum needs a matrix or a solved selection; "
                             f"'{name}' has rank {M.ndim}")
        if not np.all(np.isfinite(M)):
            raise ValueError(f"'{name}' has entries that are not finite")
        if M.shape[0] == M.shape[1] and np.allclose(M, M.T, rtol=1e-10,
                                                    atol=1e-12 * np.abs(M).max(initial=0)):
            vals, kind = np.linalg.eigvalsh((M + M.T) / 2), "eigenvalues"
        else:
            vals, kind = np.sort(np.linalg.svd(M, compute_uv=False)), "singular values"
    top = float(np.max(np.abs(vals)))
    floor = 1e-12 * top if kind != "levels" else 0.0      # rounding, not a sign
    neg, zero = int(np.sum(vals < -floor)), int(np.sum(np.abs(vals) <= floor))
    low = float(np.min(np.abs(vals)))
    cond = np.inf if low <= np.finfo(float).eps * top else top / low
    runs = degenerate(vals)
    if kind == "levels":
        say = f"the lowest {vals.size} of {total} levels: {vals[0]:.6g}"
        if vals.size > 1:
            say += f", then {vals[1]:.6g} (gap {vals[1] - vals[0]:.3g})"
    else:
        noun = {"curvature": "curvatures"}.get(kind, kind)
        say = (f"{vals.size} {noun} from {vals[0]:.4g} to {vals[-1]:.4g}"
               if vals.size > 1 else f"1 {noun[:-1]}, {vals[0]:.4g}")
        if kind == "curvature":
            say += (f"; {neg} negative: a saddle, not an optimum" if neg
                    else f"; none negative, {zero} flat" if zero else "; all positive")
        elif neg:
            say += f"; {neg} negative"
        say += (f"; condition number {cond:.3g}" if np.isfinite(cond)
                else "; singular to rounding")
    if runs:
        i, m = runs[0]
        say += f"; {m} equal at {vals[i]:.6g}" + (
            f", {len(runs)} such groups" if len(runs) > 1 else "")
    what = {"levels": "eigenvalues",
            "curvature": "curvature at the answer"}.get(kind, kind)
    title = f"{name}: {what}" + (f" -- {evidence}" if evidence else "") + f"\n{say}"
    return PlotSpec("spectrum", title, evidence, x=np.arange(vals.size), y=vals,
                    xlabel="index, smallest first", ylabel=what, warn=warn,
                    extras={"say": say, "what": kind, "negative": neg, "cond": cond,
                            "floor": floor, "degenerate": runs})


# ---------------------------------------------------------------------- resid

def summary(v) -> dict:
    """Centre, spread and outliers (Tukey: beyond 3 IQR from the quartiles)."""
    r = np.asarray(v, dtype=float).ravel()
    r = r[np.isfinite(r)]
    if r.size < 2:
        raise ValueError("a distribution needs at least two finite values")
    q1, med, q3 = np.percentile(r, [25, 50, 75])
    reach = 3.0 * (q3 - q1)
    sd = float(np.std(r, ddof=1))
    return {"n": r.size, "mean": float(np.mean(r)), "median": float(med),
            "q1": float(q1), "q3": float(q3), "rms": float(np.sqrt(np.mean(r ** 2))),
            "offset": abs(float(np.mean(r))) / (sd / np.sqrt(r.size)) if sd > 0 else 0.0,
            "fence": (float(q1 - reach), float(q3 + reach))}


def hist_spec(values, name: str, evidence: str = "", warn: str = "",
              constraints=None, is_residual: bool = False) -> PlotSpec:
    """The distribution of an array's entries beside the entries in order."""
    v = np.asarray(values, dtype=float)
    s = summary(v)
    lo, hi = s["fence"]
    flat = v.ravel()
    out = np.flatnonzero((flat < lo) | (flat > hi)) if hi > lo else np.zeros(0, int)
    say = (f"{name}: {s['n']} values, median {s['median']:.3g}, middle half "
           f"{s['q1']:.3g} to {s['q3']:.3g}, RMS {s['rms']:.3g}, {out.size} outlier"
           + "s" * (out.size != 1))
    if is_residual and s["offset"] > 4:
        say += f"; the mean is off zero by {s['offset']:.1f} standard errors"
    extras = {"say": say, "stats": s, "outliers": out, "constraints": constraints,
              "residual": is_residual}
    title = (f"{evidence}\n" if evidence else "") + say
    if constraints is not None:
        title += f"\n{constraints['say']}"
        extras["say"] += "; " + constraints["say"]
    return PlotSpec("resid", title, evidence, y=v, xlabel=name, warn=warn, extras=extras)


def _constraint_view(q):
    eq, ineq = (np.asarray(a, dtype=float) for a in q.constraints(q.point))
    if not eq.size + ineq.size:
        return None
    # a bound counts as tight when it is within a float32's reach of binding
    tight = int(np.sum(ineq > -1e-4))
    bits = []
    if ineq.size:
        bits.append(f"{tight} of {ineq.size} inequalities tight")
    if eq.size:
        bits.append(f"{eq.size} equalities held to {np.abs(eq).max():.1e}")
    return {"eq": eq, "ineq": ineq, "tight": tight, "say": ", ".join(bits)}


def resid_spec(w, which: str | None = None) -> PlotSpec:
    """What a fit leaves over: the squared differences in its objective,
    unsquared, and how tightly its constraints hold."""
    q = problem_of(w)
    ev, warn = _head(w)
    found = q.residuals()
    con = _constraint_view(q)
    if which is not None:
        found = [r for r in found if r[0] == which] or found
    if found:
        # the data term has the most entries of its own; ties keep program order
        name, v = max(found, key=lambda r: r[1].size)
        sp = hist_spec(v, name, ev, warn, constraints=con, is_residual=True)
        others = [r[0] for r in found if r[0] != name]
        if others:
            sp.extras["say"] += "; also here: " + ", ".join(others) + " (:hist draws any)"
        return sp
    if con is None:
        raise ValueError("no squared difference could be read out of the objective, and "
                         "there are no constraints; :hist <expr> draws any expression's values")
    return PlotSpec("resid", f"{ev}\n{con['say']}", ev, warn=warn,
                    extras={"say": con["say"], "constraints": con, "residual": True})


# ---------------------------------------------------------------------- cloud

def _upright(f, *grids):
    """An eigenfunction is as good as its negative. Choose the sign that is
    positive at the peak with the largest x + y + z, so a picture does not
    depend on which one the solver returned."""
    top = np.abs(f) >= 0.98 * np.abs(f).max()
    k = np.argmax(np.where(top, sum(grids), -np.inf))
    return -f if f.ravel()[k] < 0 else f


def cloud_spec(*witnesses, points: int = 16000, n: int = 72) -> PlotSpec:
    """A solved function of three variables as a cloud, one panel for each
    witness: points drawn with probability proportional to its square (for a
    wavefunction, where the particle is found), marked by the sign there."""
    if not witnesses:
        raise ValueError("a cloud needs a solved selection")
    rng, panels, lines, warn = np.random.default_rng(0), [], [], ""
    for w in witnesses:
        s = next((s for s in inspect(w).candidates if s.kind == "fun3"), None)
        if s is None:
            raise ValueError(f"'{w.label}' holds no function of three variables")
        ticks = [np.linspace(a, b, n) for a, b in s.domains]
        G = np.meshgrid(*ticks, indexing="ij")
        f = np.asarray(s.fn(*G), dtype=float)
        if not (np.isfinite(f).all() and f.any()):
            raise ValueError(f"'{s.name}' is zero or not finite somewhere, so its square "
                             "is not a density")
        if getattr(w, "spectrum", None) is not None:
            f = _upright(f, *G)
        p = f.ravel() ** 2
        idx = rng.choice(p.size, size=points, p=p / p.sum())
        cell = np.array([t[1] - t[0] for t in ticks])
        at = np.stack([g.ravel()[idx] for g in G], axis=1)
        at = at + rng.uniform(-0.5, 0.5, at.shape) * cell
        panels.append({"name": s.name, "label": f"{w.label}    {float(w.objective):.4g}",
                       "at": at, "positive": f.ravel()[idx] >= 0,
                       "core": p[idx] > np.quantile(p[idx], 0.55),
                       "centre": np.array([(a + b) / 2 for a, b in s.domains])})
        ev, bad = _head(w)
        lines.append(ev)
        warn = warn or bad
    names = ", ".join(q["name"] for q in panels)
    say = (f"{names}: {points} points{' each' if len(panels) > 1 else ''}, drawn from the "
           "solved function squared; blue is positive, red negative")
    return PlotSpec("cloud", "\n".join([say] + lines), "; ".join(lines), warn=warn,
                    extras={"say": say, "panels": panels})
