"""Specs are data: sampling and evidence are asserted without images;
draw() is smoke-tested through the Agg backend."""
import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sel = pytest.importorskip("sel")

import selplot  # noqa: E402


@pytest.fixture(scope="module")
def w():
    p = sel.Program("""
fit = @[v: R -> R] int[x: 0..1] (v(x) - x^2)^2
fit via newton disc v: cheb(10)
""")
    return p.run("fit")


def test_line_spec_samples_the_solution(w):
    sp = selplot.spec(w)
    assert sp.kind == "line"
    assert sp.x[0] == 0.0 and sp.x[-1] == 1.0
    np.testing.assert_allclose(sp.y, sp.x ** 2, atol=1e-5)
    assert "converged" in sp.evidence and not sp.warn


def test_expression_spec_compiles_once_and_samples():
    p = sel.Program("g(r) = r^2 + 1")
    sp = selplot.expr_spec(p, "g(r) / r", r=(0.5, 2.0), n=31)
    assert sp.kind == "line" and sp.xlabel == "r"
    np.testing.assert_allclose(sp.y, (sp.x ** 2 + 1) / sp.x, atol=1e-9)


def test_draw_smoke(w):
    fig = selplot.plot(w, show=False)
    assert fig.axes and fig.axes[0].get_title().startswith("v")
    import matplotlib.pyplot as plt
    plt.close(fig)


def test_two_domain_expression_is_a_heatmap():
    p = sel.Program("f(x, y) = x * y")
    sp = selplot.expr_spec(p, "f(x, y)", n=21, x=(0, 1), y=(0, 2))
    assert sp.kind == "heatmap" and sp.z.shape == (21, 21)
    assert sp.extras["extent"] == (0.0, 1.0, 0.0, 2.0)
    # z[j, i] = x_i * y_j under meshgrid convention
    np.testing.assert_allclose(sp.z[-1, -1], 2.0, atol=1e-9)
    np.testing.assert_allclose(sp.z[0, :], 0.0, atol=1e-12)
