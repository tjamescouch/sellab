"""Selections and solvers, lab 03 driver: a selection inside a selection.

An inner selection fits five weights to 24 training points, with a
penalty l on their size. An outer selection chooses l so that the fitted
weights predict 60 validation points best. The driver solves the outer
selection as given, from a far start, with the training points in place
of the validation points, and with each half of the validation points.

It also draws on what the students cannot see in class: the weights the
data were made with, and 2000 fresh points from the same recipe.

It checks two things the lab relies on:
  - the inner answer sel reports at the chosen l is the closed-form ridge
    solution in numpy, to 1e-8;
  - the outer objective sel reports is the numpy validation error there.

Writes, into the output folder:
  hypertune.sel            the source the students read
  ridge_data.npz           the data the source reads
  <name>.sel               each variant solved (one or two lines changed)
  <name>.witness.txt       what sel printed for each solve (the handout)
  ridge_runs.npz           for the figures: the error on each set of
                           points as a function of l, and each chosen l
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_bilevel.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 10 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

SOURCE = """Xtr = npz("ridge_data.npz", "Xtr")
ytr = npz("ridge_data.npz", "ytr")
Xva = npz("ridge_data.npz", "Xva")
yva = npz("ridge_data.npz", "yva")

R(l) = @[w: [5]] ||ytr - Xtr w||^2 + l ||w||^2
R via newton

tune = @[l >= 0] ||yva - Xva R(l)||^2
tune via lbfgs
"""
D, NTR, NVA, NTE, NOISE = 5, 24, 60, 2000, 1.5
GRID = np.logspace(-2, 5, 281)

# (name, what changed, [(old text, new text), ...])
VARIANTS = [
    ("tune", "as given", []),
    ("far", "start `l: 100000.0`", [("tune via lbfgs", "tune via lbfgs start l: 100000.0")]),
    ("train", "the training points in the outer selection",
     [("||yva - Xva R(l)||^2", "||ytr - Xtr R(l)||^2")]),
    ("half_a", "the first 30 validation points", [('"Xva")', '"XvaA")'), ('"yva")', '"yvaA")')]),
    ("half_b", "the last 30 validation points", [('"Xva")', '"XvaB")'), ('"yva")', '"yvaB")')]),
]

# Pinned: the chosen l (two places), the outer objective (three),
# converged, certified.
EXPECTED = {
    "tune": ("71.32", "209.693", True, True),
    "far": ("100000.00", "216.762", True, False),
    "train": ("0.00", "30.556", True, True),
    "half_a": ("52.14", "129.553", True, True),
    "half_b": ("140.89", "79.378", True, True),
}
# Pinned: mean squared error on the 2000 fresh points at l = 0, at the l
# chosen as given, and at the best l of GRID, with that l.
FRESH = ("3.443", "2.484", "2.437", "35.5")


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    r = np.random.default_rng(0)
    wt = r.normal(size=D)
    Xtr, Xva, Xte = r.normal(size=(NTR, D)), r.normal(size=(NVA, D)), r.normal(size=(NTE, D))
    ytr = Xtr @ wt + NOISE * r.normal(size=NTR)
    yva = Xva @ wt + NOISE * r.normal(size=NVA)
    yte = Xte @ wt + NOISE * r.normal(size=NTE)
    np.savez(out / "ridge_data.npz", Xtr=Xtr, ytr=ytr, Xva=Xva, yva=yva,
             XvaA=Xva[:30], yvaA=yva[:30], XvaB=Xva[30:], yvaB=yva[30:])

    def ridge(l):
        return np.linalg.solve(Xtr.T @ Xtr + l * np.eye(D), Xtr.T @ ytr)

    def mse(X, y, l):
        return float(np.mean((y - X @ ridge(l)) ** 2))

    sets = {"tune": (Xva, yva), "far": (Xva, yva), "train": (Xtr, ytr),
            "half_a": (Xva[:30], yva[:30]), "half_b": (Xva[30:], yva[30:])}
    runs, rows = {"l": GRID}, []
    for name, what, edits in VARIANTS:
        text = SOURCE
        for old, new in edits:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        path = out / ("hypertune.sel" if name == "tune" else f"{name}.sel")
        path.write_text(text)
        p = sel.load(path)
        w = p.run("tune")
        l = float(np.asarray(w["l"]))
        got = (f"{l:.2f}", f"{float(w.objective):.3f}", w.converged, w.certified)
        assert got == EXPECTED[name], (name, got)
        X, y = sets[name]
        # the inner answer is the ridge solution, and the outer objective is the error it gives
        gap = float(np.max(np.abs(np.asarray(p.eval("R(l)"), float) - ridge(l))))
        assert gap < 1e-8, f"{name}: sel's inner answer is not the ridge solution ({gap})"
        gap = abs(float(w.objective) - len(y) * mse(X, y, l))
        assert gap < 1e-6, f"{name}: sel's outer objective is not the error at its l ({gap})"
        (out / f"{name}.witness.txt").write_text(f"{what}\n\n{w}\n")
        runs[f"chosen_{name}"] = np.array([[l, mse(X, y, l)]])
        rows.append((name, what, got, mse(Xte, yte, l), float(np.linalg.norm(ridge(l) - wt))))
        print(f"{name:7s} l = {got[0]:>10s}  outer objective {got[1]:>8s}  converged {got[2]}, certified {got[3]}")

    for key, (X, y) in (("train", (Xtr, ytr)), ("val", (Xva, yva)), ("half_a", sets["half_a"]),
                        ("half_b", sets["half_b"]), ("fresh", (Xte, yte))):
        runs[f"mse_{key}"] = np.array([mse(X, y, l) for l in GRID])
    best = int(np.argmin(runs["mse_fresh"]))
    fresh = (f"{mse(Xte, yte, 0.0):.3f}", f"{mse(Xte, yte, float(EXPECTED['tune'][0])):.3f}",
             f"{runs['mse_fresh'][best]:.3f}", f"{GRID[best]:.1f}")
    assert fresh == FRESH, fresh
    runs["best_fresh"] = np.array([[GRID[best], runs["mse_fresh"][best]]])
    np.savez(out / "ridge_runs.npz", **runs)

    table = ["| Solve | What changed | Chosen l | Outer objective | Converged | Certified | Error on 2000 fresh points | Distance to the true weights |",
             "|---|---|---:|---:|---|---|---:|---:|"]
    for name, what, got, fr, dist in rows:
        table.append(f"| `{name}` | {what} | {got[0]} | {got[1]} | {got[2]} | {got[3]} | {fr:.3f} | {dist:.3f} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"fresh points: error {fresh[0]} at l = 0, {fresh[1]} at the chosen l, {fresh[2]} at the grid's best, l = {fresh[3]}")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
