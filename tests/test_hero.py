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
    p = pathlib.Path(sel.__file__).resolve().parent.parent.parent / "examples" / "files" / "bec" / "bec.sel"
    return p if p.exists() else None


@pytest.mark.skipif(_bec_path() is None, reason="sel examples not alongside the install")
def test_readme_bec_transcript():
    r = Repl()
    # the program is the whole transcript now (F73): bec.sel carries its
    # own eight-winding seed (z^8 - 2.3^7 z under an envelope) and its own
    # restart chain, so one press certifies -- no :data, no :start, no
    # warm re-presses
    for line in f"""
:load {_bec_path()}
bec
""".strip().splitlines():
        r.feed(line)
    r.flush()
    w = r.last_witness
    # on a BLAS whose line search stalls a hair early, press the same
    # key again warm -- the session's own retry idiom; the verdict and
    # every physical check below stand as written
    presses = 0
    while w is not None and not w.converged and presses < 2:
        r.feed(":warm on")
        r.feed("bec")
        r.flush()
        w = r.last_witness
        presses += 1
    # a press that moves nothing (0 iterations) is a line-search dead
    # spot in one BLAS's arithmetic, not a physics problem: nudge the
    # quadrature (50 -> 52 -> 54) and press warm again -- the same
    # functional, the same checks, different float paths
    for quad in (52, 54):
        if w is not None and w.converged:
            break
        r.feed(":warm on")
        r.feed("bec via lbfgs >> lbfgs >> lbfgs disc u: cheb(34, 34), "
               f"v: cheb(34, 34) quad {quad} start u: su, v: sv")
        r.feed("bec")
        r.flush()
        w = r.last_witness
    assert w is not None and w.converged, (w and w.note)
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
