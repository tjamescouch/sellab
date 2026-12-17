"""Repros from the first live-fire review: stale answers, lost
publications, overwritten definitions, session-ending errors, and the
converged=None mislabel. Every test here failed when filed."""
import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sel = pytest.importorskip("sel")

import selplot  # noqa: E402
from sellab import Repl, Session  # noqa: E402


def test_chained_solve_invalidates_through_published_unknowns():
    # h1 depends on h0 only through u0, the unknown h0 publishes;
    # redefining h0 must re-solve h1
    s = Session()
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - 2)^2")
    s.define("h0 via newton disc u0: cheb(6)")
    s.define("h1 = @[a: R] (a - u0(0.5))^2")
    s.define("h1 via newton")
    s.run("h0")
    assert abs(float(s.run("h1").values["a"]) - 2.0) < 1e-6
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - 5)^2")
    s.run("h0")
    assert abs(float(s.run("h1").values["a"]) - 5.0) < 1e-6


def test_via_added_after_solving_takes_effect():
    s = Session()
    s.define("fit = @[a: R] (a - 3)^2")
    s.define("fit via newton")
    assert s.run("fit").method.startswith("newton")
    s.define("fit via adam(0.1, 400)")
    assert "adam" in s.run("fit").method


def test_first_via_line_after_a_default_solve_takes_effect():
    # the reviewer's exact shape: no via at all, solve, then add one
    s = Session()
    s.define("fit = @[a: R] (a - 3)^2")
    s.run("fit")
    s.define("fit via adam(0.1, 400)")
    assert "adam" in s.run("fit").method


def test_publications_survive_an_unrelated_edit():
    # solving h0 publishes u0; defining or changing something unrelated
    # must not make u0 unknown
    s = Session()
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - 2)^2")
    s.define("h0 via newton disc u0: cheb(6)")
    s.run("h0")
    s.define("z = 9")
    s.define("z = 10")                   # replacement forces a rebuild
    assert abs(float(np.asarray(s.eval("u0(0.5)"))) - 2.0) < 1e-6
    assert len(s._witnesses) == 1        # no re-solve was needed


def test_editing_a_dependency_resolves_fresh_not_unknown():
    # changing k invalidates h0's witness; evaluating u0 must re-solve,
    # not raise "unknown name" and not return the stale 2.0
    s = Session()
    s.define("k = 2.0")
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - k)^2")
    s.define("h0 via newton disc u0: cheb(6)")
    s.run("h0")
    s.define("k = 5.0")
    assert abs(float(np.asarray(s.eval("u0(0.5)"))) - 5.0) < 1e-6


def test_recurrence_base_case_does_not_overwrite_the_recurrence():
    s = Session()
    s.define("V0 = 10")
    s.define("V[k: 0..3] = V[k-1] + 1")
    s.define("V[0] = V0")
    assert len([k for k in s.order if k[0] == "def"]) >= 3
    assert abs(float(np.asarray(s.eval("V[3]"))) - 13.0) < 1e-9


def test_where_line_attaches_to_the_definition_above():
    s = Session()
    s.define("fit = @[v: R -> R] int[x: 0..1] (u(x) - 1)^2")
    s.define("where u(x) = v(x) + x")
    s.define("fit via newton disc v: cheb(6)")
    assert "where" in s.blocks[("def", "fit")]
    assert ("def", "where") not in s.blocks
    w = s.run("fit")
    assert abs(float(w.fn("u")(0.25)) - 1.0) < 1e-5


def test_two_selections_keep_their_own_where_lines():
    s = Session()
    s.define("f1 = @[v: R -> R] int[x: 0..1] (g(x) - 1)^2")
    s.define("where g(x) = v(x) + 1")
    s.define("f1 via newton disc v: cheb(6)")
    s.define("f2 = @[q: R -> R] int[x: 0..1] (h(x) - 2)^2")
    s.define("where h(x) = q(x) - 1")
    s.define("f2 via newton disc q: cheb(6)")
    assert "g(x)" in s.blocks[("def", "f1")]
    assert "h(x)" in s.blocks[("def", "f2")]
    assert abs(float(s.run("f1").fn("g")(0.5)) - 1.0) < 1e-5
    assert abs(float(s.run("f2").fn("h")(0.5)) - 2.0) < 1e-5


def test_errors_do_not_end_the_session(capsys):
    r = Repl()
    r.feed(":load /no/such/file.sel")             # must not raise
    r.feed("bad = @[a: R] (a - y_missing)^2")
    r.feed("bad via newton")
    r.feed("bad")                                 # solve error: printed, not fatal
    out = capsys.readouterr().out
    assert "error" in out.lower() or "unknown" in out.lower()
    r.feed("ok = 1 + 1")
    r.feed("")                                    # flush the buffered def
    assert float(np.asarray(r.s.eval("ok"))) == 2.0


def test_typo_on_redefine_keeps_cached_solves():
    s = Session()
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - 2)^2")
    s.define("h0 via newton disc u0: cheb(6)")
    s.run("h0")
    with pytest.raises(Exception):
        s.try_define("oops = @[a: R (a-")
    assert len(s._witnesses) == 1


def test_converged_none_is_a_budget_verdict_not_a_failure():
    s = Session()
    s.define("hello = @[a: R] (a - 1)^2")
    s.define("hello via adam(0.2, 300)")
    w = s.run("hello")
    assert w.converged is None               # the premise: adam gives no verdict
    d = selplot.describe(w)
    assert "NOT CONVERGED" not in d.evidence.line()
    assert "verdict" in d.evidence.line()
    sp = selplot.spec(w)
    assert "not a solution" not in (sp.warn or "")


def test_undrawable_subject_falls_back_to_text_not_a_crash():
    # a function of three variables has no line or heatmap; plotting must
    # produce the evidence text panel, not raise
    s = Session()
    s.define("tri = @[u: (R, R, R) -> R]"
             " int[x: 0..1, y: 0..1, z: 0..1] (u(x, y, z) - 1)^2")
    s.define("tri via newton disc u: cheb(4, 4, 4)")
    w = s.run("tri")
    fig = selplot.plot(w, show=False)
    assert fig is not None


def test_deep_arrays_fall_back_to_text_not_a_heatmap():
    # a 3D array (a swarm of trajectories) has no heatmap; plotting must
    # show the evidence panel instead of crashing matplotlib
    s = Session()
    s.define("sw = @[p: R[2, 3, 4]] sum[i: 0..1, j: 0..2, k: 0..3] (p[i, j, k] - 1)^2")
    s.define("sw via newton")
    w = s.run("sw")
    sp = selplot.spec(w)
    assert sp.kind == "text"
    fig = selplot.plot(w, show=False)
    assert fig is not None


def test_solving_downstream_reruns_invalidated_prerequisites():
    """Live-fire report: p1 constrains against p0's published u0; after a
    data-level redefinition invalidates both, typing p1 must re-solve p0
    first instead of 'u0 is not a function'."""
    s = Session()
    s.define("k = 1.0")
    s.define("p0 = @[a: R] (a - k)^2")
    s.define("p0 via newton")
    s.define("p1 = @[b: R] (b - a)^2 + (b - 2)^2")
    s.define("p1 via newton")
    s.run("p0")
    s.run("p1")
    s.define("k = 3.0")                 # invalidates p0 (publishes a) and p1
    w = s.run("p1")                     # must re-solve p0 under k=3 first
    b = float(s.eval("b"))
    assert w.converged
    assert abs(b - 2.5) < 1e-6          # midpoint of a=3 and 2
