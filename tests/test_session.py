"""The session rules, on live solves: redefining replaces in place,
witnesses cache until a change, solves happen on reference."""
import numpy as np
import pytest

sel = pytest.importorskip("sel")

from sellab import Session  # noqa: E402
from sellab._session import stmt_key  # noqa: E402


def test_stmt_keys():
    assert stmt_key("h0 = @[u: R -> R] ...") == ("def", "h0")
    assert stmt_key("h0 via newton disc u: cheb(8)") == ("via", "h0")
    assert stmt_key("g(x) = x^2") == ("def", "g")


def test_redefine_replaces_in_place():
    s = Session()
    s.define("a = 2")
    s.define("b = a + 1")
    assert float(np.asarray(s.eval("b"))) == 3.0
    s.define("a = 10")                 # replaces, keeps position before b
    assert float(np.asarray(s.eval("b"))) == 11.0
    assert [k for k in s.order] == [("def", "a"), ("def", "b")]


def test_solve_on_reference_and_cache():
    s = Session()
    s.define("fit = @[v: R -> R] int[x: 0..1] (v(x) - x)^2")
    s.define("fit via newton disc v: cheb(8)")
    w1 = s.run("fit")
    assert w1.converged
    assert s.run("fit") is w1          # cached
    s.define("fit = @[v: R -> R] int[x: 0..1] (v(x) - x^2)^2")
    w2 = s.run("fit")                  # invalidated by the redefinition
    assert w2 is not w1
    assert abs(float(w2["v"](0.5)) - 0.25) < 1e-6


def test_try_define_rolls_back_on_parse_error():
    s = Session()
    s.define("a = 2")
    with pytest.raises(Exception):
        s.try_define("bad = @[v: R -> R")    # does not parse
    assert ("def", "bad") not in s.blocks
    assert float(np.asarray(s.eval("a"))) == 2.0


def test_load_splits_blocks(tmp_path):
    f = tmp_path / "p.sel"
    f.write_text("""-- comment
g(x) = x + 1

fit = @[v: R -> R]
  int[x: 0..1] (v(x) - g(x))^2
fit via newton disc v: cheb(8)
""")
    s = Session()
    keys = s.load(f)
    assert keys == [("def", "g"), ("def", "fit"), ("via", "fit")]
    w = s.run("fit")
    assert w.converged and abs(float(w["v"](0.0)) - 1.0) < 1e-5


def test_new_definition_keeps_witnesses_and_sees_them():
    # the vortex flow: solve, then define a profile over the published
    # unknown -- the solve must survive and the new name must see it
    s = Session()
    s.define("fit = @[v: R -> R] int[x: 0..1] (v(x) - x)^2")
    s.define("fit via newton disc v: cheb(8)")
    w = s.run("fit")
    s.define("g(r) = r + v(r)")            # new name: nothing re-solves
    assert s.run("fit") is w
    assert abs(float(np.asarray(s.eval("g(0.5)"))) - 1.0) < 1e-5


def test_redefining_a_dependency_drops_only_dependents():
    s = Session()
    s.define("a = 1")
    s.define("f1 = @[v: R -> R] int[x: 0..1] (v(x) - a)^2")
    s.define("f1 via newton disc v: cheb(6)")
    s.define("f2 = @[u: R -> R] int[x: 0..1] (u(x) - x)^2")
    s.define("f2 via newton disc u: cheb(6)")
    w1, w2 = s.run("f1"), s.run("f2")
    s.define("a = 3")                      # f1 depends on a; f2 does not
    assert s.run("f2") is w2
    w1b = s.run("f1")
    assert w1b is not w1
    assert abs(float(w1b["v"](0.5)) - 3.0) < 1e-5


def test_new_selection_chains_on_a_published_solve():
    # the schrodinger REPL flow: solve the ground state, then TYPE the
    # excited state -- its constraint must see the published u0 without
    # re-solving anything
    s = Session()
    s.define("h0 = @[u0: R -> R] int[x: 0..1] (u0(x) - x)^2")
    s.define("h0 via newton disc u0: cheb(8)")
    w0 = s.run("h0")
    s.define("h1 = @[u1: R -> R] int[x: 0..1] (u1(x) - 1)^2"
             " st int[x: 0..1] u1(x) u0(x) = 0")
    s.define("h1 via newton disc u1: cheb(8)")
    assert s.run("h0") is w0               # untouched by the additions
    w1 = s.run("h1")
    assert w1.converged and float(w1.violation) < 1e-6


def test_expression_start_escapes_a_saddle():
    # psi = 0 is a stationary point: cold solve stalls there, an
    # expression :start (projected onto the unknown's own cheb basis,
    # domain and degrees read from the program) escapes it
    s = Session()
    s.define("e0 = @[p: R -> R]"
             " int[x: -4..4] (0.5 * ('[x] p(x))^2 + 0.5 * x^2 * p(x)^2)"
             " st int[x: -4..4] p(x)^2 = 1")
    s.define("e0 via newton disc p: cheb(24)")
    s.set_start("p", "exp(-x^2 / 2)")
    w = s.run("e0")
    assert w.converged
    assert abs(float(w.objective) - 0.5) < 1e-6      # ground state energy


