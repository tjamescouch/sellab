"""Selections and solvers, lab 00 driver: one landscape, many starts.

One selection (the lowest point of a landscape with several valleys) is
solved again and again. Between solves only the starting point changes,
or the method. The driver records what sel said each time: where it
stopped, the objective there, and what the answer claims about itself.

It then solves from every point of a 21 by 21 grid of starts, with two
methods, and records which answer each start led to.

Writes, into the output folder:
  wells.sel                the source the students read
  <name>.witness.txt       what sel printed for each solve (the handout)
  wells_runs.npz           for the figures: each solve's start and answer,
                           the distinct answers, and for each method the
                           grid starts sorted by the answer they led to
  summary.md               the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_wells.py [output_dir]
Needs: sel importable (pip install -e . in a checkout), numpy. About four
       minutes, nearly all of it the two grids.
"""
import pathlib
import sys

import numpy as np
import sel

WELLS = """V(x, y) = 0.08 * (x^2 + y^2)
        + 0.45 * sin(2.1 * x) * cos(2.1 * y)
        - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2))
        - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2))
        - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2))
        + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))

well = @[x: R, y: R] V(x, y)
well via lbfgs >> newton start x: 1.0, y: 0.8
"""
GIVEN = "well via lbfgs >> newton start x: 1.0, y: 0.8"
BOTH = "lbfgs >> newton"
SIDE = 21

# (start x, start y, method, where it is used in the lab)
SOLVES = [
    (1.0, 0.8, BOTH, "in class"),
    (-1.0, 1.0, BOTH, "in class"),
    (0.0, -1.0, BOTH, "in class"),
    (-3.0, 3.0, BOTH, "in class"),
    (0.0, 0.0, BOTH, "in class, predicted first"),
    (3.0, 3.0, BOTH, "in class"),
    (3.0, 3.0, "newton", "in class"),
    (-3.0, -2.7, "newton", "in class"),
    (1.0, 0.8, "adam(0.05, 400)", "in class"),
    (-0.2, 1.0, BOTH, "exit ticket"),
    (-0.2, 1.0, "newton", "hand-back"),
    (0.6, -0.2, BOTH, "hand-back"),
    (0.6, -0.2, "newton", "hand-back"),
]

# Pinned: where each solve stopped (three places), the objective there
# (four), and what the answer says of itself (converged, certified).
EXPECTED = {
    (1.0, 0.8, "lbfgs >> newton"): ("1.082", "1.100", "-2.0673", True, True),
    (-1.0, 1.0, "lbfgs >> newton"): ("-1.387", "0.912", "-1.6632", True, True),
    (0.0, -1.0, "lbfgs >> newton"): ("0.446", "-1.465", "-1.8962", True, True),
    (-3.0, 3.0, "lbfgs >> newton"): ("-3.774", "3.019", "1.2077", True, True),
    (0.0, 0.0, "lbfgs >> newton"): ("-1.387", "0.912", "-1.6632", True, True),
    (3.0, 3.0, "lbfgs >> newton"): ("1.082", "1.100", "-2.0673", True, True),
    (3.0, 3.0, "newton"): ("-1.387", "0.912", "-1.6632", True, True),
    (-3.0, -2.7, "newton"): ("-3.084", "-2.363", "1.6999", False, False),
    (1.0, 0.8, "adam(0.05, 400)"): ("1.082", "1.100", "-2.0673", None, False),
    (-0.2, 1.0, "lbfgs >> newton"): ("1.082", "1.100", "-2.0673", True, True),
    (-0.2, 1.0, "newton"): ("-1.387", "0.912", "-1.6632", True, True),
    (0.6, -0.2, "lbfgs >> newton"): ("0.446", "-1.465", "-1.8962", True, True),
    (0.6, -0.2, "newton"): ("1.082", "1.100", "-2.0673", True, True),
}
# Pinned: for each method, how many of the 441 grid starts led to each
# answer, deepest answer first; the last entry counts starts that led
# anywhere else.
BASINS = {
    "lbfgs >> newton": [157, 129, 149, 3, 3, 0, 0, 0, 0],
    "newton": [156, 106, 156, 1, 2, 1, 3, 1, 15],
}


