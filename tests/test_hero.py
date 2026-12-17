"""The README's BEC transcript, driven through the real REPL. The hero
image's caption claims live here: the seed is the polynomial z^8 - r^7 z
(one vortex at the centre, seven on a ring of radius r = 340^(1/7) = 2.3,
the radius the relaxed ring actually sits at) under the Gaussian, so the
first press lands in that basin on any machine -- the old blob seed left
the basin to runner-dependent float noise, and the earlier r = 2.0 seed
still let one CI runner relax into a nine-vortex state. Warm presses
then certify from the stalled iterate.
If this test passes, the front page is honest."""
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
:start u = 0.02 * exp(-(x^2 + y^2) / 3.5) * (x^8 - 28*x^6*y^2 + 70*x^4*y^4 - 28*x^2*y^6 + y^8 - 340.0 * x)
:start v = 0.02 * exp(-(x^2 + y^2) / 3.5) * (8*x^7*y - 56*x^5*y^3 + 56*x^3*y^5 - 8*x*y^7 - 340.0 * y)
:warm
bec
bec via lbfgs disc u: cheb(34, 34), v: cheb(34, 34) quad 64
""".strip().splitlines():
        r.feed(line)
    r.flush()
    # the certify presses: a restart clears lbfgs's curvature memory, so a
    # machine that stops a hair short of the gradient bar crosses it on
    # the next press (locally one press certifies; CI hardware took two)
    for _ in range(4):
        r.feed("bec")
        r.flush()
        if r.last_witness is not None and r.last_witness.converged:
            break
    w = r.last_witness
    assert w is not None and w.converged
    # the certified state is the seeded basin: one vortex at the centre,
    # seven on the ring (the z^8 - r^7 z zeros), at the hero's energy
    assert abs(float(w.objective) - 2.58654) < 1e-3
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