def test_scalar_data():
    s = Session()
    s.set_data("k", 2.5)
    s.define("y = k * 2")
    assert abs(float(np.asarray(s.eval("y"))) - 5.0) < 1e-12


def test_two_selections_binding_the_same_unknown_name_do_not_chase_each_other():
    # plain/schmitt both bind h; the prerequisite chain used to recurse
    # until the interpreter gave up (12 of the sel gallery's examples)
    s = Session()
    s.define("a = @[x: R] (x - 1.0)^2")
    s.define("a via lbfgs")
    s.define("b = @[x: R] (x - 2.0)^2")
    s.define("b via lbfgs")
    wa = s.run("a")
    wb = s.run("b")
    assert wa.converged and abs(float(wa.values["x"]) - 1.0) < 1e-6
    assert wb.converged and abs(float(wb.values["x"]) - 2.0) < 1e-6


def test_warm_represses_continue_a_budgeted_solve():
    # an adam-style witness reports converged None (budget spent, no
    # verdict); with warm on, asking again must continue from the last
    # iterate rather than serve the cache (the stories training ladder)
    s = Session()
    s.define("f = @[x: R] (x - 3.0)^2")
    s.define("f via adam(0.5, 3)")
    s.warm = True
    w1 = s.run("f")
    assert w1.converged is not True
    x1 = float(w1.values["x"])
    w2 = s.run("f")
    assert w2 is not w1
    assert abs(float(w2.values["x"]) - 3.0) < abs(x1 - 3.0)


