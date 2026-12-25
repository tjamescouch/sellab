"""Selections and solvers, lab 01 driver: three rules, one valley, a budget.

One selection (the lowest point of a curved valley with a single minimum
at (1, 1)) is solved by three update rules written in the program itself:
plain descent, momentum, and a step along the sign of the gradient. Each
runs a fixed number of steps. The driver records where each stood when
its steps ran out, at four budgets, and what the answer said of itself.

It also checks three things the lab relies on:
  - each rule's path, written out as a recurrence in the same program,
    ends where the solver's answer is (the rule is the whole method);
  - the sign rule's path ends in a loop of six steps through four points,
    so that its four budgets (each two more than a multiple of six) leave
    it at one point, and five steps more leave it at a worse one;
  - lbfgs, which stops when it has arrived, reports converged.

Writes, into the output folder:
  optimizers.sel           the source the students read
  <name>.witness.txt       what sel printed for each solve (the handout)
  optimizers_runs.npz      for the figures: the objective and the gradient
                           norm where each rule stood at each budget, and
                           the last 40 points of the sign rule's path
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_optimizers.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 15 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

SOURCE = """p0 = [-1.5, 1.8]

lo(p) = (1 - p[0])^2 + 100 (p[1] - p[0]^2)^2
g(p)  = '[p] lo(p)

gd(x, gr)     = x - 0.0015 gr
mom(x, gr, m) = (x - 0.0015 (0.95 m + gr), 0.95 m + gr)
sgn(x, gr, m) = (x - 0.01 sign(0.9 m + gr), 0.9 m + gr)

fit = @[p: [2]] lo(p)
fit via rule(mom) steps 500 start p: p0

xg[k: 0..500] = xg[k-1] - 0.0015 g(xg[k-1])
xg[0] = p0

xm[k: 0..500] = xm[k-1] - 0.0015 (0.95 mm[k-1] + g(xm[k-1]))
mm[k: 0..500] = 0.95 mm[k-1] + g(xm[k-1])
xm[0] = p0
mm[0] = [0.0, 0.0]

xs[k: 0..500] = xs[k-1] - 0.01 sign(0.9 ms[k-1] + g(xs[k-1]))
ms[k: 0..500] = 0.9 ms[k-1] + g(xs[k-1])
xs[0] = p0
ms[0] = [0.0, 0.0]

