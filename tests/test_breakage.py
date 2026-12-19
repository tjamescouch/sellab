"""Breakage found by hostile play against 9fa6186 (sel b8590ed).

Every test states the behaviour the README promises (or the obvious
reading of it) and fails at that commit. Ordered by severity: silent
wrong answers first, then lost sessions, then refused or mislabelled
pictures.
"""
import matplotlib
matplotlib.use("Agg")

import numpy as np
import pytest

from sellab import Repl


def drive(text, repl=None):
    r = repl or Repl()
    for line in text.strip("\n").split("\n"):
        r.feed(line.strip() if line.strip().startswith(":") else line)
    r.flush()
    return r


def val(r, expr):
    return np.asarray(r.s.program.ev.value(r.s.eval(expr)), dtype=float)


# ------------------------------------------------- silent wrong answers
def test_inline_unknown_publishes_a_dependency():
    r = drive("""
y = [1.0, 2.0]
fit = @ ||y - ?w||^2
g = @[z: [2]] ||z - 2 w||^2

fit
g
y = [10.0, 20.0]

fit
g""")
    assert np.allclose(val(r, "z"), [20, 40])      # stays [2, 4]


def test_second_shaped_binder_publishes_a_dependency():
    r = drive("""
y = [1.0, 2.0]
fit = @[p: [2], q: [2]] ||y - p||^2 + ||q - 3 y||^2
g = @[z: [2]] ||z - q||^2

fit
g
y = [10.0, 20.0]

g""")
    assert np.allclose(val(r, "z"), [30, 60])      # stays [3, 6]


def test_definition_shadowing_data_invalidates():
    r = drive("""
:data a=1
fit = @[w] (w - a)^2

fit
a = 7

fit""")
    assert np.isclose(val(r, "w"), 7)              # stays 1


def test_definition_shadowing_a_builtin_invalidates():
    r = drive("""
fit = @[w] (w - sin(1))^2

fit
sin(x) = 100 x

fit""")
    assert np.isclose(val(r, "w"), 100)            # stays 0.841


def test_start_invalidates_downstream():
    r = drive("""
e = @[u: R -> R] int[x: 0..1] ((u(x)^2 - 1)^2 + u'(x)^2)
e via newton disc u: cheb(4)
g = @[z] (z - u(0.5))^2

:start u = 0.9
e
g
:start u = -0.9
e
g""")
    assert np.isclose(val(r, "z"), -1)             # stays +1


def test_warm_retry_invalidates_downstream():
    r = drive("""
e = @[p: [2]] (1 - p[0])^2 + 100 (p[1] - p[0]^2)^2
e via lbfgs(3)
g = @[z: [2]] ||z - p||^2

:warm on
e
g
e
e
g""")
    assert np.allclose(val(r, "z"), val(r, "p"))   # z keeps the first iterate


def test_heatmap_axes_are_labelled_the_right_way_round():
    r = drive("""
M[i: 0..1, j: 0..5] = 10 i + j

:plot M""")
    ax = r.last_fig.axes[0]
    assert ax.get_xlim()[1] - ax.get_xlim()[0] == 6     # x spans j
    assert (ax.get_xlabel(), ax.get_ylabel()) == ("j", "i")


def test_unrelated_expression_does_not_borrow_a_verdict():
    r = drive("""
fit = @[w] (w - 3)^2 + 5

fit
:plot sin(x) ; x=0..6""")
    assert "converged" not in r.last_fig.axes[0].get_title()


# ---------------------------------------------------------- lost sessions
@pytest.mark.parametrize("query", ["a >= 1", "a <= 3", "a != 3"])
def test_a_comparison_is_a_question_not_a_redefinition(query):
    r = drive("a = 2\n\n" + query)
    assert np.isclose(val(r, "a"), 2)              # a is gone


def test_bad_where_is_rolled_back():
    r = drive("a = 2\n\nwhere b = = 3\n")
    assert np.isclose(val(r, "a"), 2)              # every line now errors


def test_bad_load_is_rolled_back(tmp_path):
    f = tmp_path / "bad.sel"
    f.write_text("c = 3\nq = = )\n")
    r = drive(f"a = 1\n\n:load {f}")
    assert np.isclose(val(r, "a"), 1)              # every line now errors


def test_failed_load_does_not_capture_the_base_dir(tmp_path):
    (tmp_path / "t.txt").write_text("abcabc")
    (tmp_path / "ok.sel").write_text('C = text("t.txt")\nV = vocab(C)\n')
    r = drive(f":load /nope/x.sel\n:load {tmp_path}/ok.sel")
    assert np.isclose(val(r, "V"), 3)              # looks beside ok.sel, not /nope


