"""Circuits and control, lab 04 driver: a small residual next to a saddle.

A damped pendulum is released from rest at an angle. Its whole motion
over 20 time units is one selection: the function, written as a
polynomial of 48 terms, that leaves the least residual in the equation
of motion. The driver compares each answer with a separate integration
of the same equation (fourth-order Runge-Kutta in numpy, 40,000 steps),
and records the residual sel reports, the largest gap to the
integration, and what sel says.

  1. Six release angles, from 0.8 up to 3.14 (straight up is pi), with
     the program as given.
  2. The release at 3.14 again with 64 and 96 terms, and 400 points for
     the integral.
  3. The release at 0.8 with 96 terms and the integral left as it was.

Reads:  handouts/pendulum.sel next to this script (sel's gallery
        example, unchanged).
Writes, into the output folder:
  <name>.witness.txt       what sel printed for each solve (the handout)
  pendulum_runs.npz        for the figures
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab04_pendulum.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 3 minutes.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
DAMPING, SPAN = 0.25, 20.0
T = np.linspace(0.0, SPAN, 401)
# (label, release angle, how the function is represented)
SOLVES = [
    ("release 0.8", 0.8, "cheb(48)"),
    ("release 2.4", 2.4, "cheb(48)"),
    ("release 3.0", 3.0, "cheb(48)"),
    ("release 3.1", 3.1, "cheb(48)"),
    ("release 3.13", 3.13, "cheb(48)"),
    ("release 3.14", 3.14, "cheb(48)"),
    ("release 3.14, 64 terms", 3.14, "cheb(64) quad 400"),
    ("release 3.14, 96 terms", 3.14, "cheb(96) quad 400"),
    ("release 0.8, 96 terms, integral as it was", 0.8, "cheb(96)"),
]

# Pinned: residual and largest gap to the integration (two significant
# figures; only their size where the residual is rounding error),
# converged, certified, and whether sel's note says the
# equation is NOT satisfied, or that the integral is under-resolved.
EXPECTED = {
    "release 0.8": ('2e-11', '7.6e-08', True, True, False, False),
    "release 2.4": ('1.5e-07', '8.6e-06', True, True, False, False),
    "release 3.0": ('1.5e-06', '3.2e-05', True, True, False, False),
    "release 3.1": ('7e-06', '0.0035', True, True, True, False),
    "release 3.13": ('1.4e-05', '0.027', True, True, True, False),
    "release 3.14": ('2.8e-05', '1.2', True, True, True, False),
    "release 3.14, 64 terms": ('1.5e-07', '0.018', True, True, False, False),
    "release 3.14, 96 terms": ('4.8e-12', '1.8e-06', True, True, False, False),
    "release 0.8, 96 terms, integral as it was": ("below 1e-20", "above 0.1", False, False, False, True),
}


def integrate(angle, steps=40000):
    """th'' + c th' + sin(th) = 0 from rest at the given angle."""
    def rate(y):
        return np.array([y[1], -DAMPING * y[1] - np.sin(y[0])])
    h, y, out = SPAN / steps, np.array([angle, 0.0]), [angle]
    for i in range(steps):
        k1 = rate(y); k2 = rate(y + h / 2 * k1); k3 = rate(y + h / 2 * k2); k4 = rate(y + h * k3)
        y = y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if (i + 1) % (steps // (len(T) - 1)) == 0:
            out.append(y[0])
    return np.array(out)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "pendulum.sel").read_text()
    assert source.count("cheb(48)") == 1
    # the integration is itself converged, even next to the top
    assert np.abs(integrate(3.14) - integrate(3.14, 80000)).max() < 1e-9
    runs, rows, got_all = {"t": T}, [], {}
    for label, angle, basis in SOLVES:
        w = sel.Program(source.replace("cheb(48)", basis)).edit(th0=f"th0 = {angle}").run("swing")
        motion = np.asarray(w.fn("th")(T), float)
        truth = integrate(angle)
        note = str(w)
        residual, gap = float(w.objective), float(np.abs(motion - truth).max())
        if residual < 1e-20:
            # rounding error: the digits differ from one sel to the next, so pin only the size
            got = ("below 1e-20", "above 0.1" if gap > 0.1 else f"{gap:.2g}")
        else:
            got = (f"{residual:.2g}", f"{gap:.2g}")
        got = got + (w.converged, w.certified, "NOT satisfied" in note, "under-resolved" in note)
        got_all[label] = got
        key = label.replace("release ", "").replace(", integral as it was", "_thin").replace(", ", "_").replace(" terms", "")
        (out / f"release_{key}.witness.txt").write_text(f"{label}: th0 = {angle}, disc th: {basis}\n\n{w}\n")
        runs[f"solved_{key}"], runs[f"true_{key}"] = motion, truth
        runs[f"gap_{key}"] = np.maximum(np.abs(motion - truth), 1e-12)
        rows.append((label, got))
        print(f"{label:42s} residual {got[0]:>11s}  gap {got[1]:>9s}  converged {got[2]}  certified {got[3]}"
              f"{'  note: NOT satisfied' if got[4] else ''}{'  note: under-resolved' if got[5] else ''}")
    assert got_all == EXPECTED, got_all
    np.savez(out / "pendulum_runs.npz", **runs)
    table = ["| Solve | Residual | Largest gap to the integration | Says | sel's note adds |", "|---|---:|---:|---|---|"]
    for label, g in rows:
        says = ("converged" if g[2] else "NOT converged") + (", certified" if g[3] else "")
        adds = "; ".join(x for x, on in (("equation NOT satisfied", g[4]), ("integral under-resolved", g[5])) if on)
        table.append(f"| {label} | {g[0]} | {g[1]} | {says} | {adds} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
