"""Selections and solvers, lab 02 driver: a fit that converged, and what it left.

A signal made of two decaying oscillations and a small fast ripple is
fitted twice: with one decaying oscillation, then with two. The driver
records each fit's answer, rebuilds what each fit leaves over (the signal
less the fitted model) in numpy, and finds the frequency at which each
leftover is strongest.

It checks three things the lab relies on:
  - the sum of squares of the driver's leftover equals the objective sel
    reported, so the leftover drawn is the one the fit minimised;
  - the one-mode fit gives the same answer from five different starts;
  - the two-mode fit started with its second frequency at 17 stops at a
    different certified minimum.

Writes, into the output folder:
  chirp.sel                the source the students read
  <name>.witness.txt       what sel printed for each solve (the handout)
  chirp_runs.npz           for the figures: the signal, each fit and its
                           leftover, and each leftover's strength by frequency
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_chirp.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 15 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

SOURCE = """t = linspace(0.0, 12.0, 160)
y[i] = exp(-0.18 * t[i]) * cos(2.6 * t[i])
     + 0.42 * exp(-0.12 * t[i]) * sin(5.1 * t[i])
     + 0.04 * sin(17.0 * t[i])

mode(a, b, d, w)[i] = exp(-d * t[i]) * (a * cos(w * t[i]) + b * sin(w * t[i]))

one = @[a: R, b: R, d: R, w: R] +[i] (y[i] - mode(a, b, d, w)[i])^2
one via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5

two = @[a: R, b: R, d: R, w: R, p: R, q: R, e: R, z: R]
        +[i] (y[i] - mode(a, b, d, w)[i] - mode(p, q, e, z)[i])^2
two via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5, p: 0.0, q: 0.3, e: 0.15, z: 5.0
"""
ONE = "one via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5"
TWO = "two via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5, p: 0.0, q: 0.3, e: 0.15, z: 5.0"
T = np.linspace(0.0, 12.0, 160)
Y = (np.exp(-0.18 * T) * np.cos(2.6 * T) + 0.42 * np.exp(-0.12 * T) * np.sin(5.1 * T)
     + 0.04 * np.sin(17.0 * T))
FREQ = np.linspace(0.5, 25.0, 491)          # every 0.05 rad/s

# (name of the solve, which selection, the line that replaces its strategy line)
SOLVES = [
    ("one", "one", ONE),
    ("one_w1", "one", ONE.replace("w: 2.5", "w: 1.0")),
    ("one_w4", "one", ONE.replace("w: 2.5", "w: 4.0")),
    ("one_w8", "one", ONE.replace("w: 2.5", "w: 8.0")),
    ("one_w17", "one", ONE.replace("w: 2.5", "w: 17.0")),
    ("two", "two", TWO),
    ("two_z17", "two", TWO.replace("z: 5.0", "z: 17.0")),
]

# Pinned: the fitted numbers (three places), the objective (four), the
# root mean square of the leftover (four), the frequency at which the
# leftover is strongest (two), and converged, certified.
EXPECTED = {
    "one": (("1.176", "0.003", "0.216", "2.604"), "4.4677", "0.1671", "5.10", True, True),
    "one_w1": (("1.176", "0.003", "0.216", "2.604"), "4.4677", "0.1671", "5.10", True, True),
    "one_w4": (("1.176", "0.003", "0.216", "2.604"), "4.4677", "0.1671", "5.10", True, True),
    "one_w8": (("1.176", "0.003", "0.216", "2.604"), "4.4677", "0.1671", "5.10", True, True),
    "one_w17": (("1.176", "0.003", "0.216", "2.604"), "4.4677", "0.1671", "5.10", True, True),
    "two": (("1.002", "0.000", "0.180", "2.600", "0.002", "0.420", "0.120", "5.099"),
            "0.1271", "0.0282", "17.00", True, True),
    "two_z17": (("1.174", "0.003", "0.216", "2.604", "-0.012", "0.036", "-0.001", "17.042"),
                "4.3517", "0.1649", "5.10", True, True),
}


def mode(a, b, d, w):
    return np.exp(-d * T) * (a * np.cos(w * T) + b * np.sin(w * T))


def strength(r):
    """How strongly the leftover r swings at each frequency of FREQ."""
    return np.abs(np.exp(-1j * np.outer(FREQ, T)) @ r) / len(T)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "chirp.sel").write_text(SOURCE)
    runs, rows = {"t": T, "y": Y, "freq": FREQ}, []
    for name, which, line in SOLVES:
        given = ONE if which == "one" else TWO
        assert SOURCE.count(given) == 1
        w = sel.Program(SOURCE.replace(given, line), seed=0).run(which)
        v = [float(w[n]) for n in ("abdw" if which == "one" else "abdwpqez")]
        fit = mode(*v[:4]) + (mode(*v[4:]) if len(v) == 8 else 0.0)
        left = Y - fit
        # the leftover drawn is the one the fit minimised
        gap = abs(float(np.sum(left ** 2)) - float(w.objective))
        assert gap < 1e-9, f"{name}: the driver's leftover is not the fit's ({gap})"
        s = strength(left)
        got = (tuple(f"{x:.3f}".replace("-0.000", "0.000") for x in v), f"{float(w.objective):.4f}",
               f"{np.sqrt(np.mean(left ** 2)):.4f}", f"{FREQ[int(np.argmax(s))]:.2f}", w.converged, w.certified)
        assert got == EXPECTED[name], (name, got)
        (out / f"{name}.witness.txt").write_text(f"{line}\n\n{w}\n")
        runs[f"fit_{name}"], runs[f"left_{name}"], runs[f"strength_{name}"] = fit, left, s
        rows.append((name, line, got))
        print(f"{name:8s} objective {got[1]}  leftover rms {got[2]}, strongest at {got[3]} rad/s  converged {got[4]}")
    # the ripple the signal was built with has rms 0.04 / sqrt(2); the two-mode fit leaves that and little else
    assert abs(float(EXPECTED["two"][2]) - 0.04 / np.sqrt(2)) < 2e-4
    np.savez(out / "chirp_runs.npz", **runs)

    table = ["| Solve | Fitted numbers | Objective | Leftover, rms | Leftover strongest at | Converged |",
             "|---|---|---:|---:|---:|---|"]
    for name, line, got in rows:
        table.append(f"| `{name}` | `{', '.join(got[0])}` | {got[1]} | {got[2]} | {got[3]} rad/s | {got[4]} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
