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
    src = (_sel_examples() / "soapfilm" / "soapfilm.sel").read_text()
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
