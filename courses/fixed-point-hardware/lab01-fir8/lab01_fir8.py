"""SEL lab 01 driver: one solved 8-tap FIR filter, twelve builds.

sel solves the eight taps against a measured response; sel2rtl's slice
compiler bakes them into the datapath as constants. The same program is
built at each word format and the driver records what the build said:
refused (and why), or built, with its error against the float run.

For every build that passes, the driver also re-computes the hardware's
output with its own integer model (taps and samples rounded to the word,
each product rounded to nearest) and requires it to equal the compiler's
trace bit for bit. With the model established, it splits the error into
its three sources: rounding the samples, rounding the taps, rounding the
products.

Writes, into the output folder:
  fir.sel                  the source the students read
  fir_data.npz             the stream x and the measured response target
  <name>.report.txt        one plain-text report per build (the handout)
  <name>_traces.npz        scaled fixed-point and float traces per passing
                           build (index 0 = initial value, length T + 1)
  summary.md               the results tables

The expected results below are pinned. If the compiler changes them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_fir8.py [output_dir]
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

FIR = """T = 300
K = 7

fir(x, h) = y
  where y[t: 0..T] = 0.0 * y[t-1] + (+[i: 0..K] (h[i] * x[t-1-i]))
        y[0] = 0

fit = @[h: [8]] (+[t] ((target[t] - fir(x, h)[t])^2)) / T
fit via lbfgs
"""

# the "measured system": the taps the fit is expected to recover
TRUE = [0.08, 0.15, 0.22, 0.26, 0.22, 0.15, 0.08, 0.03]
STEPS = 301
BOUND = 0.02
LOOSE = 0.25

# (width, fraction, bound, stream, where it is used in the lab)
BUILDS = [
    (9, 8, BOUND, "quiet", "in class"),
    (8, 6, BOUND, "quiet", "in class"),
    (10, 8, BOUND, "quiet", "in class"),
    (12, 10, BOUND, "quiet", "in class"),
    (16, 10, BOUND, "quiet", "in class"),
    (16, 10, BOUND, "loud", "in class"),
    (14, 12, BOUND, "quiet", "in class, predicted first"),
    (6, 4, LOOSE, "quiet", "in class"),
    (9, 7, BOUND, "quiet", "exit ticket"),
    (16, 14, BOUND, "quiet", "hand-back"),
    (20, 16, BOUND, "quiet", "hand-back"),
    (5, 3, LOOSE, "quiet", "hand-back"),
]

# Pinned results: ("refused", a phrase from the message), or
# ("built", error against the float run to three figures, the taps as the
# integers the datapath multiplies by).
EXPECTED = {
    (9, 8, "quiet"): ("refused", "does not fit"),
    (8, 6, "quiet"): ("refused", "drifts 0.0373"),
    (10, 8, "quiet"): ("built", "0.0103", [20, 38, 56, 67, 56, 38, 20, 8]),
    (12, 10, "quiet"): ("built", "0.00257", [82, 154, 225, 266, 225, 154, 82, 31]),
    (16, 10, "quiet"): ("built", "0.00257", [82, 154, 225, 266, 225, 154, 82, 31]),
    (16, 10, "loud"): ("refused", "cyclically"),
    (14, 12, "quiet"): ("built", "0.000715", [328, 614, 901, 1065, 901, 614, 328, 123]),
    (6, 4, "quiet"): ("built", "0.193", [1, 2, 4, 4, 4, 2, 1, 0]),
    (9, 7, "quiet"): ("refused", "drifts 0.0231"),
    (16, 14, "quiet"): ("built", "0.00018", [1311, 2458, 3604, 4260, 3604, 2458, 1311, 492]),
    (20, 16, "quiet"): ("built", "3.32e-05", [5243, 9830, 14418, 17039, 14418, 9830, 5243, 1966]),
    (5, 3, "quiet"): ("refused", "drifts 0.358"),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def streams():
    rng = np.random.default_rng(3)
    h = np.array(TRUE)
    x = rng.uniform(-1, 1, STEPS)
    x[-8:] = 0.0                      # the silence the deep lags require
    target = np.zeros(STEPS)
    for t in range(STEPS):
        target[t] = sum(h[i] * (x[t - 1 - i] if t - 1 - i >= 0 else 0.0) for i in range(8))
    loud = x.copy()
    loud[-1] = 0.5
    return x, target, loud


def model(x, h, f, *, round_x=True, round_h=True, round_products=True):
    """The filter's output in units of one LSB, T + 1 values from y[0] = 0.

    With all three roundings on, this is the datapath: integers throughout,
    each product rounded to nearest by adding half an LSB and shifting.
    """
    one = 1 << f
    xs = np.round(x * one) if round_x else x * one
    hs = np.round(h * one) if round_h else h * one
    y = np.zeros(len(x) + 1)
    for t in range(1, len(x) + 1):
        acc = 0.0
        for i in range(8):
            j = t - 1 - i
            if j < 0:
                continue
            p = hs[i] * xs[j]
            acc += np.floor((p + one / 2) / one) if round_products else p / one
        y[t] = acc
    return y


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    src = out / "fir.sel"
    src.write_text(FIR)
    x, target, loud = streams()
    np.savez(out / "fir_data.npz", x=x, target=target)
    rows, parts = [], []
    for w, f, bound, stream, use in BUILDS:
        name = f"fir8_q{w - f}_{f}" + ("_loud" if stream == "loud" else "")
        sc = {"name": name, "function": "fir", "streams": ["x"],
              "format": {"width": w, "fraction": f},
              "solve": {"target": "fit", "data": ["x", "target"], "bind": {"h": "h"}},
              "float_check": {"call": "fir(x, {h})", "register": "y", "max_error": bound}}
        data = {"x": (loud if stream == "loud" else x).tolist(), "target": target.tolist()}
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"float check: register y, max_error {bound}",
                 f"stream: {STEPS} samples" + (", last sample 0.5" if stream == "loud" else ", last 8 samples zero"), ""]
        said = io.StringIO()
        key = (w, f, stream)
        want = EXPECTED[key]
        label = qname(w, f) + (", loud tail" if stream == "loud" else "") + (f", bound {bound}" if bound != BOUND else "")
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, data)
        except Exception as e:  # a refusal is a result
            msg = str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            assert want[0] == "refused" and want[1] in msg, (label, msg)
            rows.append((label, w, f"2^-{f}", "refused", msg.split(";")[0].split(":")[0], "", use))
        else:
            h = np.array(rep["solved_constants"]["h"])
            fit_err = float(np.max(np.abs(h - np.array(TRUE))))
            assert fit_err < 1e-6, fit_err            # the solve is not what varies
            err = rep["max_error_vs_float"]["y"]
            ints = [int(v) for v in np.round(h * (1 << f))]
            assert want[0] == "built" and f"{err:.3g}" == want[1] and ints == want[2], (label, err, ints)
            # the driver's own model of the datapath must BE the datapath
            with np.load(out / f"{name}_traces.npz") as z:
                hw, fl = np.asarray(z["y"]), np.asarray(z["float.y"])
            lsb = 2.0 ** -f
            mine = model(x, h, f)
            assert np.array_equal(np.round(hw / lsb), mine), f"{label}: the driver's integer model is not the build's trace"
            exact = model(x, h, f, round_x=False, round_h=False, round_products=False)
            assert np.max(np.abs(exact * lsb - fl)) < 1e-9, label
            a = float(np.max(np.abs(model(x, h, f, round_h=False, round_products=False) - exact)))
            b = float(np.max(np.abs(model(x, h, f, round_products=False) - exact)))
            c = float(np.max(np.abs(mine - exact)))
            dead = [i for i, v in enumerate(ints) if v == 0]
            parts.append((label, f"2^-{f}", a, b, c, " ".join(str(v) for v in ints)))
            lines += ["result: built",
                      f"max_error_vs_sel: {rep['max_error_vs_sel']:.6g}  (bound {rep['error_bound']})",
                      f"max_error_vs_float: {err:.6g}  ({c:.2f} LSB)",
                      "solved taps h: " + ", ".join(f"{v:.6f}" for v in h),
                      f"taps in the datapath (times 2^-{f}): " + ", ".join(str(v) for v in ints),
                      "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines() if ln.startswith("note:")]
            lines += notes if notes else ["(none)"]
            rows.append((label, w, f"2^-{f}", "built", f"{err:.2g} ({c:.1f} LSB)",
                         ", ".join(f"h[{i}]" for i in dead) if dead else "none", use))
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        print(f"{label:22s} {rows[-1][3]:8s} {rows[-1][4]}")

    table = ["| Build | Bits | LSB | Result | Error vs float in `y`, or refusal | Taps that became zero | Used |",
             "|---|---:|---:|---|---|---|---|"]
    for label, w, lsb, res, detail, dead, use in rows:
        table.append(f"| `{label}` | {w} | `{lsb}` | {res} | {detail} | {dead} | {use} |")
    table += ["", "| Build | LSB | Samples rounded | and taps rounded | and products rounded (the hardware) | Taps in the datapath |",
              "|---|---:|---:|---:|---:|---|"]
    for label, lsb, a, b, c, ints in parts:
        table.append(f"| `{label}` | `{lsb}` | {a:.2f} LSB | {b:.2f} LSB | {c:.2f} LSB | {ints} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values, and the driver's model "
          f"equals every passing build's trace; reports in {out}/")


if __name__ == "__main__":
    main()
