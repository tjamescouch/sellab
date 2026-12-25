"""SEL lab 04 driver: one small classifier, two test streams, sixteen builds.

sel trains a 2-4-2 ReLU network on an XOR-like set of 76 points, none of
them within 0.2 of an axis. sel2rtl's slice compiler builds the network at
several word formats and runs it on a stream of inputs; the build checks
the two logits and the class it picks against the float run.

The same network is built on two streams: the 76 training points, and a
41 by 41 grid over the whole input square. The driver records what each
build said and, from the traces, what no report states: how many points
are given the other class, and how far the margin (logit 1 minus logit 0)
is from the float run's.

Writes, into the output folder:
  xor.sel                  the source the students read
  xor_weights.npz          the trained weights W1, b1, W2, b2
  xor_points.npz           the training points X with classes Y, the grid G
  <name>.report.txt        one plain-text report per build (the handout)
  <name>_traces.npz        scaled fixed-point and float outputs per passing
                           build, one entry a point
  xor_maps.npz             for the figures: the training points by class,
                           the grid points given the other class, and the
                           two margins at every grid point
  summary.md               the results table

The expected results below are pinned. If the compiler or the training
changes them, this script fails, and the lab's numbers must be updated
before teaching.

Run:   python3 lab04_xor.py [output_dir]
Needs: sel and sel2rtl importable (pip install -e . in checkouts), or run
       from a sel2rtl checkout root so that ./src is found. numpy.
"""
import contextlib
import io
import pathlib
import sys

import numpy as np
import sel

try:
    from sel2rtl import slice as sl
except ImportError:
    sys.path.insert(0, str(pathlib.Path.cwd() / "src"))
    from sel2rtl import slice as sl

XOR = """xor(x) = [y[0], y[1], top(y)]
  where y = W2 relu(W1 x + b1) + b2
"""

TRAIN = """
lin(n, m) ? W[m, n], b[m] = \\x. W x + b
net = lin(2, 4) >> relu >> lin(4, 2)
D   = data(X, Y)
fit = @ E[(x, y) ~ D] (xent(net x, y) + lam * mean((net x)^2))
fit via lbfgs
acc = E[(x, y) ~ D] (top(net x) = y)
"""

BOUND = 0.5
LOOSE = 5.0
SIDE = 41

# (width, fraction, stream, bound, where it is used in the lab)
BUILDS = [
    (18, 12, "training", BOUND, "in class"),
    (14, 8, "training", BOUND, "in class"),
    (12, 6, "training", BOUND, "in class"),
    (10, 4, "training", BOUND, "in class"),
    (9, 3, "training", BOUND, "in class"),
    (18, 12, "grid", BOUND, "in class"),
    (14, 8, "grid", BOUND, "in class"),
    (12, 6, "grid", BOUND, "in class"),
    (10, 4, "grid", BOUND, "in class"),
    (14, 8, "grid", LOOSE, "in class"),
    (12, 6, "grid", LOOSE, "in class, predicted first"),
    (10, 4, "grid", LOOSE, "in class"),
    (11, 5, "grid", LOOSE, "exit ticket"),
    (16, 10, "grid", BOUND, "hand-back"),
    (9, 3, "grid", LOOSE, "hand-back"),
    (8, 2, "grid", LOOSE, "hand-back"),
]