picture = xm
"""
GIVEN = "fit via rule(mom) steps 500 start p: p0"
RULES = [("gd", "plain descent", "xg"), ("mom", "momentum", "xm"), ("sgn", "sign of the gradient", "xs")]
BUDGETS = [500, 2000, 8000, 32000]

# Pinned: where the rule stood (three places), the objective and the
# gradient norm there (two significant figures), and whether the answer
# claims convergence (None: it makes no claim).
EXPECTED = {
    ("gd", 500): ("-0.436", "0.197", "2.1e+00", "2.2e+00", None),
    ("gd", 2000): ("0.825", "0.679", "3.1e-02", "1.8e-01", None),
    ("gd", 8000): ("0.996", "0.993", "1.4e-05", "3.3e-03", None),
    ("gd", 32000): ("1.000", "1.000", "4.4e-18", "1.9e-09", None),
    ("mom", 500): ("1.000", "1.000", "7.4e-10", "1.2e-03", None),
    ("mom", 2000): ("1.000", "1.000", "0", "2.0e-13", None),
    ("mom", 8000): ("1.000", "1.000", "0", "2.0e-13", None),
    ("mom", 32000): ("1.000", "1.000", "0", "9.9e-14", None),
    ("sgn", 500): ("0.740", "0.560", "8.3e-02", "4.9e+00", None),
    ("sgn", 2000): ("0.740", "0.560", "8.3e-02", "4.9e+00", None),
    ("sgn", 8000): ("0.740", "0.560", "8.3e-02", "4.9e+00", None),
    ("sgn", 32000): ("0.740", "0.560", "8.3e-02", "4.9e+00", None),
    ("sgn", 505): ("0.730", "0.570", "2.1e-01", "1.4e+01", None),
    ("lbfgs", 0): ("1.000", "1.000", "0", "9.9e-10", True),
}
# Pinned: the four points the sign rule's path loops through at its end.
LOOP = [(0.73, 0.57), (0.74, 0.56), (0.75, 0.55), (0.76, 0.54)]


def lo(q):
    return (1 - q[0]) ** 2 + 100 * (q[1] - q[0] ** 2) ** 2


def solve(via):
    assert SOURCE.count(GIVEN) == 1
    line = f"fit via {via} start p: p0"
    return sel.Program(SOURCE.replace(GIVEN, line), seed=0).run("fit"), line


def pin(w):
    p, obj = np.asarray(w["p"], float), float(w.objective)
    # below 1e-20 the objective is rounding and nothing else
    return (f"{p[0]:.3f}", f"{p[1]:.3f}", "0" if obj < 1e-20 else f"{obj:.1e}",
            f"{float(w.grad_norm):.1e}", w.converged)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "optimizers.sel").write_text(SOURCE)
    paths = sel.Program(SOURCE, seed=0)
    runs, rows = {}, []
    for rule, words, path in RULES:
        objs, grads = [], []
        for n in BUDGETS:
            w, line = solve(f"rule({rule}) steps {n}")
            got = pin(w)
            assert got == EXPECTED[(rule, n)], ((rule, n), got)
            (out / f"fit_{rule}_{n}.witness.txt").write_text(f"{line}\n\n{w}\n")
            objs.append(float(w.objective)); grads.append(float(w.grad_norm))
            rows.append((f"`rule({rule})`, {words}", n, got))
            print(f"{words:22s} {n:6d} steps: stood at ({got[0]}, {got[1]})  lo = {got[2]:8s} gradient {got[3]}")
            if n == 500:
                # the rule is the whole method: its recurrence, written out, ends in the same place
                end = np.asarray(paths.eval(path), float)[-1]
                gap = float(np.max(np.abs(end - np.asarray(w["p"], float))))
                assert gap < 1e-12, f"{rule}: the recurrence {path} does not end where the solver's answer is ({gap})"
        runs[f"lo_{rule}"] = np.array(objs)
        runs[f"grad_{rule}"] = np.array(grads)
    runs["budget"] = np.array(BUDGETS, float)

    # the sign rule: its path ends in a loop of six steps through four points. The four
    # budgets are each two more than a multiple of six, so they catch it at one point of
    # the loop; 505 steps catch it at another.
    assert {n % 6 for n in BUDGETS} == {2}
    w, line = solve("rule(sgn) steps 505")
    got = pin(w)
    assert got == EXPECTED[("sgn", 505)], got
    (out / "fit_sgn_505.witness.txt").write_text(f"{line}\n\n{w}\n")
    rows.append(("`rule(sgn)`, sign of the gradient", 505, got))
    print(f"{'sign of the gradient':22s} {505:6d} steps: stood at ({got[0]}, {got[1]})  lo = {got[2]:8s} gradient {got[3]}")
    xs = np.asarray(paths.eval("xs"), float)
    tail = sorted({(round(float(a), 6), round(float(b), 6)) for a, b in xs[-100:]})
    assert tail == LOOP, tail
    assert np.allclose(xs[-12:-6], xs[-6:], atol=1e-9), "the sign rule's last twelve points are not two turns of one loop"
    runs["loop"] = xs[-40:]
    runs["loop_lo"] = np.array([lo(q) for q in xs[-40:]])

    w, line = solve("lbfgs")
    got = pin(w)
    assert got == EXPECTED[("lbfgs", 0)], got
    assert w.certified is True
    (out / "fit_lbfgs.witness.txt").write_text(f"{line}\n\n{w}\n")
    print(f"{'lbfgs':22s}               stood at ({got[0]}, {got[1]})  lo = {got[2]:8s} gradient {got[3]}  converged")
    np.savez(out / "optimizers_runs.npz", **runs)

    table = ["| Rule | Steps | Stood at | lo there | Gradient norm there | Says |", "|---|---:|---|---:|---:|---|"]
    for name, n, got in rows:
        table.append(f"| {name} | {n} | `({got[0]}, {got[1]})` | {got[2]} | {got[3]} | ran {n} steps |")
    table.append(f"| `lbfgs` | its own | `({got[0]}, {got[1]})` | {got[2]} | {got[3]} | converged |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows) + 1} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
