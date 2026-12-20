"""The views: :landscape, :contour, :spectrum, :resid (and :hist), :cloud.
Tested on the plain data each one is drawn from, and through the REPL."""
import matplotlib

matplotlib.use("Agg")

import numpy as np
import pytest

import sel
import sellab
import selplot

WAVY = "f = @[w: R] (w - 1)^2 + 0.6 * sin(5 * w)\n"


def solve(src, name, **data):
    return sel.Program(src, data=data or None).run(name)


def repl(*lines):
    r = sellab.Repl()
    said = []
    r.say = lambda *a: said.append(" ".join(map(str, a)))
    for ln in lines:
        r.feed(ln)
        r.flush()
    return r, "\n".join(said)


# ------------------------------------------------------------------ landscape

def test_a_better_point_in_view_is_marked_and_said():
    w = solve(WAVY, "f")
    assert w.converged                      # a local minimum, honestly reached
    sp = selplot.landscape_spec(w)
    x = np.linspace(-3, 3, 200001)
    true = ((x - 1) ** 2 + 0.6 * np.sin(5 * x)).min()
    assert true < w.objective - 1
    assert sp.extras["better"][1] == pytest.approx(true, abs=1e-3)
    assert "a lower point is in view" in sp.title
    f = (sp.x - 1) ** 2 + 0.6 * np.sin(5 * sp.x)
    assert np.allclose(sp.y, f, atol=1e-12)
    assert float(w["w"]) in sp.x            # the curve passes through the answer


def test_a_lone_scalar_draws_its_landscape_by_default():
    w = solve("f = @[w: R] (w - 1)^2\n", "f")
    assert selplot.describe(w).subject.plot_kind == "landscape"
    sp = selplot.spec(w)
    assert sp.kind == "landscape" and sp.extras["better"] is None
    assert "nothing lower" in sp.extras["say"]
    assert selplot.draw(sp).axes


def test_forbidden_points_are_shaded_and_never_called_better():
    w = solve("f = @[w: R] (w - 1)^2 st w >= 2\n", "f")
    sp = selplot.landscape_spec(w, window=[(0, 4)])
    assert sp.extras["better"] is None
    off = sp.x < 2 - 1e-3
    assert not sp.extras["allowed"][off].any()
    assert sp.extras["allowed"][sp.x > 2].all()


def test_an_argmax_looks_for_higher():
    w = solve("f = @+[w: R] 0.6 * sin(5 * w) - (w - 1)^2\n", "f")
    sp = selplot.landscape_spec(w, window=[(-2, 4)])
    x = np.linspace(-2, 4, 200001)
    best = (0.6 * np.sin(5 * x) - (x - 1) ** 2).max()
    b = sp.extras["better"]
    if best > w.objective + 1e-3:
        assert b[1] == pytest.approx(best, abs=2e-3)
    else:
        assert b is None
    assert "higher" in sp.extras["say"]


def test_a_slice_follows_the_equality_constraint():
    """On the unit circle, straight lines through the answer leave the
    constraint and dip below it; the slice must not."""
    w = solve("t = @[z: [2]] z[0] st ||z||^2 = 1\nt via lbfgs start z: [-1.0, 0.1]\n", "t")
    sp = selplot.landscape_spec(w, along=["z[0]"], window=[(-3, -0.2)])
    assert np.allclose(sp.y, -1, atol=1e-6) and sp.extras["better"] is None
    sp = selplot.landscape_spec(w, along=["z[1]"])
    assert np.allclose(sp.y, -1 / np.sqrt(1 + sp.x ** 2), atol=1e-6)


def test_many_unknowns_use_the_softest_directions():
    w = solve("f = @[z: [4]] z[0]^2 + 3 z[1]^2 + 5 z[2]^2 + 9 z[3]^2\n", "f")
    sp = selplot.landscape_spec(w)
    assert "curvature 2)" in sp.xlabel and "curvature 6)" in sp.ylabel
    X, Y = np.meshgrid(sp.x, sp.y)
    assert np.allclose(sp.z, X ** 2 + 3 * Y ** 2, atol=1e-10)
    with pytest.raises(ValueError, match="no coordinate 'q'.*z\\[0\\]"):
        selplot.landscape_spec(w, along=["q"])


def test_the_flat_tail_probes_are_drawn():
    w = solve("f = @[x: R] 1.0 + 1e-5 / (1.0 + x^2)\nf via newton start x: 30.0\n", "f")
    assert "unlocalized" in w.caveats
    sp = selplot.landscape_spec(w)
    at, f = sp.extras["probes"]
    assert at[-1] == pytest.approx(10 * float(w["x"])) and (np.diff(f) <= 0).all()
    assert sp.x.max() >= at[-1]


