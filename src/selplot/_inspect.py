"""Stage 1 of selplot: inspect a witness and choose the picture's subject.

Everything here is plain data in, plain data out: no matplotlib. The
rules (verified against sel at HEAD, see NOTES.md):

- subjects come from the witness: where-helpers reachable through
  w.fn(name), then the unknowns in w.values;
- a where-helper is preferred when it is built on a function unknown
  and its body contains no derivative (a Deriv node), because that is
  the quantity the program's author named -- soapfilm's surface u, not
  the bubble-factor coefficient v;
- domains are read from the program (ChebFn a/b, ChebNFn domains),
  never guessed from array shapes.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Subject:
    name: str
    kind: str                 # fun1 | fun2 | funN | array | matrix | scalar | alone
    source: str               # where | unknown
    domains: tuple = ()       # ((a, b), ...) for functions
    shape: tuple = ()         # for arrays
    fn: object = None         # callable for functions
    value: object = None      # the array / scalar itself

    @property
    def plot_kind(self) -> str:
        return {
            "fun1": "line",
            "fun2": "surface",
            "fun3": "slice",
            "array": "line",
            "matrix": "heatmap",
            "paths": "paths",
            "scalar": "text",
            "alone": "landscape",
        }.get(self.kind, "none")


STALLED = "NOT CONVERGED -- a stalled iterate, not a solution"


def upstream(w) -> list:
    """The solves whose answers `w` was solved from, however far back, each
    once. A session writes the direct ones on the witness, as `reads`."""
    out, todo = [], list(getattr(w, "reads", ()))
    while todo:
        r = todo.pop(0)
        if not any(r is o for o in out):
            out.append(r)
            todo += getattr(r, "reads", ())
    return out


def standing(w):
    """The solver's own verdict, except that an answer computed from a
    stalled iterate is not a solution either."""
    stalled = any(u.converged is not None and not u.converged for u in upstream(w))
    return False if stalled else w.converged


def moved(w, by=None) -> list:
    """[(network, label)]: what `w` was solved from and another solve, `label`,
    has fitted again since. A session writes it on the witness. Those that `by`
    fitted are left out: it is the newer of the two. An answer out of date has
    its own word for that."""
    if getattr(w, "out_of_date", False):
        return []
    return [m for m in getattr(w, "moved", ()) if m[1] != getattr(by, "label", None)]


def verdict_of(w) -> str:
    """The verdict of a solve in words, and of what it read when that is not
    plainly converged."""
    def own(u):
        return ", but ".join([verdict(u.converged, getattr(u, "caveats", None) or ()),
                              *(f"{label} has refitted {net} since" for net, label in moved(u, w))])

    said = own(w)
    reads = [f"{u.label} ({v})" for u in upstream(w) if (v := own(u)) != "converged"]
    return said + (f", but reads {', '.join(reads)}" if reads else "")


def verdict(converged, caveats=()) -> str:
    """A solver's verdict in words. Every title and prompt line takes it from
    here: None is a fixed budget, which is neither a pass nor a failure, and
    a caveat is sel saying the number may be wrong although its test passed."""
    if converged is None:
        return "no convergence verdict (fixed budget)"
    if not converged:
        return "NOT CONVERGED"
    if caveats:
        return f"converged but NOT certified ({'; '.join(caveats)})"
    return "converged"


def tally(witnesses) -> str:
    """The verdicts of several solves, counted: `3 of 4 converged, 1 NOT
    CONVERGED`."""
    said = [verdict_of(w) for w in witnesses]
    kinds = list(dict.fromkeys(said))
    kinds.sort(key=lambda k: ("converged", "NOT CONVERGED").index(k) if k in (
        "converged", "NOT CONVERGED") else 2)
    return ", ".join(f"{said.count(k)}{f' of {len(said)}' if not i else ''} {k}"
                     .replace(" no convergence", " with no convergence")
                     for i, k in enumerate(kinds))


@dataclass
class Evidence:
    label: str
    kind: str                 # argmin | argmax
    objective: float
    converged: bool | None    # None: fixed-budget run, no verdict either way
    violation: float
    method: str
    residuals: list = field(default_factory=list)  # sel's equation evidence:
                              # (rms, scale, satisfied|None, domain) per term
    caveats: list = field(default_factory=list)    # why a converged number may be wrong
    status: str = ""          # the verdict in words, what it read included
    stands: bool | None = None                     # converged, unless it read a stall

    @property
    def warn(self) -> str:
        """What the figure itself must carry, or nothing."""
        return STALLED if self.stands is False else ""

    def line(self) -> str:
        status = self.status
        v = f", violation {self.violation:.1e}" if self.violation else ""
        r = ""
        if self.residuals:
            # the worst equation term carries the headline: a solve can
            # converge to the best COMPROMISE of an unsatisfiable equation
            rms, scale, ok, _ = max(self.residuals,
                                    key=lambda e: e[0] / e[1] if e[1]
                                    else float("inf"))
            r = (f", equation RMS {rms:.1e}"
                 + ("" if ok is None else "" if ok else " (NOT satisfied)"))
        return f"{self.kind} {self.label}: objective {self.objective:.6g} via {self.method}, {status}{v}{r}"


@dataclass
class Description:
    subject: Subject
    evidence: Evidence
    candidates: list = field(default_factory=list)
    why: str = ""

    def __str__(self) -> str:
        s = self.subject
        dom = " on " + " x ".join(f"[{a:g}, {b:g}]" for a, b in s.domains) if s.domains else ""
        shape = f" shape {s.shape}" if s.shape else ""
        return (f"subject {s.name} ({s.source}{dom}{shape}) -> {s.plot_kind}\n"
                f"  why: {self.why}\n"
                f"  {self.evidence.line()}")


def _domains(bound_fn) -> tuple:
    """(a, b) per axis, from the solved function the witness holds."""
    inner = getattr(bound_fn, "fn", bound_fn)
    if hasattr(inner, "domains"):
        return tuple(tuple(d) for d in inner.domains)
    if hasattr(inner, "a") and hasattr(inner, "b"):
        return ((float(inner.a), float(inner.b)),)
    return ()


def _mentions(node, name: str) -> bool:
    from sel.evaluator import walk
    import sel.nodes as N
    return any(isinstance(n, N.Name) and n.id == name for n in walk(node))


def _has_deriv(node) -> bool:
    from sel.evaluator import walk
    import sel.nodes as N
    return any(isinstance(n, N.Deriv) for n in walk(node))


def _where_defs(prog, label):
    """The selection's where-definitions, in source order."""
    node = prog[label].node
    body = node.body
    defs = []
    while hasattr(body, "defs"):           # Let chains
        defs.extend(body.defs)
        body = body.body
    return defs