# Pinned results: ("refused", a phrase from the message) or ("built", the
# larger logit error to three figures, points given the other class, the
# largest margin error to three figures, points whose float margin is no
# larger than that error).
EXPECTED = {
    (18, 12, "training", 0.5): ("built", "0.0023", 0, "0.00453", 0),
    (14, 8, "training", 0.5): ("built", "0.0484", 0, "0.0913", 0),
    (12, 6, "training", 0.5): ("built", "0.132", 0, "0.248", 0),
    (10, 4, "training", 0.5): ("built", "0.437", 0, "0.874", 0),
    (9, 3, "training", 0.5): ("refused", "'y__0' drifts 1.18"),
    (18, 12, "grid", 0.5): ("built", "0.00249", 0, "0.00474", 0),
    (14, 8, "grid", 0.5): ("refused", "'y__2' drifts 1"),
    (12, 6, "grid", 0.5): ("refused", "'y__2' drifts 1"),
    (10, 4, "grid", 0.5): ("refused", "'y__0' drifts 0.547"),
    (14, 8, "grid", 5.0): ("built", "0.0498", 2, "0.0878", 12),
    (12, 6, "grid", 5.0): ("built", "0.174", 10, "0.319", 47),
    (10, 4, "grid", 5.0): ("built", "0.547", 24, "1.09", 156),
    (11, 5, "grid", 5.0): ("built", "0.336", 12, "0.64", 91),
    (16, 10, "grid", 0.5): ("refused", "'y__2' drifts 1"),
    (9, 3, "grid", 5.0): ("built", "1.21", 44, "2.42", 344),
    (8, 2, "grid", 5.0): ("built", "2.2", 85, "4.16", 623),
}


