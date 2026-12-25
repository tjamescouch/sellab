"""Circuits and control, lab 00 driver: two operating points, and which one you get.

A tunnel diode in series with a resistor and a battery. Its operating
point is a minimum of one function of the diode voltage (the circuit's
co-content), and for a band of battery voltages that function has two
minima. The driver:

  1. solves from nine starting voltages at the battery voltage as given,
     and records which minimum each reaches;
  2. sweeps the battery up from 0.90 to 1.10 and back down in steps of
     0.01, starting each solve from the previous answer, as a circuit
     that is already running would;
  3. at each battery voltage also solves from a low and a high start and
     records the deeper of the two;
  4. integrates the circuit's own equation of motion (a small capacitor
     across the diode) in numpy through the same slow ramp, and checks
     that the sweep in step 2 follows it; and switches the circuit on
     from rest at the battery voltage as given.

Reads:  handouts/tunnel.sel next to this script.
Writes, into the output folder:
  tunnel.sel               the program as given to students
  start_<v0>.witness.txt   what sel printed for three of the starts
  tunnel_runs.npz          for the figures
  summary.md               the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_tunnel.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 10 seconds.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
RB = 10.0
STARTS = [0.0, 0.1, 0.3, 0.45, 0.47, 0.6, 0.75, 1.1, 1.5]
SWEEP = np.round(np.arange(0.90, 1.1001, 0.01), 2)

# Pinned: where each start ends (four places), the value there (six places), converged, certified.
EXPECTED = {
    0.0: ("0.3000", "0.041445", True, True),
    0.1: ("0.3000", "0.041445", True, True),
    0.3: ("0.3000", "0.041445", True, True),
    0.45: ("0.3000", "0.041445", True, True),
    0.47: ("0.7414", "0.040554", True, True),
    0.6: ("0.7414", "0.040554", True, True),
    0.75: ("0.7414", "0.040554", True, True),
    1.1: ("0.7414", "0.040554", True, True),
    1.5: ("0.7414", "0.040554", True, True),
}
# Pinned: the last battery voltage on the low branch going up, the first
# on the low branch going down, the battery voltages at which the two
# minima are equally deep, and the first at which the high one is deeper.
EXPECTED_SWEEP = (1.04, 0.95, (1.0,), 1.01)


def cocontent(v, vb):
    return v ** 4 / 4 - 0.5 * v ** 3 + 0.3 * v ** 2 + (v - vb) ** 2 / (2 * RB)


def current(v):
    """The diode's law: the current it passes at voltage v."""
    return v ** 3 - 1.5 * v ** 2 + 0.6 * v


