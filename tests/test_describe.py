"""describe(): the subject choice is the plan's rule, pinned on live solves.

Small programs solve in a few seconds; the real gallery examples join as
each group is brought up (build order step 2)."""
import numpy as np
import pytest

sel = pytest.importorskip("sel")

from selplot import describe  # noqa: E402


@pytest.fixture(scope="module")
def soap():
    # miniature soapfilm shape: the picture is the where-helper u, not v
    p = sel.Program("""
soap = @[v: R -> R] int[x: 0..1] (v(x) - x)^2
  where u(x) = v(x) + 1, du(x) = v'(x)
soap via newton disc v: cheb(8)
""")
    return p.run("soap")


def test_where_helper_wins(soap):
    d = describe(soap)
    assert d.subject.name == "u"
    assert d.subject.source == "where"
    assert d.subject.plot_kind == "line"
    assert d.subject.domains == ((0.0, 1.0),)
    # the helper really is evaluated over the solved unknown: v -> x, u = v + 1
    assert abs(float(d.subject.fn(0.5)) - 1.5) < 1e-6


def test_derivative_helper_is_skipped(soap):
    names = [s.name for s in describe(soap).candidates]
    assert "du" not in names          # built with a derivative
    assert names == ["u", "v"]


def test_subject_override(soap):
    d = describe(soap, "v")
    assert d.subject.name == "v"
    assert d.subject.source == "unknown"
    with pytest.raises(KeyError, match="candidates: u, v"):
        describe(soap, "nope")


def test_unknown_wins_without_helpers():
    p = sel.Program("""
fit = @[v: R -> R] int[x: 0..1] (v(x) - x^2)^2
fit via newton disc v: cheb(8)
""")
    d = describe(p.run("fit"))
    assert d.subject.name == "v"
    assert d.subject.plot_kind == "line"


def test_array_unknown_is_a_line():
    p = sel.Program("fit = @[f: [5]] ||f - a||^2", data={"a": np.arange(5.0)})
    d = describe(p.run("fit"))
    assert d.subject.kind == "array"
    assert d.subject.plot_kind == "line"
    assert d.subject.shape == (5,)
    np.testing.assert_allclose(np.asarray(d.subject.value), np.arange(5.0), atol=1e-5)


def test_evidence_line_states_the_verdict(soap):
    line = describe(soap).evidence.line()
    assert "converged" in line and "soap" in line and "objective" in line
    assert "NOT" not in line          # this one did converge


def _sel_examples():
    import pathlib
    root = pathlib.Path(sel.__file__).resolve().parent.parent.parent / "examples"
    return root if root.is_dir() else None


@pytest.mark.skipif(_sel_examples() is None, reason="sel examples not alongside the install")
def test_gallery_soapfilm_subject_is_the_surface():
    # the plan's motivating case: the gallery picture is u from the where
    # block, drawn as a surface over the program's own domain
    src = (_sel_examples() / "files" / "soapfilm" / "soapfilm.sel").read_text()
    w = sel.Program(src).run("area")
    d = describe(w)
    assert d.subject.name == "u" and d.subject.source == "where"
    assert d.subject.plot_kind == "surface"
    assert d.subject.domains == ((0.0, 1.0), (0.0, 1.0))
    # the wire itself: u on the boundary is g, whatever v does
    assert abs(float(d.subject.fn(0.25, 0.0)) - 0.4 * np.sin(2 * np.pi * 0.25)) < 1e-9
    # the subject samples whole grids in one call -- scalar loops over a
    # surface took minutes after a seconds-long solve
    xs = np.linspace(0.0, 1.0, 5)
    X, Y = np.meshgrid(xs, xs)
    assert np.asarray(d.subject.fn(X, Y)).shape == (5, 5)


def test_plane_points_draw_as_a_path_not_a_heatmap():
    """[M, 2] is points in the plane (a tour, a trajectory): the default
    picture is the path through them, with equal aspect."""
    import selplot
    from selplot._spec import spec
    p = sel.Program("""
ring = @[p: [12, 2]] (+[i] ((p[i, 0] - cos(2 pi i / 12))^2
                          + (p[i, 1] - sin(2 pi i / 12))^2))
ring via newton
""")
    w = p.run("ring")
    d = describe(w)
    assert d.subject.kind == "paths"
    sp = spec(w)
    assert sp.kind == "paths"
    lines = sp.extras["lines"]
    assert len(lines) == 1 and lines[0].shape == (12, 2)
    fig = selplot.plot(w, show=False)
    assert fig.axes[0].get_aspect() == 1.0      # equal aspect: it is a map


def test_a_fan_of_plane_paths_splits_on_the_shorter_axis():
    """[K, T, 2] with T the longer axis is K paths of T points each."""
    from selplot._spec import spec
    p = sel.Program("""
fan = @[q: [3, 9, 2]] +[k, t] ((q[k, t, 0] - t / 8)^2
                              + (q[k, t, 1] - k)^2)
fan via newton
""")
    w = p.run("fan")
    d = describe(w)
    assert d.subject.kind == "paths"
    lines = spec(w).extras["lines"]
    assert len(lines) == 3 and lines[0].shape == (9, 2)


def test_a_three_variable_function_draws_its_mid_slice():
    """A 3-domain function has no surface; the default is a heatmap of
    the slice at the middle of the third domain."""
    from selplot._spec import spec
    p = sel.Program("""
vol = @[u: (R, R, R) -> R] int[x: 0..1, y: 0..1, z: 0..1]
        (u(x, y, z) - x y z)^2
vol via newton disc u: cheb(4, 4, 4) quad 6
""")
    w = p.run("vol")
    d = describe(w)
    assert d.subject.kind == "fun3"
    assert d.subject.plot_kind == "slice"
    sp = spec(w)
    assert sp.kind == "heatmap"
    assert "mid-slice" in sp.title
    # at z = 0.5 the fitted function is ~ 0.5 x y: check one point
    import numpy as np
    iy, ix = 40, 50                    # _sample2 grid is 61x61 over [0,1]
    x, y = sp.x[ix], sp.y[iy]
    assert abs(sp.z[iy, ix] - 0.5 * x * y) < 1e-3


def test_a_one_column_matrix_is_a_sequence_not_an_image():
    """[H, 1] (lqr's control) squeezes to a line over its index."""
    p = sel.Program("""
seq = @[u: [40, 1]] +[t] (u[t, 0] - t / 39)^2
seq via newton
""")
    d = describe(p.run("seq"))
    assert d.subject.kind == "array"
    assert d.subject.plot_kind == "line"
    assert d.subject.value.shape == (40,)