def test_the_compilation_cache_is_on_by_default():
    # profiling showed 7-8 s of every re-solve was XLA recompiling
    # already-compiled programs; the persistent cache is sellab policy
    import subprocess
    import sys
    out = subprocess.run(
        [sys.executable, "-c",
         "import os; os.environ.pop('JAX_COMPILATION_CACHE_DIR', None); "
         "import sellab; print(os.environ['JAX_COMPILATION_CACHE_DIR'])"],
        capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    assert "xla" in out.stdout


def test_define_splits_a_pasted_def_and_via_pair():
    # field report (17 Dec 2026): one define() call holding both the
    # selection and its via line left set_start unable to find the via
    # line, so a function start was evaluated as a scalar and refused
    # by shape. define() now splits top-level statements.
    s = Session()
    s.define("""ac = @[u: R -> R] int[x: 0..1] (u(x)^2 - u(x))
ac via lbfgs disc u: cheb(8) quad 16""")
    s.set_start("u", "0.5")
    w = s.run("ac")
    assert w.converged
    assert abs(float(w.objective) - (-0.25)) < 1e-8


def test_define_does_not_split_inside_brackets_or_where():
    s = Session()
    s.define("""A = [[1.0, 2.0],
[3.0, 4.0]]""")
    assert float(s.eval("A[1, 0]")) == 3.0
    s2 = Session()
    s2.define("""route = @[h: R -> R]
  int[x: 0.0..1.0] (h(x)^2 + (h(x) - 1.0)^2)
  where y(x) = x * h(x)""")
    s2.define("route via lbfgs disc h: cheb(6) quad 12")
    assert s2.run("route").converged


def test_define_tolerates_a_pasted_files_comment_lines():
    """A gallery fence starts with its header comment; the paste still
    defines, and a comment-only paste says so instead of crashing."""
    s = Session()
    key = s.define("-- the whole file, header and all\n"
                   "a = 2.0\n"
                   "fit = @[x] (x - a)^2   -- trailing comment\n"
                   "fit via newton")
    assert key == ("via", "fit")
    assert s.run("fit").converged
    with pytest.raises(ValueError, match="only comments"):
        s.define("-- nothing but commentary")


def test_a_shape_declaration_never_folds_over_a_definition():
    """circuit's bridge.sel carried driver-era declarations (gr : [mr])
    below its in-file defaults (gr = [...]); keying both as ('def', 'gr')
    made the declaration replace the data, so the paste lost names that
    sel.Program(src) kept. Equivalent programs must agree."""
    s = Session()
    s.define("gr = [0.01, 0.001]")
    s.define("gr : [2]")
    s.define("cost = @[v: [2]] sum(gr * (v - 1)^2)\ncost via newton")
    w = s.run("cost")
    assert w.converged, w.note


def test_a_start_reads_its_domain_through_a_helper():
    # the blow-up shape: the selection's body is one helper call, and the
    # integral (with the domain) lives inside the helper -- :start used to
    # fail with "no integral to read a domain from" and leave no start set
    s = Session()
    for b in ["L = 3.0", "A = 1.2",
              "res(v, lam) = int[y: 0.0..L] (('[y] '[y] F(y)) - lam * F(y))^2\n"
              "  where F(y) = (1.0 - (y / L)^2) * (A + y^2 * v(y))",
              "lam0 = 2.0",
              "d0 = @[v: R -> R] res(v, lam0)",
              "d0 via newton disc v: cheb(10) quad 16"]:
        s.define(b)
    c = s.set_start("v", "0.1 * y")
    assert getattr(c, "shape", None) == (10,)   # projected on [0, L] cheb(10)


def test_statement_splitting_survives_a_double_dash_in_a_string():
    # sellab review (17 Dec 2026): the splitter cut lines at "--" even
    # inside string literals, truncating csv("my--file.csv")
    from sellab._session import _split_statements
    chunks = _split_statements('a = 1.0\nf(x) = x + len("my--file.csv")\nb = 2.0')
    assert len(chunks) == 3
    assert 'csv")' in chunks[1]


def test_run_takes_a_start_and_reaches_the_seeded_minimum():
    import numpy as np
    s = Session()
    s.define("fit = @[x: R] (x^2 - 1)^2")
    s.define("fit via lbfgs start x: -0.9")
    w = s.run("fit")
    assert float(np.asarray(w["x"])) < 0           # the via start wins
    w2 = s.run("fit", start={"x": np.array(0.9)})
    assert float(np.asarray(w2["x"])) > 0          # the caller's start wins
    # and the explicit start went THROUGH the session: the new witness
    # is the cached one now
    assert s.run("fit") is w2


def test_follow_warm_chains_and_collects_every_verdict():
    import numpy as np
    s = Session()
    s.define("a = 0.0")
    s.define("fit = @[x: R] (x - a)^2")
    s.define("fit via newton start x: 3.0")
    r = s.follow("fit", "a", [0.0, 0.5, 1.0, 1.5, 2.0])
    assert len(r.witnesses) == 5
    assert all(c is True for c in r.converged)
    assert max(r.objectives) < 1e-12
    # the session sits at the LAST value, solved
    assert abs(float(np.asarray(s.eval("x"))) - 2.0) < 1e-6
    xs = [float(np.asarray(w["x"])) for w in r.witnesses]
    assert np.allclose(xs, [0.0, 0.5, 1.0, 1.5, 2.0], atol=1e-6)


def test_follow_refuses_a_name_that_is_not_defined_or_data():
    s = Session()
    s.define("fit = @[x: R] x^2")
    s.define("fit via newton")
    try:
        s.follow("fit", "nosuch", [1.0])
    except ValueError as e:
        assert "defined constant or data symbol" in str(e)
    else:
        raise AssertionError("follow accepted an unknown symbol")


def test_a_failed_start_is_said_at_the_next_solve():
    s = Session()
    s.define("fit = @[x: R] (x - 2)^2")
    s.define("fit via newton")
    try:
        s.set_start("x", "nonsense_name + 1")
    except Exception:
        pass
    else:
        raise AssertionError("the bogus start should have raised")
    s.run("fit")
    assert any("DEFAULT start" in n for n in s.notes), s.notes


def test_sample_evaluates_an_expression_on_a_grid():
    import numpy as np
    s = Session()
    s.define("a = 1.0")
    s.define("f(x) = (x - a)^2")
    ys = s.sample("f(x)", x=np.linspace(-1.0, 1.0, 5))
    assert ys.shape == (5,)
    assert np.allclose(ys, [4.0, 2.25, 1.0, 0.25, 0.0])
    Z = s.sample("x * y", x=np.linspace(0, 1, 3), y=np.linspace(0, 2, 4))
    assert Z.shape == (3, 4)
    assert abs(Z[2, 3] - 2.0) < 1e-12


def test_sample_solves_what_the_expression_reads():
    import numpy as np
    s = Session()
    s.define("fit = @[x: R] (x - 2)^2")
    s.define("fit via newton")
    ys = s.sample("x * t", t=np.array([0.0, 1.0, 2.0]))
    assert np.allclose(ys, [0.0, 2.0, 4.0], atol=1e-6)


def test_solves_and_data_join_the_artifact_collection():
    import numpy as np
    s = Session()
    s.define("fit = @[x: R] (x - 2)^2")
    s.define("fit via newton")
    s.run("fit")
    assert "fit.x" in s.artifacts
    a = s.artifacts["fit.x"]
    assert a.value.ndim == 0 and abs(float(a.value) - 2.0) < 1e-6
    assert a.origin == "solve fit"
    s.set_data("cube", np.zeros((3, 4, 5)))
    assert "data.cube" in s.artifacts
    assert s.artifacts["data.cube"].value.shape == (3, 4, 5)
    # a scalar data bind joins the walk too: it prints when stepped to
    # (the artifacts review found the README promised this and the
    # collection didn't deliver)
    s.set_data("omega", 0.5)
    assert "data.omega" in s.artifacts
    assert s.artifacts["data.omega"].value.ndim == 0


def test_a_function_artifact_samples_itself_on_its_own_domain():
    import numpy as np
    s = Session()
    s.define("u0(t) = 1.0 + 0.0 * t")
    s.define("fit = @[u: R -> R] int[t: 0.0..2.0] (u(t) - t)^2")
    s.define("fit via newton disc u: cheb(8) start u: u0")
    s.run("fit")
    a = s.artifacts["fit.u"]
    v = a.value
    assert v.shape == (601,)                       # sampled, not coefficients
    assert a.axes == [("x0", 0.0, 2.0)]            # the function's own domain
    assert abs(v[-1] - 2.0) < 1e-4                 # u(2) = 2