def test_failed_load_does_not_capture_the_base_dir_csv(tmp_path):
    pytest.importorskip("pandas")
    (tmp_path / "t.csv").write_text("a,b\n1,2\n3,4\n")
    (tmp_path / "ok.sel").write_text('T = csv("t.csv")\n')
    r = drive(f":load /nope/x.sel\n:load {tmp_path}/ok.sel")
    assert val(r, "T").shape == (2, 2)             # looks in /nope


def test_scalar_replaces_indexed_definition():
    r = drive("V[i: 0..4] = i^2\n\nV = 4\n")
    assert np.isclose(val(r, "V"), 4)
    r = drive("V[i: 0..4] = i^2\n", r)
    assert val(r, "V").shape == (5,)               # still 4


def test_start_survives_a_degree_change():
    r = drive("""
e = @[u: R -> R] int[x: 0..1] (u(x) - x^2)^2
e via newton disc u: cheb(8)

:start u = x
e
e via newton disc u: cheb(12)

e""")
    assert r.last_error is None                    # start has shape (8,)


def test_warm_survives_a_shape_change():
    r = drive("""
n = 3
fit = @[w: [n]] +[i] (w[i] - 1)^2

:warm on
fit
n = 5

fit""")
    assert val(r, "w").shape == (5,)               # start has shape (3,)


# -------------------------------------------------- refused or mislabelled
def test_name_starting_with_where():
    r = drive("a = 1\n\nwhereabouts = 3\n")
    assert np.isclose(val(r, "whereabouts"), 3)


def test_comment_marker_inside_a_string(tmp_path):
    pytest.importorskip("pandas")
    (tmp_path / "my--file.csv").write_text("a,b\n1,2\n3,4\n")
    r = drive(f's = csv("{tmp_path}/my--file.csv")\n')
    assert val(r, "s").shape == (2, 2)


@pytest.mark.parametrize("v", ["n", "show", "subject", "target", "expr"])
def test_any_plot_variable_name(v):
    r = drive(f":plot sin({v}) ; {v}=0..10")
    assert r.last_error is None


def test_semicolon_inside_the_plotted_expression():
    r = drive("W = [1.0, 2.0]\n\n:plot (%[a; 0.5] W[a])(0) * x ; x=0..1")
    assert r.last_error is None


def test_plot_range_is_a_sel_expression():
    r = drive(":plot sin(x) ; x=0..2*pi")
    assert r.last_error is None


def test_plotting_a_published_unknown_by_name():
    r = drive("""
e = @[u: R -> R] int[x: 0..1] (u(x) - x^2)^2
e via newton disc u: cheb(4)

u(0.5)
:plot u""")
    assert r.last_error is None                    # 'ChebFn' has no 'node'


def test_dollar_in_a_title_is_not_mathtext():
    r = drive(":plot ($int[t: 0..1] x t) + ($int[t: 0..1] t) ; x=0..1")
    assert r.last_fig.axes[0].title.get_parse_math() is False \
        or "\\$" in r.last_fig.axes[0].get_title()


def test_a_uniformly_indented_paste_is_statements_not_one_block():
    # terminal copies often carry a uniform indent; every line after the
    # first was swallowed as a layout continuation, silently merging
    # definitions into the first block
    r = drive("""  v = [3.0, 4.0]
  dot(a, b) = +[i] a[i] b[i]

  dot(v, v)""")
    assert r.last_error is None
    assert ("def", "dot") in r.s.blocks
    assert abs(val(r, "dot(v, v)") - 25.0) < 1e-12


def test_an_indented_head_still_groups_its_deeper_where():
    r = drive("""  f(x) = g(x) + 1
    where g(x) = x^2

  f(2.0)""")
    assert r.last_error is None
    assert abs(val(r, "f(2.0)") - 5.0) < 1e-12


def test_start_seeds_an_array_unknown():
    # :start only spoke function unknowns; an array unknown whose zero
    # start is infeasible-stationary (||x||=1 with grad 2x = 0 at the
    # origin) had no REPL escape
    r = drive("""A = [[2.0, 1.0], [1.0, 3.0]]
top = @[x: [2]] -(+[i] +[j] x[i] A[i, j] x[j]) st +[i] x[i] x[i] = 1
:start x = [1.0, 0.0]
top""")
    assert r.last_error is None
    w = r.s._witnesses["top"]
    assert w.converged
    assert abs(float(w.objective) + (5 + 5 ** 0.5) / 2) < 1e-6
