"""SEL lab 02 driver: one balanced pendulum, fourteen builds.

sel solves a Riccati equation for the gain; sel2rtl's slice compiler puts
the controller and the nonlinear pendulum on one chip. The same program is
built at several word formats while the pendulum is shoved harder and
harder, and the driver records what each build said.

The driver also runs the loop in floating point itself, requires that run
to equal the compiler's own float trace wherever a build passed, and reads
off it the largest value the controller computes BEFORE the actuator's
clip. Every build in the lab is then checked against one rule: it is
built exactly when that value fits the word.

Writes, into the output folder:
  pend.sel                 the source the students read
  <name>.report.txt        one plain-text report per build (the handout)
  <name>_traces.npz        scaled fixed-point and float traces per passing
                           build (index 0 = initial value, length STEPS + 1)
  pend_runs.npz            the float runs for three shoves, the Q7.10 build
                           and the 16-bit integer run that was refused, for
                           the figures
  summary.md               the results table

The expected results below are pinned. If the compiler changes them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_pendulum.py [output_dir]
Needs: sel2rtl importable (pip install -e . in a checkout), or run from a
       checkout root so that ./src is found. numpy.
"""
import contextlib
import io
import pathlib
import sys

import numpy as np

try:
    from sel2rtl import slice as sl
except ImportError:
    sys.path.insert(0, str(pathlib.Path.cwd() / "src"))
    from sel2rtl import slice as sl

PEND = """T = 384
r = 0.5

A  = [[0, 1], [9.81, -0.2]]
At = [[0, 9.81], [1, -0.2]]
B  = [[0], [1]]
Bt = [[0, 1]]
Q  = [[10, 0], [0, 1]]

care = @[l1: R, l2: R, l3: R]
  mean((At P + P A - (P B) (Bt P) / r + Q)^2)
  where P = [[l1 * l1, l1 * l2], [l1 * l2, l2 * l2 + l3 * l3]]
care via lbfgs >> newton start l1: 20.0 start l2: 5.0 start l3: 2.5

pend(d, l1, l2, l3) = th
  where th[t: 0..T] = th[t-1] + om[t-1] / 32
        om[t: 0..T] = om[t-1] + (9.81 * sin(th[t-1]) - 0.2 * om[t-1] + d[t-1] + relu(16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - relu(0 - 16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - 16) / 32
        u[t: 0..T] = 0.0 * u[t-1] + relu(16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - relu(0 - 16 - l1 * l2 / r * th[t-1] - (l2 * l2 + l3 * l3) / r * om[t-1]) - 16
        th[0] = 0.6
        om[0] = 0
        u[0] = 0
"""

STEPS = 385          # clocks; the shove starts at clock FREE and lasts TICKS
FREE, TICKS = 256, 8
BOUND = 0.3
RELEASE = 0.6

# (width, fraction, shove torque, release angle, where it is used in the lab)
BUILDS = [
    (16, 10, 0, 0.6, "in class"),
    (16, 10, 10, 0.6, "in class"),
    (16, 10, 20, 0.6, "in class"),
    (18, 12, 20, 0.6, "in class"),
    (17, 10, 20, 0.6, "in class"),
    (16, 10, 14, 0.6, "in class"),
    (16, 10, 15, 0.6, "in class"),
    (17, 10, 30, 0.6, "in class, predicted first"),
    (17, 10, 40, 0.6, "in class"),
    (18, 10, 50, 0.6, "exit ticket"),
    (18, 10, 60, 0.6, "hand-back"),
    (24, 13, 60, 0.6, "hand-back"),
    (16, 10, 0, 0.77, "hand-back"),
    (16, 10, 0, 0.78, "hand-back"),
]

