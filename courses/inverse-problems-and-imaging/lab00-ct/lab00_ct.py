"""Inverse problems and imaging, lab 00 driver: the smallest residual is not the best picture.

A 48 by 48 slice is reconstructed from 30 views of photon counts: by
filtered backprojection, by a ridge-penalised fit, and by a fit with a
total-variation penalty at seven strengths. For each picture the driver
measures two things:
  - the misfit: the mean over rays of (projected picture - measured)^2
    times the photon count, which would be about 1 if what was left over
    were photon noise alone;
  - the error against the phantom the counts were made from.

The counts come from exact line integrals through ellipses, not from the
program's own projector, so the phantom itself does not fit them exactly.
The driver measures that too.

It checks that the misfit it computes in numpy with the program's
projector reproduces the fit term of sel's objective for the ridge
answer, to 1e-9 of its size.

Writes, into the output folder:
  ct.sel                   the source the students read
  ct_data.npz              the counts and geometry the source reads
  <name>.witness.txt       what sel printed for each solve (the handout)
  ct_runs.npz              for the figures: the phantom, four pictures,
                           their leftovers ray by ray, and the sweep
  summary.md               the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_ct.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

SOURCE = """I  = npz("ct_data.npz", "I")
th = npz("ct_data.npz", "th")
s  = npz("ct_data.npz", "s")
c  = npz("ct_data.npz", "c")
I0 = 5000.0
m = 48
V = 30
l2 = 6.0
ltv = 0.1
eps = 0.000001

p       = -log(I / I0)

A[v, t, i, j] = max(0, 1 - abs(c[j] cos(th[v]) + c[i] sin(th[v]) - s[t]))
proj(x)[v, t] = A[v, t, i, j] x[i, j]
back(q)[i, j] = (pi / V) A[v, t, i, j] q[v, t]

H[t, r] = h(abs(s[t] - s[r]))
h(n)    = (n = 0) * 0.25 - (sin(pi n / 2) / (pi max(n, 1)))^2
blur    = back(p)
fbp     = back(p H)

fid(x)  = 0.5 sum(I / I0 * (proj(x) - p)^2)
tv(x)   = +[i: 0..m-2, j: 0..m-2]
          sqrt((x[i+1, j] - x[i, j])^2 + (x[i, j+1] - x[i, j])^2 + eps)

ridge   = @[x: [m, m]]      fid(x) + 0.5 l2 sum(x^2)
tvct    = @[x: [m, m] >= 0] fid(x) + ltv tv(x)