def inspect(w) -> Description:
    """Choose the picture's subject, keeping every candidate and the why."""
    import numpy as np

    evidence = Evidence(
        label=w.label, kind=w.kind, objective=float(w.objective),
        converged=(None if w.converged is None else bool(w.converged)),
        violation=float(w.violation or 0.0),
        method=str(w.method),
        residuals=list(getattr(w, "residuals", []) or []),
        caveats=list(getattr(w, "caveats", []) or []),
        status=verdict_of(w),
        stands=(None if (st := standing(w)) is None else bool(st)),
    )

    candidates: list[Subject] = []
    fun_unknowns: dict[str, Subject] = {}
    prog = None
    for name, val in w.values.items():
        if callable(val) and hasattr(val, "fn"):      # a solved function (BoundFn)
            doms = _domains(val)
            kind = {1: "fun1", 2: "fun2", 3: "fun3"}.get(len(doms), "funN")
            fast = None
            try:
                fast = w.fn(name, grid=True)   # vmapped: arrays in one call
            except Exception:
                pass
            s = Subject(name, kind, "unknown", domains=doms, fn=fast or val)
            fun_unknowns[name] = s
            candidates.append(s)
            prog = getattr(getattr(val, "ev", None), "prog", prog)
        else:
            v = np.asarray(val)
            if v.ndim == 0:
                # one number is all there is: draw the objective around it
                alone = len(w.values) == 1 and getattr(w, "problem", None) is not None
                candidates.append(Subject(name, "alone" if alone else "scalar",
                                          "unknown", value=float(v)))
            elif v.ndim == 2 and v.shape[1] == 2 and v.shape[0] >= 3:
                # [M, 2]: points in the plane, drawn as the path through
                # them (a tour, a trajectory), not as a 2-column heatmap
                candidates.append(Subject(name, "paths", "unknown", shape=v.shape, value=v))
            elif v.ndim == 3 and v.shape[-1] == 2 and min(v.shape[:2]) >= 2:
                # [K, T, 2] or [T, N, 2]: a fan of plane paths; the spec
                # treats the longer leading axis as time
                candidates.append(Subject(name, "paths", "unknown", shape=v.shape, value=v))
            elif v.ndim > 2:
                # deeper values: no 2D picture; the spec falls back to
                # the evidence text panel
                candidates.append(Subject(name, "deep", "unknown", shape=v.shape, value=v))
            elif v.ndim == 1 or (v.ndim == 2 and 1 in v.shape):
                # a one-column (or one-row) matrix is a sequence, not an
                # image: lqr's [H, 1] control draws as a line over time
                candidates.append(Subject(name, "array", "unknown",
                                          shape=v.shape, value=v.ravel()))
            else:
                candidates.append(Subject(name, "matrix", "unknown", shape=v.shape, value=v))

    # where-helpers built on a function unknown, without derivatives,
    # drawn over that unknown's own domain
    helpers: list[Subject] = []
    if prog is not None and fun_unknowns:
        for d in _where_defs(prog, w.label):
            params = tuple(getattr(d, "params", ()) or ())
            if not params or _has_deriv(d.body):
                continue
            base = next((s for u, s in fun_unknowns.items() if _mentions(d.body, u)), None)
            if base is None or len(params) != len(base.domains):
                continue
            try:
                fn = w.fn(d.name, grid=True)   # vmapped: arrays in one call
            except Exception:
                continue
            helpers.append(Subject(d.name, base.kind, "where", domains=base.domains, fn=fn))
    candidates = helpers + candidates

    drawable = [s for s in candidates if s.plot_kind != "none"]
    if not drawable:
        chosen = candidates[0] if candidates else Subject("(nothing)", "scalar", "unknown")
        why = "nothing drawable in the witness"
    else:
        chosen = drawable[0]
        if chosen.source == "where":
            why = (f"'{chosen.name}' is a where-helper built on the unknown "
                   f"without derivatives -- the quantity the program names")
        elif len(drawable) == 1:
            why = f"'{chosen.name}' is the only drawable value in the witness"
        else:
            why = f"'{chosen.name}' is the selection's first unknown"
    return Description(subject=chosen, evidence=evidence, candidates=candidates, why=why)


def describe(w, subject=None) -> Description:
    """What plot(w) would draw, and why. With a subject name, describe
    that candidate instead of the chosen one."""
    d = inspect(w)
    if subject is None:
        return d
    for s in d.candidates:
        if s.name == subject:
            return Description(subject=s, evidence=d.evidence,
                               candidates=d.candidates, why=f"'{subject}' was asked for")
    names = ", ".join(s.name for s in d.candidates) or "none"
    raise KeyError(f"no subject '{subject}' in this witness; candidates: {names}")