# -------------------------------------------------------------------- contour

def test_contour_values_and_gradient_arrows():
    p = sel.Program("f(x, y) = x^2 + 3 * x * y\n")
    sp = selplot.contour_spec(p, "f(x, y)", {"x": (-1, 1), "y": (0, 2)}, True)
    X, Y = np.meshgrid(sp.x, sp.y)
    assert np.allclose(sp.z, X ** 2 + 3 * X * Y)
    gx, gy, u, v = sp.extras["arrows"]
    GX, GY = np.meshgrid(gx, gy)
    assert np.allclose(u, 2 * GX + 3 * GY) and np.allclose(v, 3 * GX)
    given = selplot.contour_spec(p, "f(x, y)", {"x": (-1, 1), "y": (0, 2)}, "[y, x]")
    assert np.allclose(given.extras["arrows"][2], GY)
    with pytest.raises(ValueError, match="two components"):
        selplot.contour_spec(p, "x", {"x": (0, 1), "y": (0, 1)}, "x + y")


def test_contour_reaches_where_helpers_and_borrows_the_evidence():
    r, said = repl(
        "e = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] (u(x, y) - x * y)^2",
        "  where u(x, y) = v(x, y) + 1", "", "e via newton disc v: cheb(4, 4)", "e",
        ":contour u(x, y) ; x=0..1, y=0..1 arrows")
    assert "u(x, y): from" in said and "to 1 at (1, 1)" in said
    assert "argmin e" in r.last_fig.get_suptitle()
    r.feed(":contour x - y ; x=0..1, y=0..1")
    assert "argmin" not in r.last_fig.get_suptitle()    # no borrowed verdict


def test_an_older_sel_is_told_apart_and_scalars_fall_back_to_text():
    w = solve("f = @[w: R] (w - 1)^2\n", "f")
    w.problem = None                        # what selection-calculus 1.1.0 returns
    assert selplot.spec(w).kind == "text"
    with pytest.raises(ValueError, match="1.1.0 and older"):
        selplot.landscape_spec(w)


# ------------------------------------------------------------------- spectrum

def test_spectrum_of_a_matrix():
    A = np.array([[2.0, 1], [1, -2]])
    sp = selplot.spectrum_spec(A, "A")
    assert np.allclose(sp.y, np.linalg.eigvalsh(A)) and sp.extras["negative"] == 1
    B = np.arange(6.0).reshape(2, 3)
    sp = selplot.spectrum_spec(B, "B")
    assert sp.extras["what"] == "singular values"
    assert np.allclose(sp.y[::-1], np.linalg.svd(B, compute_uv=False))
    sp = selplot.spectrum_spec(np.diag([1.0, 3, 3, 7]), "D")
    assert sp.extras["degenerate"] == [(1, 2)] and "2 equal at 3" in sp.extras["say"]
    assert "singular to rounding" in selplot.spectrum_spec(np.ones((3, 3)), "J").extras["say"]
    with pytest.raises(ValueError, match="rank 1"):
        selplot.spectrum_spec(np.ones(3), "v")


def test_spectrum_of_a_saddle_says_saddle():
    w = solve("e = @[x: [3]] x[0]^2 - x[1]^2 + 4 x[2]^2\n", "e")
    sp = selplot.spectrum_spec(w)
    assert np.allclose(sp.y, [-2, 2, 8])
    assert "1 negative: a saddle" in sp.title and "NOT CONVERGED" in sp.warn


def test_spectrum_of_an_eigen_solve_is_its_ladder():
    w = solve("e = @[u: R -> R] int[x: 0..1] ('[x] f(x))^2 st int[x: 0..1] f(x)^2 = 1\n"
              "  where f(x) = x (1 - x) u(x)\ne via eigen disc u: cheb(16) quad 40\n", "e")
    sp = selplot.spectrum_spec(w)
    assert len(sp.y) == 12
    assert np.allclose(sp.y[:4], np.pi ** 2 * np.arange(1, 5) ** 2, rtol=1e-8)


# ---------------------------------------------------------------------- resid

