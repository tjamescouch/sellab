"""The README's seven-line BEC transcript, driven through the real REPL.
The hero image's caption claims live here: the lattice forms (density
has deep cores), the norm is 1 against the unit-norm constraint, and
the solve converges -- if this test passes, the front page is honest."""
import pathlib

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pytest  # noqa: E402

sel = pytest.importorskip("sel")

import selplot  # noqa: E402
from sellab import Repl  # noqa: E402


def _bec_path():
    p = pathlib.Path(sel.__file__).resolve().parent.parent.parent / "examples" / "bec" / "bec.sel"
    return p if p.exists() else None


@pytest.mark.skipif(_bec_path() is None, reason="sel examples not alongside the install")
def test_readme_bec_transcript():
    r = Repl()
    for line in f"""
:data omega=0.88
:data g=80.0
:load {_bec_path()}
:start u = 0.4 * exp(-(x^2 + y^2) / 3.5) * (1 + 0.15 * x - 0.10 * y^2)
:start v = 0.4 * exp(-(x^2 + y^2) / 3.5) * (0.20 * y + 0.10 * (x^2 - y^2))
:warm
bec
bec
bec
bec
bec
bec
""".strip().splitlines():
        r.feed(line)
    r.flush()
    w = r.last_witness
    assert w is not None and w.converged
    dens = selplot.sel_lambda(r.s.program, "u(x, y)^2 + v(x, y)^2", "x", "y")
    xs = np.linspace(-6.0, 6.0, 241)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    D = np.asarray(dens(X, Y))
    norm = np.trapezoid(np.trapezoid(D, xs, axis=1), xs)
    assert abs(norm - 1.0) < 1e-3            # the unit-norm constraint, re-measured
    inner = D[70:170, 70:170]
    assert inner.min() < 1e-4 * inner.max()  # quantized vortex cores: density -> 0
    # the box holds the cloud: no density on the walls (the truncation check)
    edge = max(D[0].max(), D[-1].max(), D[:, 0].max(), D[:, -1].max())
    assert edge < 1e-3 * D.max()
