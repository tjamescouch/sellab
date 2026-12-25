"""Selections and solvers, lab 04 driver: 4225 unknowns and no picture.

A model that predicts the next character of a text from the current one
is a table of 65 by 65 numbers, chosen to minimise the average surprise
(cross-entropy) on the first nine tenths of the text. The driver trains
it with seven step budgets and records the surprise on the training part
and on the held-out tenth.

The landscape cannot be drawn, so the driver measures what stands in for
the picture:
  - the lowest value the objective can approach, found by counting pairs
    of characters, with no solver;
  - how far each trained table's predictions are from the counted ones;
  - the held-out pairs that never occur in the training part.

It checks two things the lab relies on:
  - the driver's own cross-entropy, computed in numpy from the trained
    table and the counts, equals the objective and the held-out loss sel
    reported, to 1e-9;
  - no trained table is below the counted floor.

Writes, into the output folder:
  shakespeare.sel          the source the students read
  fit_<steps>.witness.txt  what sel printed for each budget (the handout)
  hello_runs.npz           for the figures: losses by budget, the floor,
                           and two rows of the table against the counts
  summary.md               the results table

The expected results below are pinned to three decimal places. If sel
changes them, this script fails, and the lab's numbers must be updated
before teaching.

Run:   python3 lab04_hello.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. sel fetches the text
       (tinyshakespeare, about 1.1 MB) the first time and keeps a copy.
       About 20 seconds after that.
"""
import pathlib
import sys

import numpy as np
import sel

SOURCE = """C     = corpus("tinyshakespeare")
V     = vocab(C)
D     = windows(C, 1)
Dtr   = train(D, 0.9)
Dte   = test(D, 0.9)

bigram(v) ? Wt[v, v] = \\c. Wt[c]
model = bigram(V)

fit   = @ E[(x, y) ~ Dtr] xent(model x, y)
fit   via adam(0.05, 3000) batch 1024

loss  = E[(x, y) ~ Dte] xent(model x, y)
"""
GIVEN = "fit   via adam(0.05, 3000) batch 1024"
BUDGETS = [30, 100, 300, 1000, 3000, 10000, 30000]
V = 65

# Pinned: surprise on the training part, on the held-out tenth (three
# places each), and whether the answer claims convergence (None: no claim).
EXPECTED = {
    30: ("2.895", "2.909", None),
    100: ("2.505", "2.530", None),
    300: ("2.469", "2.498", None),
    1000: ("2.461", "2.495", None),
    3000: ("2.461", "2.498", None),
    10000: ("2.460", "2.496", None),
    30000: ("2.460", "2.508", None),
}
# Pinned: the counted floor (four places); pairs in the training part and
# the held-out tenth; held-out pairs absent from the training part, and
# how many distinct pairs those are.
COUNTED = ("2.4519", 1003853, 111539, 187, 23)


def counts(tokens, n):
    c = np.zeros((V, V))
    np.add.at(c, (tokens[:n], tokens[1:n + 1]), 1)
    return c


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    (out / "shakespeare.sel").write_text(SOURCE)
    runs, rows, floor, ctr, cte, ptr = {"budget": np.array(BUDGETS, float)}, [], None, None, None, None
    train, held, gap, far = [], [], [], []
    for n in BUDGETS:
        assert SOURCE.count(GIVEN) == 1
        line = f"fit   via adam(0.05, {n}) batch 1024"
        p = sel.Program(SOURCE.replace(GIVEN, line), seed=0)
        w = p.run("fit")
        if ctr is None:
            # count pairs of characters in each part: the floor needs no solver
            dtr, dte = p.eval("Dtr"), p.eval("Dte")
            assert int(p.eval("V")) == V
            ctr = counts(np.asarray(dtr.tokens), int(dtr.n))
            cte = counts(np.asarray(dte.tokens), int(dte.n))
            seen = ctr > 0
            ptr = ctr / np.maximum(ctr.sum(1, keepdims=True), 1)
            floor = float(-np.sum(ctr[seen] * np.log(ptr[seen])) / ctr.sum())
            unseen = (ctr == 0) & (cte > 0)
            got = (f"{floor:.4f}", int(ctr.sum()), int(cte.sum()), int(cte[unseen].sum()), int(unseen.sum()))
            assert got == COUNTED, got
        (name, table), = w.values.items()
        table = np.asarray(table, float)
        logp = table - np.log(np.exp(table).sum(1, keepdims=True))
        mine_tr = float(-np.sum(ctr * logp) / ctr.sum())
        mine_te = float(-np.sum(cte * logp) / cte.sum())
        sel_te = float(np.asarray(p.eval("loss")))
        assert abs(mine_tr - float(w.objective)) < 1e-9, f"{n}: the driver's training loss is not sel's"
        assert abs(mine_te - sel_te) < 1e-9, f"{n}: the driver's held-out loss is not sel's"
        assert mine_tr >= floor, f"{n}: a trained table is below the counted floor"
        got = (f"{mine_tr:.3f}", f"{mine_te:.3f}", w.converged)
        assert got == EXPECTED[n], (n, got)
        (out / f"fit_{n}.witness.txt").write_text(f"{line}\n\n{w}\nloss = {sel_te:.6g}\n")
        # the surprise on the held-out pairs the training part never showed
        rare = float(-np.sum(cte[unseen] * logp[unseen]) / cte[unseen].sum())
        train.append(mine_tr); held.append(mine_te); gap.append(mine_tr - floor); far.append(rare)
        rows.append((n, got, mine_tr - floor, float(w.grad_norm), rare))
        print(f"{n:6d} steps: training {got[0]}  held-out {got[1]}  above the floor by {mine_tr - floor:.4f}  "
              f"gradient {float(w.grad_norm):.1e}  unseen pairs {rare:.2f}")
        if n == 3000:
            # rows 58 and 55 of the table: the characters after 't' and after 'q'
            for label, ch in (("t", 58), ("q", 55)):
                runs[f"row_{label}_model"] = np.exp(logp[ch])
                runs[f"row_{label}_counted"] = ptr[ch]
                runs[f"row_{label}_n"] = np.array([ctr[ch].sum()])
    runs.update(train=np.array(train), held=np.array(held), gap=np.array(gap), unseen=np.array(far),
                floor=np.full(len(BUDGETS), floor), next=np.arange(V, dtype=float))
    np.savez(out / "hello_runs.npz", **runs)

    table = ["| Steps | Training | Held-out | Above the floor | Gradient norm | Surprise on the 187 unseen pairs | Says |",
             "|---:|---:|---:|---:|---:|---:|---|"]
    for n, got, g, gr, rare in rows:
        table.append(f"| {n} | {got[0]} | {got[1]} | {g:.4f} | {gr:.1e} | {rare:.2f} | ran {n} steps |")
    table.append(f"| counting, no solver | {floor:.4f} | infinite | 0 | | infinite | |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"counted floor {floor:.4f}; {COUNTED[3]} held-out pairs ({COUNTED[4]} distinct) never occur in the training part")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