def solve(x0, y0, via):
    line = f"well via {via} start x: {x0}, y: {y0}"
    assert WELLS.count(GIVEN) == 1
    return sel.Program(WELLS.replace(GIVEN, line), seed=0).run("well"), line


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "wells.sel").write_text(WELLS)
    rows, runs = [], {}
    for k, (x0, y0, via, use) in enumerate(SOLVES):
        w, line = solve(x0, y0, via)
        x, y, obj = float(w["x"]), float(w["y"]), float(w.objective)
        pin = (f"{x:.3f}", f"{y:.3f}", f"{obj:.4f}", w.converged, w.certified)
        tag = via.split("(")[0].replace(" >> ", "_")
        name = f"well_{k:02d}_{tag}"
        (out / f"{name}.witness.txt").write_text(f"{line}\n\n{w}\n")
        assert pin == EXPECTED[(x0, y0, via)], ((x0, y0, via), pin)
        rows.append((x0, y0, via, x, y, obj, w.converged, w.certified, use))
        runs[f"seg{k}"] = np.array([[x0, y0], [x, y]])
        print(f"start ({x0:5.1f}, {y0:5.1f}) via {via:16s} -> ({x:7.4f}, {y:7.4f})  V = {obj:8.4f}")

    # every start of a grid, two methods
    g = np.linspace(-3, 3, SIDE)
    answers = []          # distinct answers, in order of discovery

    def which(x, y):
        for i, (ax, ay, _) in enumerate(answers):
            if abs(ax - x) < 1e-3 and abs(ay - y) < 1e-3:
                return i
        return None

    raw = {}
    for via in (BOTH, "newton"):
        grid = np.full((SIDE, SIDE), -1)
        for r, y0 in enumerate(g):
            for c, x0 in enumerate(g):
                w, _ = solve(round(float(x0), 3), round(float(y0), 3), via)
                if not (w.converged and w.certified):
                    continue                      # not a certified minimum: counted as "anywhere else"
                x, y = float(w["x"]), float(w["y"])
                i = which(x, y)
                if i is None:
                    answers.append((x, y, float(w.objective)))
                    i = len(answers) - 1
                grid[r, c] = i
        raw[via] = grid
        print(f"grid via {via}: done")
    order = sorted(range(len(answers)), key=lambda i: answers[i][2])       # deepest first
    rank = {old: new for new, old in enumerate(order)}
    found = np.array([answers[i] for i in order])
    runs["answers"] = found
    runs["spots"] = found[:, :2]
    for via, grid in raw.items():
        ranked = np.vectorize(lambda v: rank.get(int(v), len(order)))(grid)
        counts = [int(np.sum(ranked == i)) for i in range(len(order) + 1)]
        key = via.replace(" >> ", "_")
        runs[f"basins_{key}"] = ranked.astype(float)
        # the starts themselves, by where they led: the three valleys, any minimum further out, a saddle
        at = np.array([[x0, y0] for y0 in g for x0 in g]).reshape(SIDE, SIDE, 2)
        for i in range(3):
            runs[f"to{i}_{key}"] = at[ranked == i]
        runs[f"far_{key}"] = at[(ranked >= 3) & (ranked < len(order))]
        runs[f"saddle_{key}"] = at[ranked == len(order)]
        assert counts == BASINS[via], (via, counts)
        raw[via] = counts
    np.savez(out / "wells_runs.npz", **runs)

    table = ["| Start | Method | Stopped at | V there | Converged | Certified | Used |",
             "|---|---|---|---:|---|---|---|"]
    for x0, y0, via, x, y, obj, conv, cert, use in rows:
        table.append(f"| `({x0}, {y0})` | `{via}` | `({x:.3f}, {y:.3f})` | {obj:.4f} | {conv} | {cert} | {use} |")
    table += ["", "| Answer | V there | Starts that led to it, `lbfgs >> newton` | Starts that led to it, `newton` |",
              "|---|---:|---:|---:|"]
    for i, (x, y, obj) in enumerate(found):
        table.append(f"| `({x:.3f}, {y:.3f})` | {obj:.4f} | {raw[BOTH][i]} | {raw['newton'][i]} |")
    table.append(f"| anywhere else, or not a certified minimum |  | {raw[BOTH][-1]} | {raw['newton'][-1]} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves and both grids match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
