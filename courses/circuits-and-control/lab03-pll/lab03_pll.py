"""Circuits and control, lab 03 driver: tuning a loop, and where the gradient stops meaning anything.

A phase-locked loop follows a reference whose phase advances steadily,
seen through noise. Its two gains are chosen by one selection: the pair
that leaves the least mean squared phase error over 400 steps, found by
differentiating through the whole loop. The driver solves that
selection from six starting pairs, at two noise levels, and for each
records where it ends, the error there, and what sel says.

It re-simulates the loop in numpy for every answer and checks that this
reproduces sel's objective to 1e-9. It also evaluates the error on a
grid of gains for the figures.

Reads:  handouts/pll.sel and handouts/pll_data.npz next to this script.
Writes, into the output folder:
  pll.sel, pll_data.npz       the program and its noise records
  <noise>_<start>.witness.txt what sel printed for each solve (the handout)
  pll_runs.npz                for the figures
  summary.md                  the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_pll.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
T = 400
STARTS = [(0.2, 0.01), (0.02, 0.001), (0.0, 0.0), (1.0, 0.2), (1.8, 0.02), (0.05, 0.25)]
NOISES = [("02", 0.2), ("06", 0.6)]

# Pinned: the two gains where the solve ends (four places), the error
# there (four places; three significant figures when the loop has lost
# lock), converged, certified.
EXPECTED = {
    (0.2, 0.2, 0.01): ('0.2296', '0.0152', '0.0112', True, True),
    (0.2, 0.02, 0.001): ('0.2296', '0.0152', '0.0112', True, True),
    (0.2, 0.0, 0.0): ('0.2296', '0.0152', '0.0112', True, True),
    (0.2, 1.0, 0.2): ('0.2296', '0.0152', '0.0112', True, True),
    (0.2, 1.8, 0.02): ('0.2296', '0.0152', '0.0112', True, True),
    (0.2, 0.05, 0.25): ('0.0500', '0.2500', '2.26e+05', False, False),
    (0.6, 0.2, 0.01): ('0.1418', '0.0034', '0.0400', True, True),
    (0.6, 0.02, 0.001): ('0.1418', '0.0034', '0.0400', True, True),
    (0.6, 0.0, 0.0): ('0.0063', '0.0237', '0.1951', True, True),
    (0.6, 1.0, 0.2): ('0.5199', '0.0037', '0.1026', False, False),
    (0.6, 1.8, 0.02): ('0.1418', '0.0034', '0.0400', True, True),
    (0.6, 0.05, 0.25): ('0.0500', '0.2500', '1.19e+05', False, False),
}


def loop(kp, ki, noise):
    """The loop of pll.sel, step by step: the phase error at every step."""
    th = 0.8 + 0.05 * np.arange(T + 1)
    ph, om, err = 0.0, 0.0, np.empty(T + 1)
    for t in range(T + 1):
        if t > 0:
            d = np.sin(th[t - 1] + noise[t - 1] - ph)
            ph, om = ph + om + kp * d, om + ki * d
        err[t] = th[t] - ph
    return err


def cost(kp, ki, noise):
    return float(np.sum(loop(kp, ki, noise) ** 2) / T)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    for name in ("pll.sel", "pll_data.npz"):
        shutil.copy(HERE / "handouts" / name, out / name)
    data = np.load(out / "pll_data.npz")
    for tag, level in NOISES:
        fresh = np.random.default_rng(0).normal(size=T + 1) * level
        assert np.array_equal(fresh, data[f"nz_{tag}"]), "the noise record is not the one the driver would make"
    got_all, rows, runs = {}, [], {"step": np.arange(T + 1.0)}
    for tag, level in NOISES:
        noise = data[f"nz_{tag}"]
        for i, (a, b) in enumerate(STARTS):
            w = (sel.load(out / "pll.sel")
                 .edit(nz=f'nz = npz("pll_data.npz", "nz_{tag}")', k0=f"k0 = [{a}, {b}]").run("tune"))
            k = np.asarray(w["k"], float)
            mine = cost(k[0], k[1], noise)
            assert abs(mine - float(w.objective)) <= 1e-9 * max(1.0, abs(mine)), "the driver's loop is not sel's"
            got = (f"{k[0]:.4f}", f"{k[1]:.4f}", f"{mine:.4f}" if mine < 100 else f"{mine:.3g}", w.converged, w.certified)
            got_all[(level, a, b)] = got
            (out / f"noise{tag}_start{i}.witness.txt").write_text(f"start k: [{a}, {b}]\n\n{w}\n")
            rows.append((level, (a, b), got))
            runs[f"err_{tag}_{i}"] = loop(k[0], k[1], noise)
            print(f"noise {level}  start ({a}, {b}):  ends at ({got[0]}, {got[1]})  error {got[2]:>9s}  "
                  f"converged {got[3]}  certified {got[4]}")
    assert got_all == EXPECTED, got_all
    # the error over a grid of gains, at the higher noise
    kps, kis = np.linspace(0.0, 0.8, 81), np.linspace(0.0, 0.05, 51)
    grid = np.array([[cost(a, b, data["nz_06"]) for a in kps] for b in kis])
    runs.update(kp=kps, ki=kis, log_error=np.log10(grid),
                slice_kp=np.linspace(0.0, 2.4, 121),
                slice_error=np.array([cost(a, 0.0034, data["nz_06"]) for a in np.linspace(0.0, 2.4, 121)]))
    np.savez(out / "pll_runs.npz", **runs)
    table = ["| Noise | Start (kp, ki) | Ends at kp | ki | Mean squared error | Says |", "|---:|---|---:|---:|---:|---|"]
    for level, (a, b), g in rows:
        says = ("converged" if g[3] else "NOT converged") + (", certified" if g[4] else "")
        table.append(f"| {level} | ({a}, {b}) | {g[0]} | {g[1]} | {g[2]} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
