"""Circuits and control, lab 01 driver: a gate that bounces, a trigger that
remembers, and a solve that got the history wrong.

One slow, noisy ramp drives two inverting gates: a plain one with a
single threshold and a Schmitt trigger, whose threshold moves with its
own output. Each gate's whole output waveform over the cycle is one
selection: the function that leaves the least residual in the gate's
differential equation. The driver solves

  plain             the plain gate
  schmitt, cold     the trigger, from sel's default start
  schmitt, staged   the trigger, started from the plain gate's answer

and compares each waveform with a separate integration of the same
equation (fourth-order Runge-Kutta in numpy, 200,000 steps). For each it
measures the residual, the largest gap to the integration, how many
times the output crosses mid-rail, the highest voltage it reaches, and
the excess travel on each edge (total movement less net movement: zero
for a clean edge).

Reads:  handouts/schmitt.sel next to this script (sel's gallery example,
        unchanged).
Writes, into the output folder:
  <name>.witness.txt       what sel printed for each solve (the handout)
  schmitt_runs.npz         for the figures
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_schmitt.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 20 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
VDD, VREF, GAIN, TAU, BETA = 3.3, 1.65, 9.0, 0.014, 0.22
T = np.linspace(0.0, 1.0, 2001)

# Pinned: residual (two significant figures), largest gap to the
# integration in volts (two places), mid-rail crossings, highest voltage
# (two places), excess travel on the falling and rising edges (one
# place), converged, certified.
EXPECTED = {
    "plain": ("5.9e-05", "0.00", 2, "3.30", "2.0", "2.3", True, True),
    "schmitt, cold": ("0.43", "4.37", 4, "4.37", "0.0", "9.0", False, False),
    "schmitt, staged": ("2.6e-05", "0.01", 2, "3.30", "0.0", "0.0", True, True),
}
# Pinned: the input voltage at the staged trigger's two crossings (two places).
EXPECTED_THRESHOLDS = ("1.89", "1.38")


def vin(t):
    return (0.25 + 2.8 * (1.0 - np.sqrt((2.0 * t - 1.0) ** 2 + 0.004))
            + 0.14 * np.sin(2.0 * np.pi * 15.0 * t) + 0.09 * np.sin(2.0 * np.pi * 23.0 * t + 0.7))


def integrate(beta, steps=200000):
    """The gate's equation, tau v' + v = Vdd s(G (v+ - vin)), stepped from v = Vdd."""
    def rate(t, v):
        vplus = (1.0 - beta) * VREF + beta * v
        return (VDD * 0.5 * (1.0 + np.tanh(GAIN * (vplus - vin(t)))) - v) / TAU
    h, v, out = 1.0 / steps, VDD, [VDD]
    for i in range(steps):
        t = i * h
        k1 = rate(t, v); k2 = rate(t + h / 2, v + h / 2 * k1)
        k3 = rate(t + h / 2, v + h / 2 * k2); k4 = rate(t + h, v + h * k3)
        v += h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        if (i + 1) % (steps // (len(T) - 1)) == 0:
            out.append(v)
    return np.array(out)


def crossings(v):
    return T[np.nonzero(np.diff(np.sign(v - VDD / 2)) != 0)[0]]


def excess(v, lo, hi):
    m = (T >= lo) & (T <= hi)
    return float(np.abs(np.diff(v[m])).sum() - abs(v[m][-1] - v[m][0]))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    prog = sel.load(HERE / "handouts" / "schmitt.sel")
    for name, value in (("Vdd", VDD), ("Vref", VREF), ("G", GAIN), ("tau", TAU), ("beta_s", BETA)):
        assert float(prog.eval(name)) == value, f"the driver's {name} is not the program's"
    truth = {"plain": integrate(0.0), "schmitt": integrate(BETA)}
    # the integration is itself converged: half the steps gives the same waveform
    assert np.abs(integrate(BETA, 100000) - truth["schmitt"]).max() < 1e-6
    plain = prog.run("plain")
    solves = [("plain", "plain", plain),
              ("schmitt, cold", "schmitt", prog.run("schmitt")),
              ("schmitt, staged", "schmitt", prog.run("schmitt", start={"h": np.asarray(plain.values["h"].coefficients)}))]
    runs = {"t": T, "vin": vin(T), "true_plain": truth["plain"], "true_schmitt": truth["schmitt"]}
    rows, got_all = [], {}
    for label, gate, w in solves:
        v = VDD + T * np.asarray(w.fn("h")(T))
        got = (f"{float(w.objective):.2g}", f"{np.abs(v - truth[gate]).max():.2f}", len(crossings(v)),
               f"{v.max():.2f}", f"{excess(v, 0.1, 0.45):.1f}", f"{excess(v, 0.55, 0.9):.1f}", w.converged, w.certified)
        got_all[label] = got
        (out / f"{label.replace(', ', '_')}.witness.txt").write_text(f"{w}\n")
        runs[label.replace(", ", "_")] = v
        rows.append((label, got))
        print(f"{label:16s} residual {got[0]:>8s}  gap {got[1]} V  crossings {got[2]}  highest {got[3]} V  "
              f"excess travel {got[4]}, {got[5]} V  converged {got[6]}  certified {got[7]}")
    assert got_all == EXPECTED, got_all
    staged = runs["schmitt_staged"]
    at = tuple(f"{x:.2f}" for x in vin(crossings(staged)))
    assert at == EXPECTED_THRESHOLDS, at
    hi, lo = (1 - BETA) * VREF + BETA * VDD, (1 - BETA) * VREF
    times = crossings(staged), crossings(runs["plain"])
    print(f"the staged trigger crosses mid-rail at t = {times[0][0]:.4f} and {times[0][1]:.4f}, with the input at {at[0]} V and {at[1]} V")
    print(f"the plain gate first crosses at t = {times[1][0]:.4f} and last at {times[1][-1]:.4f}; the trigger's thresholds at the rails are {hi:.2f} V and {lo:.2f} V")
    np.savez(out / "schmitt_runs.npz", **runs)
    table = ["| Solve | Residual | Largest gap to the integration (V) | Mid-rail crossings | Highest voltage (V) | Excess travel, falling edge (V) | rising edge (V) | Says |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    for label, g in rows:
        says = ("converged" if g[6] else "NOT converged") + (", certified" if g[7] else "")
        table.append(f"| {label} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {g[4]} | {g[5]} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