def qname(w, f):
    return f"Q{w - f}.{f}"


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    src = out / "xor.sel"
    src.write_text(XOR)

    rng = np.random.default_rng(7)
    X = rng.uniform(-1.0, 1.0, size=(120, 2))
    X = X[np.min(np.abs(X), axis=1) > 0.2]          # nothing near an axis
    Y = ((X[:, 0] * X[:, 1]) < 0).astype(np.int32)
    p = sel.Program(TRAIN, data={"X": X, "Y": Y, "lam": 1e-3}, seed=0)
    with contextlib.redirect_stdout(io.StringIO()):
        won = p.run("fit")
    assert float(p.eval("acc")) == 1.0
    W1, b1, W2, b2 = (np.asarray(won[k]) for k in ("lin0.W", "lin0.b", "lin1.W", "lin1.b"))
    g = np.linspace(-1, 1, SIDE)
    G = np.array([[a, b] for b in g for a in g])    # row r is x[1] = g[r], column c is x[0] = g[c]
    np.savez(out / "xor_weights.npz", W1=W1, b1=b1, W2=W2, b2=b2)
    np.savez(out / "xor_points.npz", X=X, Y=Y, G=G)

    def net(P):
        return (W2 @ np.maximum(W1 @ P.T + b1[:, None], 0) + b2[:, None]).T

    streams = {"training": X, "grid": G}
    consts = {"W1": W1.tolist(), "b1": b1.tolist(), "W2": W2.tolist(), "b2": b2.tolist()}
    rows, maps = [], {"zero": X[Y == 0], "one": X[Y == 1]}
    for w, f, stream, bound, use in BUILDS:
        P = streams[stream]
        name = f"xor_q{w - f}_{f}_{stream}" + ("_loose" if bound == LOOSE else "")
        sc = {"name": name, "eval": {"expr": "xor(x)", "output": "y"},
              "streams": [{"name": "x", "size": 2}], "constants": consts,
              "format": {"width": w, "fraction": f},
              "float_check": {"call": "xor(x)", "max_error": bound}}
        label = f"{qname(w, f)}, {stream}" + (f", bound {bound:g}" if bound != BOUND else "")
        lines = [f"build: {name}", f"format: {qname(w, f)} ({w} bits, {f} fraction bits)",
                 f"float check: both logits and the class, max_error {bound:g}",
                 f"stream: {len(P)} points, " + ("the training set" if stream == "training"
                                                 else f"a {SIDE} by {SIDE} grid over the input square"), ""]
        fl = net(P)
        fm = fl[:, 1] - fl[:, 0]
        said = io.StringIO()
        try:
            with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                rep = sl.build(src, sc, out, {"x": P.tolist()})
        except Exception as e:  # a refusal is a result
            msg = str(e)
            lines += ["result: REFUSED", f"message: {msg}"]
            pin = ("refused", msg.split(" from the float")[0].split("the fixed-point ")[-1])
            detail, extra = msg.split(";")[0], None
        else:
            with np.load(out / f"{name}_traces.npz") as z:
                chip = np.stack([np.asarray(z[f"y__{i}"]) for i in range(3)], axis=1)
                theirs = np.stack([np.asarray(z[f"float.y__{i}"]) for i in range(2)], axis=1)
            assert np.max(np.abs(theirs - fl)) < 1e-9, f"{label}: the driver's float network is not the compiler's"
            cm = chip[:, 1] - chip[:, 0]
            other = np.round(chip[:, 2]).astype(int) != (fm > 0).astype(int)
            by = rep["max_error_vs_float_by_register"]
            logit = max(by["y__0"], by["y__1"])
            worst = float(np.max(np.abs(cm - fm)))
            could = int(np.sum(np.abs(fm) <= worst))
            # a class can change only where the float margin is no larger than the margin's error
            assert np.all(np.abs(fm[other]) <= np.abs(cm - fm)[other] + 1e-12) and int(other.sum()) <= could, label
            dead = rep.get("constants_below_lsb", [])
            lines += ["result: built",
                      f"max_error_vs_float: logit 0 {by['y__0']:.6g}, logit 1 {by['y__1']:.6g}, class {by['y__2']:g}",
                      "constants that round to zero: " + (", ".join(f"{v:.4f}" for v in dead) if dead else "none"),
                      "", "notes:"]
            notes = [ln for ln in said.getvalue().splitlines() if ln.startswith("note:")]
            lines += notes if notes else ["(none)"]
            pin = ("built", f"{logit:.3g}", int(other.sum()), f"{worst:.3g}", could)
            detail = f"{logit:.2g}"
            extra = (int(other.sum()), worst, could, float(np.min(np.abs(cm))), float(np.min(np.abs(fm))), len(dead))
            if stream == "grid" and bound == LOOSE and f in (4, 6):
                maps[f"other{f}"] = G[other]
                maps[f"chip{f}"], maps["float"] = cm, fm
        (out / f"{name}.report.txt").write_text("\n".join(lines) + "\n")
        assert pin == EXPECTED[(w, f, stream, bound)], (label, pin)
        rows.append((label, w, len(P), pin[0], detail, extra, use))
        print(f"{label:28s} {pin[0]:8s} {detail}")

    np.savez(out / "xor_maps.npz", **maps)
    table = ["| Build | Bits | Points | Result | Larger logit error, or refusal | Given the other class | Largest margin error | Points whose float margin is no larger | Smallest margin: chip, float | Used |",
             "|---|---:|---:|---|---|---:|---:|---:|---|---|"]
    for label, w, n, res, detail, extra, use in rows:
        if extra is None:
            table.append(f"| `{label}` | {w} | {n} | {res} | {detail} |  |  |  |  | {use} |")
        else:
            other, worst, could, cmin, fmin, dead = extra
            table.append(f"| `{label}` | {w} | {n} | {res} | {detail} | {other} | {worst:.2g} | {could} | {cmin:.2g}, {fmin:.2g} | {use} |")
    fl = net(G)
    table += ["", f"weights: W1 {W1.round(3).tolist()}, b1 {b1.round(3).tolist()}, W2 {W2.round(3).tolist()}, b2 {b2.round(3).tolist()}",
              f"float run: logits between {min(net(X).min(), fl.min()):.2f} and {max(net(X).max(), fl.max()):.2f}; "
              f"smallest |margin| on the training points {np.min(np.abs(net(X)[:, 1] - net(X)[:, 0])):.3f}, on the grid {np.min(np.abs(fl[:, 1] - fl[:, 0])):.4f}"]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values, and the driver's float network equals "
          f"every passing build's; reports in {out}/")


if __name__ == "__main__":
    main()
