"""Learning from first principles, lab 00 driver: a model you can read.

A Kolmogorov-Arnold network with three edges, each a learnable curve:
one for each of the two inputs, added, and one applied to the sum. It
is trained on 600 samples of exp(sin(pi x) + y^2). Because each edge is
a curve of one variable, the trained model can be drawn and read.

The driver trains it seven ways and reads each result:
  * as written, and from three other starting points;
  * from a start of all zeros;
  * with 3 and with 5 terms per edge in place of 9.
For each: the training loss, the error on 400 points the training never
saw, the error on those points pushed outside the training range, and
how well the two inner edges match the parts of the formula (sin(pi x)
and y^2) up to a shift and a scale.

Every number after training is computed here in numpy from the learned
coefficients, with the driver's own forward pass.

Reads:  handouts/kan.sel next to this script (sel's gallery example
        without its picture lines).
Writes, into the output folder:
  <run>.witness.txt   what sel printed for three of the runs
  kan_runs.npz        for the figures
  summary.md          the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_kan.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 20 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
S = np.linspace(-1.0, 1.0, 401)
START_A = "cos(2 * m + 3 * i + 1)"
START_B = "cos(3 * m + 1)"
RUNS = [("as written", {}),
        ("start 2", {START_A: "cos(2 * m + 3 * i + 1.5)", START_B: "cos(3 * m + 1.5)"}),
        ("start 3", {START_A: "cos(2 * m + 3 * i + 3)", START_B: "cos(3 * m + 3)"}),
        ("start 4", {START_A: "cos(2 * m + 3 * i + 5)", START_B: "cos(3 * m + 5)"}),
        ("start at zero", {"0.3 * cos(2 * m + 3 * i + 1) / (1 + m)": "0 * m", "0.3 * cos(3 * m + 1) / (1 + m)": "0 * m"}),
        ("5 terms", {"K = 9": "K = 5"}),
        ("3 terms", {"K = 9": "K = 3"})]
KEEP = {"as written", "start at zero", "3 terms"}

# Pinned: training loss, error on unseen points inside the range, error
# on the same points scaled by 1.5 (two significant figures each), the
# match of each inner edge to its part of the formula (R squared, three
# places), converged.
EXPECTED = {
    "as written": ("1.6e-06", "2.2e-06", "1.2", "1.000", "1.000", True),
    "start 2": ("1.6e-06", "2.2e-06", "1.9", "1.000", "1.000", True),
    "start 3": ("1.6e-06", "2.1e-06", "1.2", "1.000", "1.000", True),
    "start 4": ("1.6e-06", "2.2e-06", "1.9", "1.000", "1.000", True),
    "start at zero": ("1.9", "2.2", "23", "0.000", "0.000", True),
    "5 terms": ("0.0017", "0.0016", "3.1", "0.998", "0.999", True),
    "3 terms": ("0.082", "0.075", "12", "0.560", "0.980", True),
}


def samples(count, offset=0):
    """The program's own sampler: points in the square from -1 to 1."""
    r = np.arange(count)[:, None] + offset
    i = np.arange(2)[None, :]
    s = np.sin(12.9898 * r + 78.233 * i + 1) * 43758.5453
    return 2 * (s - np.floor(s)) - 1


def target(X):
    return np.exp(np.sin(np.pi * X[:, 0]) + X[:, 1] ** 2)


def edge(c, s):
    """One learned edge: a Chebyshev series read at tanh of its input."""
    m = np.arange(c.shape[-1])
    return np.cos(m[None, :] * np.arccos(np.clip(np.tanh(s)[:, None], -1, 1))) @ c


def forward(A, B, X):
    return edge(B[0, 0], edge(A[0, 0], X[:, 0]) + edge(A[0, 1], X[:, 1]))


def affine_match(f, g):
    """R squared of the best a*g + b against f, and (a, b)."""
    M = np.stack([g, np.ones_like(g)], axis=1)
    coef, *_ = np.linalg.lstsq(M, f, rcond=None)
    spread = f.var()
    return (1.0 - (f - M @ coef).var() / spread if spread > 1e-20 else 0.0), coef


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "kan.sel").read_text()
    train, unseen = samples(600), samples(400, offset=10_000)
    spread = float(target(train).var())
    scales = np.linspace(0.5, 2.0, 31)
    got_all, rows, runs = {}, [], {"s": S, "scales": scales, "sin": np.sin(np.pi * S), "square": S ** 2}
    for label, edits in RUNS:
        text = source
        for old, new in edits.items():
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        w = sel.Program(text).run("kan")
        A, B = np.asarray(w["A"], float), np.asarray(w["B"], float)
        own = float(np.mean((forward(A, B, train) - target(train)) ** 2))
        penalty = 1e-9 * float((A ** 2).sum() + (B ** 2).sum())
        assert abs(own + penalty - float(w.objective)) < 1e-8, (
            f"{label}: the driver's network is not sel's ({own + penalty} against {float(w.objective)})")
        inside = float(np.mean((forward(A, B, unseen) - target(unseen)) ** 2))
        outside = float(np.mean((forward(A, B, 1.5 * unseen) - target(1.5 * unseen)) ** 2))
        e0, e1 = edge(A[0, 0], S), edge(A[0, 1], S)
        (r0, c0), (r1, c1) = affine_match(e0, np.sin(np.pi * S)), affine_match(e1, S ** 2)
        got = (f"{own:.2g}", f"{inside:.2g}", f"{outside:.2g}", f"{r0:.3f}", f"{r1:.3f}", w.converged)
        got_all[label] = got
        rows.append((label, got, w.certified, c0, c1, float(np.abs(A).max()), float(np.abs(B).max())))
        key = label.replace(" ", "_")
        runs[f"edge_x_{key}"], runs[f"edge_y_{key}"] = e0, e1
        inner = edge(A[0, 0], train[:, 0]) + edge(A[0, 1], train[:, 1])
        t = np.linspace(inner.min(), inner.max(), 401)
        runs[f"outer_t_{key}"], runs[f"outer_{key}"] = t, edge(B[0, 0], t)
        runs[f"by_scale_{key}"] = np.array([np.mean((forward(A, B, k * unseen) - target(k * unseen)) ** 2) for k in scales])
        if label in KEEP:
            (out / f"{key}.witness.txt").write_text(f"{label}\n\n{w}\n")
        print(f"{label:14s}: training loss {got[0]:>8s}  unseen, inside {got[1]:>8s}  unseen, 1.5x outside {got[2]:>6s}  "
              f"edge of x ~ sin {got[3]} (scale {c0[0]:+.3f})  edge of y ~ square {got[4]} (scale {c1[0]:+.3f})  "
              f"largest coefficient {max(np.abs(A).max(), np.abs(B).max()):.3g}  "
              f"{'converged' if got[5] else 'NOT converged'}{', certified' if w.certified else ''}")
    print(f"the spread (variance) of the training targets is {spread:.3f}")
    assert got_all == EXPECTED, got_all
    np.savez(out / "kan_runs.npz", **runs)
    table = ["| Run | Training loss | Error on unseen points, inside | Same points, 1.5 times further out | Edge of x matches sin(pi x) | Edge of y matches y^2 | Says |",
             "|---|---:|---:|---:|---:|---:|---|"]
    for label, g, certified, *_ in rows:
        table.append(f"| {label} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {g[4]} | "
                     f"{'converged' if g[5] else 'NOT converged'}{', certified' if certified else ''} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} runs match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
