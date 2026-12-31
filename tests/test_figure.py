""":panel, :add and :figure: each layer is checked as plain data against the
thing it claims to show, before anything is drawn."""
import pathlib

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pytest

import sellab
from selplot._figure import crossings


def repl(*lines):
    r = sellab.Repl()
    said = []
    r.say = lambda *a: said.append(" ".join(map(str, a)))
    for ln in lines:
        r.feed(ln)
        r.flush()
    return r, said


def layers(r, panel=-1):
    return r._build.panels[panel].layers


def test_log_spaced_curve_needs_positive_endpoints():
    r, said = repl(":panel t ; x ; y", ":add curve exp(x) ; x=-1..1 ; log")
    assert any("positive endpoints" in ln for ln in said)
    assert r._build is None or not r._build.panels[0].layers


def test_a_curve_samples_its_expression_and_keeps_a_label_with_commas():
    r, _ = repl("f(x) = x^2", ":panel t ; x ; y ; ylim=0..5",
                ":add curve f(x) ; x=-1..2, n=31 ; dashed, as near, then far")
    la, = layers(r)
    assert la.label == "near, then far" and la.opts["dashed"]
    assert len(la.x) == 31
    assert np.allclose(la.y, la.x ** 2)
    assert r._build.panels[0].opts["ylim"] == (0, 5)


def test_two_selections_sharing_an_unknown_each_draw_their_own_answer():
    r, _ = repl("a = @[u: [2]] sum((u - 1)^2)", "b = @[u: [2]] sum((u - 5)^2)", ":panel p",
                "a", ":add bars u", "b", ":add bars u", "a", ":add bars u",
                ":add curve u[0] + 0 t ; t=0..1")
    got = [np.asarray(la.y).ravel()[0] for la in layers(r)]
    assert got == pytest.approx([1, 5, 1, 1], abs=1e-5)
    assert r._matrix("u")[0] == pytest.approx(1, abs=1e-5)


def test_crossings_lie_on_the_surface():
    ax = [np.linspace(-1.5, 1.5, 25)] * 3
    x, y, z = np.meshgrid(*ax, indexing="ij")
    p = crossings(x ** 2 + y ** 2 + z ** 2 - 1, ax)
    assert len(p) > 500
    assert np.allclose(np.linalg.norm(p, axis=1), 1, atol=5e-3)


def test_follow_draws_the_answer_at_each_value():
    r, _ = repl("c = 1", "fit = @[w: R] (w - c)^2", ":panel p",
                ":add follow fit c=0..4 (5) plot 2 w")
    curve, dots = layers(r)
    assert np.allclose(curve.x, np.arange(5))
    assert np.allclose(np.ravel(curve.y), 2 * np.arange(5), atol=1e-5)


def test_a_figure_names_its_solves_and_draws_every_panel():
    r, said = repl("f = @[w: R] (w - 1)^2", "f", ":panel one", ":add curve w x ; x=0..1",
                   ":panel two ; ; ; bare", "g[i: 0..3, j: 0..4] = i + j", ":add image g", ":figure")
    assert r.last_error is None
    assert "converged" in said[-1]
    assert {a.get_title() for a in r.last_fig.axes} >= {"one", "two"}
    assert r._build is None                   # the next :panel starts afresh


def test_an_equal_panel_draws_a_circle_round_and_help_says_how():
    """`equal` was there and nothing said so: a circle drew as an ellipse
    (field notes, 2026-12-22)."""
    r, _ = repl(":panel circle ; x ; y ; equal", ":add path cos(t), sin(t) ; t=0..6.2832",
                ":figure")
    ax = r.last_fig.axes[0]
    assert ax.get_aspect() == 1.0
    r.last_fig.canvas.draw()
    box = ax.get_window_extent()
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    assert abs(box.width / (x1 - x0) - box.height / (y1 - y0)) < 1e-6   # pixels per unit
    r, _ = repl(":panel circle ; x ; y", ":add path cos(t), sin(t) ; t=0..6.2832", ":figure")
    assert r.last_fig.axes[0].get_aspect() == "auto"
    from sellab._repl import HELP
    from sellab._figure import FLAGS, NUMBERS, RANGES
    for word in ("equal", "xlim=", "ylim=", "logx", "logy", "down", "bare", "zoom="):
        assert word in HELP, word
        assert word.rstrip("=") in FLAGS | NUMBERS | RANGES, word


