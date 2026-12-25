"""SEL lab 03 driver: one learner on a chip, thirteen builds.

The program is gradient descent on a four-weight linear predictor, one
step per clock: the registers ARE the weights, and nothing is solved in
software. The weights it is learning are swapped for another set halfway
through the stream. The same program is built at several word formats and
three step sizes, and the driver records what each build said.

A build is checked against the same learner in floating point. The driver
also measures the thing the build does not: how far the weights are from
the ones being learned, for the chip and for the float run. It runs the
learner in floating point itself and requires that run to equal the
compiler's float trace wherever a build passed.

Writes, into the output folder:
  learn.sel                the source the students read
  lms_data.npz             the stream x (601 by 4) and the targets yt
  <name>.report.txt        one plain-text report per build (the handout)
  <name>_traces.npz        scaled fixed-point and float traces per passing
                           build (index 0 = initial value, length STEPS + 1)
  lms_runs.npz             the first weight's trace in several builds, and
                           the value it is learning, for the figures
  summary.md               the results table

The expected results below are pinned. If the compiler changes them, this
script fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_lms4.py [output_dir]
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

LEARN = """N = 600

learn(x, yt, lr) = w
  where w[t: 0..N] = w[t-1] - lr * (((w[t-1] . x[t-1]) - yt[t-1]) * x[t-1])
        w[0] = [0.0, 0.0, 0.0, 0.0]