# Pinned results: ("refused", a phrase from the message) or ("built", the
# error against the float run in th to three figures); then the largest
# value before the clip in the float run, to two places.
EXPECTED = {
    (16, 10, 0, 0.6): ("built", "0.00394", "28.35"),
    (16, 10, 10, 0.6): ("built", "0.00426", "28.35"),
    (16, 10, 20, 0.6): ("refused", "'th' drifts 1.16", "39.83"),
    (18, 12, 20, 0.6): ("refused", "'th' drifts 1.16", "39.83"),
    (17, 10, 20, 0.6): ("built", "0.00394", "39.83"),
    (16, 10, 14, 0.6): ("built", "0.00396", "31.65"),
    (16, 10, 15, 0.6): ("refused", "'th' drifts 1.15", "32.77"),
    (17, 10, 30, 0.6): ("built", "0.00502", "63.89"),
    (17, 10, 40, 0.6): ("refused", "'th' drifts 1.57", "99.34"),
    (18, 10, 50, 0.6): ("built", "0.00742", "127.81"),
    (18, 10, 60, 0.6): ("refused", "'th' drifts 27.6", "154.20"),
    (24, 13, 60, 0.6): ("built", "0.00471", "154.20"),
    (16, 10, 0, 0.77): ("built", "0.00439", "31.86"),
    (16, 10, 0, 0.78): ("refused", "'th' drifts 1.16", "32.06"),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def shove(torque):
    d = np.zeros(STEPS)
    d[FREE:FREE + TICKS] = torque
    return d


def float_run(d, k1, k2, angle):
    """The loop in floating point: th, om, u and the value before the clip,
    each STEPS + 1 long with the starting value in front."""
    th, om, u, pre = [angle], [0.0], [0.0], [0.0]
    for t in range(len(d)):
        v = k1 * th[-1] + k2 * om[-1]
        clipped = max(16 - v, 0.0) - max(-16 - v, 0.0) - 16
        th_next = th[-1] + om[-1] / 32
        om_next = om[-1] + (9.81 * np.sin(th[-1]) - 0.2 * om[-1] + d[t] + clipped) / 32
        pre.append(-v)
        th.append(th_next), om.append(om_next), u.append(clipped)
    return np.array(th), np.array(om), np.array(u), np.array(pre)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    rows, runs, gains = [], {}, None
    for w, f, torque, angle, use in BUILDS:
        tag = f"_a{round(angle * 100)}" if angle != RELEASE else ""
        name = f"pend_q{w - f}_{f}_s{torque}{tag}"
        src = out / ("pend.sel" if angle == RELEASE else f"pend{tag}.sel")
        assert PEND.count("th[0] = 0.6") == 1
        src.write_text(PEND.replace("th[0] = 0.6", f"th[0] = {angle}"))
        sc = {"name": name, "function": "pend", "streams": ["d"],
              "format": {"width": w, "fraction": f},
              "solve": {"target": "care", "data": [], "bind": {"l1": "l1", "l2": "l2", "l3": "l3"}},
              "float_check": {"call": "pend(d, {l1}, {l2}, {l3})", "register": "th", "max_error": BOUND}}
        d = shove(torque)
        label = (qname(w, f) + (f", shove {torque}" if torque else ", no shove")
                 + (f", released at {angle}" if angle != RELEASE else ""))
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"float check: register th, max_error {BOUND}",
                 f"released at {angle} rad; " + (f"shoved with torque {torque} for clocks {FREE} to {FREE + TICKS - 1}"
                                                  if torque else "not shoved"),
                 f"clocks: {STEPS}", ""]
        said = io.StringIO()
        key = (w, f, torque, angle)
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, {"d": d.tolist()})
        except Exception as e:  # a refusal is a result
            rep, msg = None, str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            got = ("refused", msg.split(" from the float")[0].split("the fixed-point ")[-1])
            detail = msg.split(";")[0]
        else:
            c = rep["solved_constants"]
            gains = (c["l1"] * c["l2"] / 0.5, (c["l2"] ** 2 + c["l3"] ** 2) / 0.5)
            err = rep["max_error_vs_float"]
            st = rep.get("stalled", {})
            lines += ["result: built",
                      f"max_error_vs_sel: {rep['max_error_vs_sel']:.6g}  (bound {rep['error_bound']})",
                      "max_error_vs_float: " + ", ".join(f"{k} {v:.6g}" for k, v in err.items()),
                      "stalled: " + (", ".join(f"{k} at clock {v['last_change_clock']}" for k, v in st.items())
                                     if st else "none"),
                      "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines() if ln.startswith("note:")]
            lines += notes if notes else ["(none)"]
            got = ("built", f"{err['th']:.3g}")
            detail = f"{err['th']:.2g}"
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        rows.append([key, label, name, rep, got, detail, use])
        print(f"{label:34s} {got[0]:8s} {detail}")

    # the driver's float run must BE the compiler's, wherever there is one
    assert gains is not None
    k1, k2 = gains
    for row in rows:
        (w, f, torque, angle), label, name, rep, got, detail, use = row
        th, om, u, pre = float_run(shove(torque), k1, k2, angle)
        if rep is not None:
            with np.load(out / f"{name}_traces.npz") as z:
                for reg, mine in (("th", th), ("om", om), ("u", u)):
                    gap = float(np.max(np.abs(np.asarray(z[f"float.{reg}"]) - mine)))
                    assert gap < 1e-9, f"{label}: the driver's float run is not the compiler's ({reg}, {gap})"
        peak = float(np.max(np.abs(pre) + 16))       # |-16 - v| or |16 - v|, whichever is larger
        top = 2.0 ** (w - f - 1)
        # the lab's rule, on every build
        assert (peak < top) == (got[0] == "built"), (label, peak, top, got)
        pin = (got[0], got[1], f"{peak:.2f}")
        assert pin == EXPECTED[(w, f, torque, angle)], (label, pin)
        row.append(peak)
        if angle == RELEASE and torque in (10, 20, 30):
            runs[f"fth{torque}"], runs[f"fom{torque}"], runs[f"fu{torque}"] = th, om, u

    # what the refused 16-bit word would have done with the shove of 20
    with np.load(out / "pend_q7_10_s20_traces.npz") as z:
        runs["bth20"], runs["bu20"] = np.asarray(z["th"]), np.asarray(z["u"])
    consts = {"l1": None, "l2": None, "l3": None}
    for row in rows:
        if row[3] is not None:
            consts = row[3]["solved_constants"]
            break
    graph = sl.read_function(PEND, "pend", ["d"], consts, 16, 10, "pend_q6_10_s20")
    ref = {k: np.array(v) / 1024.0 for k, v in sl.reference_run(graph, {"d": shove(20).tolist()}).items()}
    runs["wth20"] = np.concatenate([[round(RELEASE * 1024) / 1024], ref["th"]])
    runs["wu20"] = np.concatenate([[0.0], ref["u"]])
    drift = float(np.max(np.abs(runs["wth20"] - runs["fth20"])))
    refused = [r for r in rows if r[0] == (16, 10, 20, RELEASE)][0]
    assert f"drifts {drift:.3g}" in refused[4][1], (drift, refused[4])   # the run that was refused is this run
    # the cause, not only the symptom: the 16-bit run's torque first goes
    # wrong on the clock after the float run's value before the clip first
    # leaves the word
    before = -16 - k1 * runs["fth20"] - k2 * runs["fom20"]
    leaves = int(np.argmax(before < -32))
    wrong = int(np.argmax(np.abs(runs["wu20"] - runs["fu20"]) > 1))
    assert before.min() < -32 and wrong == leaves + 1, (leaves, wrong)
    np.savez(out / "pend_runs.npz", **runs)

    table = ["| Build | Bits | Range | Result | Error vs float in `th`, or refusal | Largest value before the clip (float run) | Used |",
             "|---|---:|---|---|---|---:|---|"]
    for (w, f, torque, angle), label, name, rep, got, detail, use, peak in rows:
        m = w - f
        table.append(f"| `{label}` | {w} | `[-{2 ** (m - 1)}, {2 ** (m - 1)})` | {got[0]} | {detail} | {peak:.2f} | {use} |")
    table += ["", f"gain: K = [{k1:.4f}, {k2:.4f}]",
              f"the refused Q6.10 run under the shove of 20: th ends at {runs['wth20'][-1]:.4f}, "
              f"largest |u| {np.max(np.abs(runs['wu20'])):.2f}, u at clocks {FREE + 1} to {FREE + 8}: "
              + ", ".join(f"{v:.2f}" for v in runs["wu20"][FREE + 1:FREE + 9]),
              f"the float run's value before the clip first leaves Q6 at clock {leaves} ({before[leaves]:.2f}); "
              f"the 16-bit run's u first differs at clock {wrong} ({runs['wu20'][wrong]:.2f} against {runs['fu20'][wrong]:.2f})",
              f"the float run under the same shove: u at the same clocks: "
              + ", ".join(f"{v:.2f}" for v in runs["fu20"][FREE + 1:FREE + 9])]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values, the driver's float run equals every "
          f"passing build's, and every build obeys the rule; reports in {out}/")


if __name__ == "__main__":
    main()