@pytest.mark.parametrize("fit", [
    "D = data(X, Y)\nfit = @[w: R, b: R] E[(x, y) ~ D] (w * x + b - y)^2",
    "fit = @[w: R, b: R] E[(x, y) ~ data(X, Y)] (w * x + b - y)^2",
    "fit = @[w: R, b: R] +[i] (w * X[i] + b - Y[i])^2",
    "fit = @[w: R, b: R] mean((w * X + b - Y)^2)",
])
def test_the_readme_spellings_of_a_fit_to_data_all_find_the_line(fit):
    rng = np.random.default_rng(0)
    X = rng.uniform(-1, 1, 50)
    s = sellab.Session(data={"X": X, "Y": 2.0 * X + 0.5})
    for block in fit.split("\n"):
        s.define(block)
    s.define("fit via lbfgs")
    w = s.run("fit")
    assert abs(float(w.values["w"]) - 2.0) < 1e-4 and abs(float(w.values["b"]) - 0.5) < 1e-4
    readme = (pathlib.Path(__file__).parent.parent / "README.md").read_text()
    for line in fit.split("\n"):
        assert line in readme, line


def test_an_unconverged_solve_is_said_on_the_figure():
    r, said = repl("f = @[w: [2]] 100 (w[1] - w[0]^2)^2 + (1 - w[0])^2",
                   "f via lbfgs(2)", "f", ":panel p", ":add bars w", ":figure")
    assert r.last_witness.converged is False
    assert any("NOT CONVERGED" in s for s in said[-2:])


@pytest.mark.parametrize("line, why", [
    (":add curve x ; x=0..1 ; wobbly", "unknown option 'wobbly'"),
    (":add pie x ; x=0..1", "a layer is one of: curve"),
    (":add stream x ; x=0..1, y=0..1", "two components"),
])
def test_a_layer_that_cannot_be_drawn_says_why(line, why):
    r, said = repl(":panel p", line)
    assert why in said[-1]
    assert not layers(r)


def test_figure_with_no_layers_says_so():
    _, said = repl(":figure")
    assert "nothing to draw yet" in said[-1]


def test_data_binds_a_solved_tensor_under_a_plain_name():
    r, _ = repl("f = @[w: [2]] sum((w - 3)^2)", "f", ":data mine=f.w")
    assert np.allclose(np.asarray(r.s.eval("mine")), 3, atol=1e-5)


def test_a_function_start_may_name_the_function_itself():
    src = ["p = @[h: R -> R] int[t: 0..1] (h(t) - t)^2", "p via newton disc h: cheb(4) quad 8",
           "q = @[h: R -> R] int[t: 0..1] (h(t) - t)^2", "q via lbfgs(1) disc h: cheb(4) quad 8"]
    r, said = repl(*src, "p", ":start h = h(t)", "p", "q")
    assert r.last_error is None
    assert not any("DEFAULT start" in s for s in said)
    assert float(r.last_witness.objective) < 1e-12   # one step from p's answer


def test_a_trained_network_survives_a_new_definition():
    src = ["xs[r: 0..31] = r / 16 - 1", "ys[r: 0..31] = xs[r]^2",
           "lin(n, m) ? W[m, n], b[m] = \\x. W x + b",
           "act(d) ? U[d, d] = \\x. tanh(U x)",
           "net = lin(1, 4) >> act(4) >> lin(4, 1)",
           "fit = @ +[r: 0..31] sum((net([xs[r]]) - ys[r])^2)", "fit via lbfgs(50)"]
    r, _ = repl(*src, "fit")
    before = np.asarray(r.s.eval("net([0.5])"))
    r.feed("other = 3"); r.flush()
    r.feed("third = 4"); r.flush()
    assert r.s.eval("other + third") == 7
    assert np.array_equal(np.asarray(r.s.eval("net([0.5])")), before)
    # but a changed network is not handed the old one's weights
    r.feed("net = lin(1, 4) >> lin(4, 1)"); r.flush()
    assert not np.array_equal(np.asarray(r.s.eval("net([0.5])")), before)


def test_asking_again_after_a_new_definition_keeps_the_solved_function():
    src = "p = @[h: R -> R] int[t: 0..1] (h(t) - t - 2)^2"
    r, _ = repl(src, "p via newton disc h: cheb(4) quad 8", "p", "other = 3", "p")
    assert float(r.s.eval("h(0.5)")) == pytest.approx(2.5, abs=1e-8)
    assert float(r.s.eval("int[t: 0..1] h(t)")) == pytest.approx(2.5, abs=1e-8)


def test_a_single_curve_keeps_a_label_with_a_comma():
    """A comma separates the names of several curves. With one curve it is
    part of the name: `as one solid, one free` was drawn as "one solid"."""
    r, _ = repl("c = 1.0", "fit = @[x: R, y: R] (x - c)^2 + (y - 2 c)^2 + c", ":panel p",
                ":add follow fit c=1..2 (3) ; as one solid, one free",
                ":add follow fit c=1..2 (3) plot [x, y] ; as first, second")
    assert [la.label for la in layers(r) if la.label] == ["one solid, one free", "first", "second"]