"""

STEPS = 601
FLIP = 300                       # the weights being learned change here
FIRST = np.array([0.6, -0.3, 0.2, -0.5])
SECOND = np.array([-0.4, 0.7, -0.2, 0.3])
BOUND = 0.005

# (width, fraction, step size, where it is used in the lab)
BUILDS = [
    (24, 16, 0.05, "in class"),
    (14, 10, 0.05, "in class"),
    (16, 12, 0.05, "in class"),
    (24, 16, 0.01, "in class, predicted first"),
    (24, 16, 0.2, "in class"),
    (12, 8, 0.2, "in class"),
    (14, 10, 0.2, "in class"),
    (16, 12, 0.2, "in class"),
    (18, 14, 0.2, "in class"),
    (16, 12, 0.01, "exit ticket"),
    (14, 10, 0.01, "hand-back"),
    (18, 14, 0.01, "hand-back"),
    (12, 8, 0.05, "hand-back"),
]

# Pinned results: ("refused", a phrase from the message) or ("built", the
# largest error against the float run over the four weights, to three
# figures); then how far the weights are from the first set at the flip,
# for the chip (None if refused) and for the float run, to three figures.
EXPECTED = {
    (24, 16, 0.05): ("built", "8.22e-05", "0.00553", "0.00556"),
    (14, 10, 0.05): ("refused", "'w__1' drifts 0.005", None, "0.00556"),
    (16, 12, 0.05): ("built", "0.00133", "0.00576", "0.00556"),
    (24, 16, 0.01): ("built", "0.000165", "0.233", "0.233"),
    (24, 16, 0.2): ("built", "4.34e-05", "9.16e-06", "1.03e-08"),
    (12, 8, 0.2): ("refused", "'w__0' drifts 0.00856", None, "1.03e-08"),
    (14, 10, 0.2): ("built", "0.00244", "0.00137", "1.03e-08"),
    (16, 12, 0.2): ("built", "0.000578", "0.000244", "1.03e-08"),
    (18, 14, 0.2): ("built", "0.000187", "4.88e-05", "1.03e-08"),
    (16, 12, 0.01): ("built", "0.00195", "0.231", "0.233"),
    (14, 10, 0.01): ("refused", "'w__0' drifts 0.0104", None, "0.233"),
    (18, 14, 0.01): ("built", "0.000674", "0.233", "0.233"),
    (12, 8, 0.05): ("refused", "'w__0' drifts 0.0134", None, "0.00556"),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def streams():
    rng = np.random.default_rng(11)
    x = rng.uniform(-1, 1, (STEPS, 4))
    learned = np.where(np.arange(STEPS)[:, None] < FLIP, FIRST, SECOND)
    return x, (learned * x).sum(axis=1)


def float_run(x, yt, lr):
    """The learner in floating point: STEPS + 1 rows of four weights."""
    w = np.zeros((len(x) + 1, 4))
    for t in range(len(x)):
        w[t + 1] = w[t] - lr * ((w[t] @ x[t]) - yt[t]) * x[t]
    return w


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    src = out / "learn.sel"
    src.write_text(LEARN)
    x, yt = streams()
    np.savez(out / "lms_data.npz", x=x, yt=yt)
    aim = np.where(np.arange(STEPS + 1)[:, None] <= FLIP, FIRST, SECOND)   # what row t should hold
    rows, runs = [], {"aim": aim[:, 0].copy()}
    for w, f, lr, use in BUILDS:
        name = f"lms4_q{w - f}_{f}_lr{round(lr * 100):02d}"
        sc = {"name": name, "function": "learn", "streams": [{"name": "x", "size": 4}, "yt"],
              "constants": {"lr": lr}, "format": {"width": w, "fraction": f},
              "float_check": {"call": "learn(x, yt, {lr})", "register": "w__0", "max_error": BOUND}}
        label = f"{qname(w, f)}, step {lr}"
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"step size lr: {lr}", f"float check: the weights, max_error {BOUND}",
                 f"clocks: {STEPS}; the weights being learned change at clock {FLIP}", ""]
        mine = float_run(x, yt, lr)
        far_float = float(np.max(np.abs(mine[FLIP] - FIRST)))
        said = io.StringIO()
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, {"x": x.tolist(), "yt": yt.tolist()})
        except Exception as e:  # a refusal is a result
            msg = str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            pin = ("refused", msg.split(" from the float")[0].split("the fixed-point ")[-1], None, f"{far_float:.3g}")
            detail, far_chip, end_chip = msg.split(";")[0], None, None
        else:
            with np.load(out / f"{name}_traces.npz") as z:
                chip = np.stack([np.asarray(z[f"w__{i}"]) for i in range(4)], axis=1)
                theirs = np.stack([np.asarray(z[f"float.w__{i}"]) for i in range(4)], axis=1)
            gap = float(np.max(np.abs(theirs - mine)))
            assert gap < 1e-9, f"{label}: the driver's float run is not the compiler's ({gap})"
            err = max(rep["max_error_vs_float"].values())
            far_chip = float(np.max(np.abs(chip[FLIP] - FIRST)))
            end_chip = float(np.max(np.abs(chip[-1] - SECOND)))
            growing = sorted(rep.get("error_trend", {}).get("growing", {}))
            lines += ["result: built",
                      "max_error_vs_float: " + ", ".join(f"{k} {v:.6g}" for k, v in rep["max_error_vs_float"].items()),
                      "weights at the last clock: " + ", ".join(f"{v:.6f}" for v in chip[-1]),
                      "growing: " + (", ".join(growing) if growing else "none"), "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines() if ln.startswith("note:")]
            lines += notes if notes else ["(none)"]
            pin = ("built", f"{err:.3g}", f"{far_chip:.3g}", f"{far_float:.3g}")
            detail = f"{err:.2g}"
            tag = f"{f}_{round(lr * 100):02d}"
            runs[f"c{tag}"] = chip[:, 0]
            if f == 16:
                runs[f"f{round(lr * 100):02d}"] = mine[:, 0]
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        assert pin == EXPECTED[(w, f, lr)], (label, pin)
        rows.append((label, w, pin[0], detail, far_chip, far_float, end_chip,
                     float(np.max(np.abs(mine[-1] - SECOND))), use))
        print(f"{label:22s} {pin[0]:8s} {detail}")

    np.savez(out / "lms_runs.npz", **runs)
    table = ["| Build | Bits | Result | Error vs float, or refusal | Chip to the first weights, at the flip | Float run to the first weights, at the flip | Chip to the second weights, at the end | Float run, at the end | Used |",
             "|---|---:|---|---|---:|---:|---:|---:|---|"]

    def cell(v):
        return "" if v is None else f"{v:.2g}"
    for label, w, res, detail, far_chip, far_float, end_chip, end_float, use in rows:
        table.append(f"| `{label}` | {w} | {res} | {detail} | {cell(far_chip)} | {cell(far_float)} | {cell(end_chip)} | {cell(end_float)} | {use} |")
    table += ["", "what a pencil predicts for the float run at the flip, 0.6 * (1 - lr / 3)^300: "
              + ", ".join(f"lr {lr}: {0.6 * (1 - lr / 3) ** 300:.2g}" for lr in (0.2, 0.05, 0.01))]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values, and the driver's float run equals "
          f"every passing build's; reports in {out}/")


if __name__ == "__main__":
    main()