def solve(source, vb, v0):
    return sel.Program(source).edit(Vb=f"Vb = {vb}", v0=f"v0 = {v0}").run("tunnel")


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "handouts" / "tunnel.sel", out / "tunnel.sel")
    source = (out / "tunnel.sel").read_text()

    # 1. nine starts at the battery voltage as given
    got_all, ends = {}, []
    for v0 in STARTS:
        w = solve(source, 1.02, v0)
        v = float(w["v"])
        assert abs(float(w.objective) - cocontent(v, 1.02)) < 1e-12, "the driver's co-content is not sel's objective"
        # an operating point: the diode's current is the current through the resistor
        assert abs(current(v) - (1.02 - v) / RB) < 1e-8, "not an operating point"
        got = (f"{v:.4f}", f"{float(w.objective):.6f}", w.converged, w.certified)
        got_all[v0] = got
        ends.append(v)
        if v0 in (0.1, 0.47, 1.1):
            (out / f"start_{v0}.witness.txt").write_text(f"{w}\n")
        print(f"start {v0:4.2f}: ends at {got[0]}  value {got[1]}  converged {got[2]}  certified {got[3]}")
    assert got_all == EXPECTED, got_all

    # 2. up and back down, each solve starting from the last answer
    up, down, v = [], [], 0.1
    for vb in SWEEP:
        v = float(solve(source, vb, v)["v"]); up.append(v)
    for vb in SWEEP[::-1]:
        v = float(solve(source, vb, v)["v"]); down.append(v)
    up, down = np.array(up), np.array(down[::-1])

    # 3. the deeper of the two minima at each battery voltage
    deep, ties, zero = [], [], []
    for vb in SWEEP:
        lo, hi = solve(source, vb, 0.0), solve(source, vb, 1.5)
        zero.append(float(lo["v"]))
        if abs(float(lo["v"]) - float(hi["v"])) > 0.1 and abs(float(lo.objective) - float(hi.objective)) < 1e-9:
            ties.append(float(vb))      # two minima of equal depth: drawn on the low one
            deep.append(float(lo["v"]))
        else:
            deep.append(float((lo if float(lo.objective) <= float(hi.objective) else hi)["v"]))
    deep = np.array(deep)

    # 4. the circuit's own motion through the same ramp: C dv/dt = (Vb - v)/Rb - i(v)
    def ramp(order, v):
        trace = []
        for vb in order:
            for _ in range(40000):          # 400 time constants at each step
                v += 0.01 * ((vb - v) / RB - current(v))
            trace.append(v)
        return np.array(trace)
    sim_up = ramp(SWEEP, 0.1)
    sim_down = ramp(SWEEP[::-1], sim_up[-1])[::-1]
    gap = max(np.abs(sim_up - up).max(), np.abs(sim_down - down).max())
    assert gap < 1e-4, f"the sweep does not follow the circuit's own motion ({gap})"
    # switched on from rest at the battery voltage as given, the circuit settles in the low state
    rest = float(ramp([1.02], 0.0)[0])
    assert abs(rest - float(got_all[0.1][0])) < 1e-4, f"switched on from rest the circuit settles at {rest}"
    # a solve from zero gives, at every battery voltage, what the upward sweep gives
    from_zero = float(np.abs(np.array(zero) - up).max())
    assert from_zero < 1e-6, f"a solve from zero differs from the upward sweep ({from_zero})"

    got = (float(SWEEP[up < 0.5].max()), float(SWEEP[down < 0.5].max()), tuple(ties), float(SWEEP[deep > 0.5].min()))
    assert got == EXPECTED_SWEEP, got
    print(f"going up, the low state lasts until battery {got[0]}; coming down, it returns at {got[1]}")
    print(f"the two minima are equally deep at battery {got[2][0]}; from {got[3]} up the high one is deeper")
    print(f"the sweep follows the circuit's own motion to {gap:.0e}; switched on from rest it settles at {rest:.4f}")
    print(f"a solve from zero matches the upward sweep to {from_zero:.0e} at every battery voltage")

    vs = np.linspace(-0.1, 1.1, 241)
    np.savez(out / "tunnel_runs.npz", battery=SWEEP, up=up, down=down, deep=deep, v=vs,
             value_094=cocontent(vs, 0.94), value_102=cocontent(vs, 1.02), value_106=cocontent(vs, 1.06),
             starts=np.array(STARTS), ends=np.array(ends),
             diode_v=vs, diode_i=current(vs), load_i=(1.02 - vs) / RB)
    table = ["| Start | Ends at | Value there | Says |", "|---:|---:|---:|---|"]
    for v0 in STARTS:
        g = got_all[v0]
        table.append(f"| {v0} | {g[0]} | {g[1]} | {'converged' if g[2] else 'NOT converged'}{', certified' if g[3] else ''} |")
    table += ["", "| Battery | Going up | Coming down | The deeper minimum |", "|---:|---:|---:|---:|"]
    for vb, a, b, c in zip(SWEEP, up, down, deep):
        table.append(f"| {vb:.2f} | {a:.4f} | {b:.4f} | {c:.4f} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(STARTS)} starts and the sweep match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
