"""Inverse problems and imaging, lab 01 driver: clean residuals, six different answers.

An X-ray spectrum (109 energies) is recovered from 23 transmission
readings behind aluminium and copper filters. The fit has a smoothing
penalty; the driver solves it at six strengths. For each answer it
measures:
  - the misfit: the root mean square of (predicted - measured) / measured
    over the 23 readings, in units of the 0.3% reading noise;
  - the mean energy of the recovered beam;
  - the share of the beam's energy in the tungsten K lines.

The readings were made from a known spectrum, so the driver also has the
true mean energy, the true line share, and the misfit of the truth.

It checks that the misfit it computes in numpy reproduces the fit term of
sel's objective for every answer, to 1e-9.

Reads:  xray_data.npz next to this script's handouts (sel's gallery data
        for its xray example: energies, model pieces, kernels, readings,
        and the true spectrum).
Writes, into the output folder:
  xray.sel                 the source the students read
  xray_data.npz            a copy of the data
  fit_<lam>.witness.txt    what sel printed for each solve (the handout)
  xray_runs.npz            for the figures: each recovered spectrum, the
                           true one, each fit's leftover, and the sweep
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_xray.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
SOURCE = """Ev    = npz("xray_data.npz", "E")
kram  = npz("xray_data.npz", "kram")
lines = npz("xray_data.npz", "lines")
KA    = npz("xray_data.npz", "KA")
KC    = npz("xray_data.npz", "KC")
mA    = npz("xray_data.npz", "m_al")
mC    = npz("xray_data.npz", "m_cu")
K = 109
sg = 0.003
lam = 30.0

eq(a, c) = 1.0 * (abs(a - c) < 0.5)
D2[i: 0..K-3, j: 0..K-1] = eq(j, i) - 2.0 * eq(j, i + 1) + eq(j, i + 2)

fit = @[p: [K], b: R]
  ((sum(((pa / pa[0] - mA) / mA)^2) + sum(((pc / pc[0] - mC) / mC)^2)) / sg^2
    + lam * sum((D2 p)^2)) / 23.0
  st +[k] Ev[k] * sp[k] / 2000.0 = 1.0
  where sp = kram * p^2 + b^2 * lines,
        pa = KA sp,
        pc = KC sp

p0[k: 0..K-1] = 1.0
fit via lbfgs >> lbfgs >> newton >> newton start p: p0, b: 0.1
"""
SWEEP = [3.0, 30.0, 300.0, 3000.0, 10000.0, 100000.0]
SIGMA = 0.003

# Pinned: misfit in units of the reading noise (two places), mean energy
# in keV (two places), line share (three places), converged, certified.
EXPECTED = {
    3.0: ("0.59", "63.50", "0.218", True, True),
    30.0: ("0.60", "63.51", "0.260", True, True),
    300.0: ("0.63", "63.55", "0.214", True, True),
    3000.0: ("0.66", "63.57", "0.128", True, True),
    10000.0: ("0.67", "63.57", "0.083", True, True),
    100000.0: ("0.70", "63.56", "0.055", True, True),
}
# Pinned: the same three numbers for the spectrum the readings were made from.
TRUTH = ("0.87", "63.58", "0.100")


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "handouts" / "xray_data.npz", out / "xray_data.npz")
    z = np.load(out / "xray_data.npz")
    E, kram, lines = z["E"], z["kram"], z["lines"]
    measured = np.concatenate([z["m_al"], z["m_cu"]])

    def left(spectrum):
        """(predicted - measured) / measured for the 23 readings, in units of the reading noise."""
        pa, pc = z["KA"] @ spectrum, z["KC"] @ spectrum
        return (np.concatenate([pa / pa[0], pc / pc[0]]) - measured) / measured / SIGMA

    def measure(spectrum, in_lines):
        return (f"{np.sqrt(np.mean(left(spectrum) ** 2)):.2f}",
                f"{np.sum(E * E * spectrum) / np.sum(E * spectrum):.2f}",
                f"{np.sum(E * in_lines) / np.sum(E * spectrum):.3f}")

    truth = z["truth"]
    got = measure(truth, truth - z["truth_cont"])
    assert got == TRUTH, got
    print(f"the true spectrum   misfit {got[0]}  mean energy {got[1]} keV  line share {got[2]}")
    scale = np.sum(E * truth) / 2000.0          # the fits are normalised so that sum(E s) = 2000
    runs = {"E": E, "truth": truth / scale, "left_truth": left(truth), "lam": np.array(SWEEP),
            "reading": np.arange(23.0)}
    rows, misfit, share, mean = [], [], [], []
    for lam in SWEEP:
        text = SOURCE.replace("lam = 30.0\n", f"lam = {lam}\n")
        assert (lam == 30.0) == (text == SOURCE)
        path = out / ("xray.sel" if lam == 30.0 else f"xray_lam_{lam:g}.sel")
        path.write_text(text)
        w = sel.load(path).run("fit")
        p, b = np.asarray(w["p"], float), float(w["b"])
        spectrum, in_lines = kram * p ** 2 + b ** 2 * lines, b ** 2 * lines
        # the driver's leftover is the fit term of sel's objective
        d2 = p[:-2] - 2 * p[1:-1] + p[2:]
        mine = (np.sum(left(spectrum) ** 2) + lam * np.sum(d2 ** 2)) / 23.0
        assert abs(mine - float(w.objective)) < 1e-9 * max(1.0, abs(mine)), f"lam {lam}: the driver's misfit is not sel's"
        got = measure(spectrum, in_lines) + (w.converged, w.certified)
        assert got == EXPECTED[lam], (lam, got)
        (out / f"fit_{lam:g}.witness.txt").write_text(f"lam = {lam}\n\n{w}\n")
        runs[f"spectrum_{lam:g}"], runs[f"left_{lam:g}"] = spectrum, left(spectrum)
        misfit.append(float(got[0])); mean.append(float(got[1])); share.append(float(got[2]))
        rows.append((lam, got, str(w).splitlines()[1].strip()))
        print(f"smoothing {lam:8g}   misfit {got[0]}  mean energy {got[1]} keV  line share {got[2]}  converged {got[3]}")
    runs.update(misfit=np.array(misfit), share=np.array(share), mean=np.array(mean),
                share_truth=np.full(len(SWEEP), float(TRUTH[2])), mean_truth=np.full(len(SWEEP), float(TRUTH[1])))
    np.savez(out / "xray_runs.npz", **runs)

    table = ["| Smoothing | Misfit, in units of the noise | Mean energy, keV | K-line share | Says |", "|---:|---:|---:|---:|---|"]
    for lam, got, said in rows:
        table.append(f"| {lam:g} | {got[0]} | {got[1]} | {got[2]} | {said} |")
    table.append(f"| the true spectrum | {TRUTH[0]} | {TRUTH[1]} | {TRUTH[2]} | |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows) + 1} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