def test_residuals_outliers_and_bias():
    rng = np.random.default_rng(1)
    t = np.linspace(0, 1, 60)
    y = 2 * t + 0.01 * rng.normal(size=60)
    y[17] += 1.0
    w = solve("fit = @[a: R] sum((y - a * t)^2)\n", "fit", t=t, y=y)
    sp = selplot.resid_spec(w)
    assert np.allclose(sp.y, y - float(w["a"]) * t)
    assert 17 in sp.extras["outliers"]
    const = selplot.resid_spec(solve("fit = @[a: R] sum((y - a * t)^2)\n", "fit",
                                     t=t, y=2 * t + 1))
    assert "mean is off zero" in const.extras["say"]


def test_constraints_alone_show_their_slack():
    w = solve("e = @[x: [2]] x[0] + x[1]^2 st x[0] >= 1, x[1] <= 5\n", "e")
    sp = selplot.resid_spec(w)
    assert sp.y is None and sp.extras["say"] == "1 of 2 inequalities tight"
    assert np.allclose(np.sort(sp.extras["constraints"]["ineq"]), [-5, 0], atol=1e-5)
    with pytest.raises(ValueError, match="no squared difference"):
        selplot.resid_spec(solve("e = @[x: R] exp(x) - x\n", "e"))


# ---------------------------------------------------------------------- cloud

BOX = "int[x: -3..3, y: -3..3, z: -3..3]"
TRAP = f"""
s = @[us: (R, R, R) -> R] {BOX} (0.5 (('[x] us(x, y, z))^2 + ('[y] us(x, y, z))^2 + ('[z] us(x, y, z))^2) + 0.5 (x^2 + y^2 + 4 z^2) us(x, y, z)^2) st {BOX} us(x, y, z)^2 = 1
s via eigen disc us: cheb(10, 10, 12) quad 16
"""


def test_a_cloud_is_drawn_from_the_square():
    w = solve(TRAP, "s")
    assert w.converged
    q, = selplot.cloud_spec(w).extras["panels"]
    # |u|^2 is a Gaussian, variance 1/2 along x and y and 1/4 along z
    assert np.allclose(q["at"].var(axis=0), [0.5, 0.5, 0.25], rtol=0.05)
    assert np.abs(q["at"].mean(axis=0)).max() < 0.03
    assert q["positive"].mean() > 0.999         # whichever sign eigen returned


def test_a_cloud_does_not_depend_on_the_sign_of_the_answer():
    from selplot._views import _upright
    t = np.linspace(-3, 3, 31)
    X, Y, Z = np.meshgrid(t, t, t, indexing="ij")
    for shape in (1.0, Z, X * Y):
        f = shape * np.exp(-(X**2 + Y**2 + Z**2) / 2)
        for g in (f, -f):
            assert np.array_equal(_upright(g, X, Y, Z), f)


def test_cloud_command_draws_a_panel_each_and_says_why_not():
    r, said = repl(*TRAP.strip().splitlines(), ":cloud s, s")
    assert "us, us: 16000 points each" in said
    assert len(r.last_fig.axes) == 2
    r, said = repl(WAVY.strip(), "f", ":cloud")
    assert "cannot draw that" in said and "no function of three variables" in said


# ----------------------------------------------------------------------- REPL

def test_every_command_draws_and_bad_ones_say_why():
    setup = ["g = @[p: [2]] (1 - p[0])^2 + (p[1] - p[0]^2)^2 st p[0] + p[1] <= 1", "g"]
    for cmd in (":landscape", ":landscape g along p[1] ; -1..1", ":spectrum g",
                ":resid g", ":hist [1, 2, 3, 40]", ":spectrum [[2, 1], [1, 2]]"):
        r, _ = repl(*setup)
        old = r.last_fig
        r.feed(cmd)
        assert r.last_fig is not old, cmd
    for cmd, why in ((":landscape h", "not a selection"), (":landscape g ; 1..0, 0..1", "empty"),
                     (":landscape g ; 0..1", "2 axes but 1 ranges"),
                     (":contour x ; x=0..1", "two variables"), (":contour x", "usage"),
                     (":hist", "usage")):
        r, _ = repl(*setup)
        _ = r.last_fig
        said = []
        r.say = lambda *a: said.append(" ".join(map(str, a)))
        r.feed(cmd)
        assert "cannot draw that" in said[0] and why in said[0], (cmd, said)
    r, said = repl(":landscape")
    assert "nothing solved yet" in said


def test_matrix_coordinates_parse():
    r, said = repl("g = @[W: [2, 2]] ||W - 1||^2", "g", ":landscape g along W[0,1], W[1, 0]")
    ax = r.last_fig.axes[0]
    assert (ax.get_xlabel(), ax.get_ylabel()) == ("W[0, 1]", "W[1, 0]")