ridge via newton
tvct  via lbfgs
"""
N, VIEWS, I0 = 48, 30, 5000.0
SWEEP = [0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0]
# density, centre x, centre y, semi-axis a, semi-axis b, tilt (pixel units): sel's ct phantom
ELLIPSES = [
    (0.050, 0.0, 0.0, 20.0, 16.0, 0.0),
    (-0.030, -8.0, 1.0, 5.0, 8.5, 0.25),
    (-0.030, 8.0, 1.0, 5.0, 8.5, -0.25),
    (0.045, 0.0, 10.5, 3.2, 3.2, 0.0),
    (0.030, 8.0, 2.0, 1.8, 1.8, 0.0),
    (0.020, 0.0, -9.0, 4.0, 2.5, 0.0),
]

# Pinned: misfit (two places), error against the phantom (five places),
# and converged, for each picture.
EXPECTED = {
    "the phantom itself": ("2.46", "0.00000", None),
    "fbp": ("1.67", "0.00414", None),
    "ridge": ("2.60", "0.00424", True),
}
EXPECTED_TV = {
    0.003: ("1.25", "0.00777", False),
    0.01: ("1.47", "0.00455", True),
    0.03: ("1.80", "0.00274", True),
    0.1: ("2.20", "0.00207", True),
    0.3: ("3.38", "0.00311", False),
    1.0: ("9.58", "0.00641", True),
    3.0: ("26.41", "0.01026", True),
}


def phantom(n=N, sup=8):
    g = (np.arange(n * sup) + 0.5) / sup - n / 2
    yy, xx = np.meshgrid(g, g, indexing="ij")
    img = np.zeros_like(xx)
    for d, x0, y0, a, b, ph in ELLIPSES:
        u = (xx - x0) * np.cos(ph) + (yy - y0) * np.sin(ph)
        w = -(xx - x0) * np.sin(ph) + (yy - y0) * np.cos(ph)
        img += d * ((u / a) ** 2 + (w / b) ** 2 < 1)
    return img.reshape(n, sup, n, sup).mean(axis=(1, 3))


def radon_exact(th, s):
    p = np.zeros((len(th), len(s)))
    for d, x0, y0, a, b, ph in ELLIPSES:
        r2 = ((a * np.cos(th - ph)) ** 2 + (b * np.sin(th - ph)) ** 2)[:, None]
        t = s[None] - (x0 * np.cos(th) + y0 * np.sin(th))[:, None]
        p += 2 * d * a * b * np.sqrt(np.maximum(r2 - t ** 2, 0)) / r2
    return p


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    half = int(np.ceil(N / np.sqrt(2))) + 1
    s = np.arange(-half, half + 1.0)
    th = np.arange(VIEWS) * np.pi / VIEWS
    clean = radon_exact(th, s)
    counts = np.maximum(np.random.default_rng(0).poisson(I0 * np.exp(-clean)).astype(float), 1)
    np.savez(out / "ct_data.npz", I=counts, th=th, s=s, c=np.arange(N) - (N - 1) / 2)
    (out / "ct.sel").write_text(SOURCE)
    truth, p = phantom(), -np.log(counts / I0)

    prog = sel.load(out / "ct.sel")
    A = np.asarray(prog["A"], float).reshape(p.size, N * N)

    def left(x):
        """What is left over, ray by ray, in units of the photon noise on that ray."""
        return ((A @ np.asarray(x, float).ravel()).reshape(p.shape) - p) * np.sqrt(counts)

    def measure(x):
        return (f"{np.mean(left(x) ** 2):.2f}", f"{np.sqrt(np.mean((np.asarray(x) - truth) ** 2)):.5f}")

    runs = {"truth": truth, "sinogram": p, "ltv": np.array(SWEEP)}
    rows = [("the phantom itself", measure(truth) + (None,))]
    fbp = np.asarray(prog["fbp"], float)
    rows.append(("fbp", measure(fbp) + (None,)))
    w = prog.run("ridge")
    ridge = np.asarray(w["x"], float)
    # the driver's misfit is the fit term of sel's objective
    fit_term = 0.5 * np.sum(left(ridge) ** 2) / I0
    mine = fit_term + 0.5 * 6.0 * np.sum(ridge ** 2)
    assert abs(mine - float(w.objective)) < 1e-9 * abs(mine), "the driver's misfit is not sel's fit term"
    (out / "ridge.witness.txt").write_text(f"ridge via newton\n\n{w}\n")
    rows.append(("ridge", measure(ridge) + (w.converged,)))
    for name, got in rows:
        assert got == EXPECTED[name], (name, got)
        print(f"{name:20s} misfit {got[0]}  error {got[1]}")
    runs.update(fbp=fbp, ridge=ridge, left_truth=left(truth), left_fbp=left(fbp))

    misfit, error, tv_rows = [], [], []
    for ltv in SWEEP:
        text = SOURCE.replace("ltv = 0.1\n", f"ltv = {ltv}\n")
        assert (ltv == 0.1) == (text == SOURCE)
        path = out / ("ct.sel" if ltv == 0.1 else f"ct_ltv_{ltv}.sel")
        path.write_text(text)
        w = sel.load(path).run("tvct")
        x = np.asarray(w["x"], float)
        got = measure(x) + (w.converged,)
        assert got == EXPECTED_TV[ltv], (ltv, got)
        (out / f"tvct_{ltv}.witness.txt").write_text(f"ltv = {ltv}\ntvct via lbfgs\n\n{w}\n")
        misfit.append(float(np.mean(left(x) ** 2)))
        error.append(float(np.sqrt(np.mean((x - truth) ** 2))))
        tv_rows.append((ltv, got, str(w).splitlines()[1].strip()))
        runs[f"tv_{ltv}"], runs[f"left_tv_{ltv}"] = x, left(x)
        print(f"tv, penalty {ltv:<6} misfit {got[0]}  error {got[1]}  {tv_rows[-1][2]}")
    runs.update(misfit=np.array(misfit), error=np.array(error) * 1000,
                misfit_truth=np.full(len(SWEEP), float(np.mean(left(truth) ** 2))))
    np.savez(out / "ct_runs.npz", **runs)

    table = ["| Picture | Misfit | Error against the phantom | Says |", "|---|---:|---:|---|"]
    for name, got in rows:
        table.append(f"| {name} | {got[0]} | {got[1]} | {'' if got[2] is None else 'converged' if got[2] else 'NOT converged'} |")
    table += ["", "| TV penalty | Misfit | Error against the phantom | Says |", "|---:|---:|---:|---|"]
    for ltv, got, said in tv_rows:
        table.append(f"| {ltv} | {got[0]} | {got[1]} | {said} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows) + len(tv_rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
