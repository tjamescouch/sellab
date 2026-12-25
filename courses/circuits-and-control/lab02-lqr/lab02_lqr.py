"""Circuits and control, lab 02 driver: an optimal plan, and the actuator you did not mention.

A cart (position and velocity, a force as the control) must be brought
from position 1 to rest at the origin in 40 steps, paying for being away
from the origin and for the force used. The whole plan, 40 forces, is
one selection. The driver:

  1. solves the plan as given, and checks it against the textbook
     route (the backward Riccati recursion, in numpy);
  2. applies that plan through an actuator that can deliver at most a
     force of 2 (and of 1), by clipping it;
  3. applies the Riccati feedback law through the same actuator, so
     that each force is computed from where the cart actually is;
  4. solves the selection again with the limit written in as a
     constraint.

Every cost is measured by the same numpy simulation of the cart, and the
driver asserts that this simulation reproduces sel's objective for each
solve to 1e-9.

Reads:  handouts/lqr.sel and handouts/lqr_bounded.sel next to this script.
Writes, into the output folder:
  the two programs, <name>.witness.txt for each solve (the handout),
  lqr_runs.npz (for the figures) and summary.md (the results table).

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_lqr.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 5 seconds.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
H = 40
A = np.array([[1.0, 0.1], [0.0, 1.0]])
B = np.array([0.005, 0.1])
Q, QF, R = np.diag([10.0, 1.0]), np.diag([50.0, 10.0]), 0.5
X0 = np.array([1.0, 0.0])
LIMITS = [2.0, 1.0]

# Pinned: cost (four places), largest force (two places), final position
# and velocity (four places), and for solves converged and certified.
EXPECTED = {
    "the plan as given": ('69.2179', '3.79', '-0.0000', '0.0048', True, True),
    "the plan, clipped at 2": ('234.9268', '2.00', '0.9311', '0.2419', None, None),
    "the feedback law, clipped at 2": ('72.5079', '2.00', '-0.0004', '0.0057', None, None),
    "a plan solved with the limit 2 written in": ('72.5079', '2.00', '-0.0004', '0.0057', True, True),
    "the plan, clipped at 1": ('783.0644', '1.00', '1.9409', '0.5032', None, None),
    "the feedback law, clipped at 1": ('85.7382', '1.00', '-0.0018', '0.0081', None, None),
    "a plan solved with the limit 1 written in": ('85.7382', '1.00', '-0.0018', '0.0081', True, True),
}


def simulate(force):
    """Roll the cart forward. force(t, x) gives the force at step t in state x."""
    x, cost, xs, us = X0.copy(), 0.0, [X0.copy()], []
    for t in range(H):
        u = float(force(t, x))
        x = A @ x + B * u
        cost += x @ Q @ x + R * u * u
        xs.append(x.copy()); us.append(u)
    return cost + x @ QF @ x, np.array(xs), np.array(us)


def riccati():
    """The feedback gains, by the backward recursion: u[t] = -K[t] x[t]."""
    P, gains = QF.copy(), [None] * H
    for t in reversed(range(H)):
        S = Q + P
        gains[t] = (B @ S @ A) / (R + B @ S @ B)
        P = A.T @ S @ A - np.outer(A.T @ S @ B, gains[t])
    return gains


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    for name in ("lqr.sel", "lqr_bounded.sel"):
        shutil.copy(HERE / "handouts" / name, out / name)
    rows, runs, got_all = [], {"step": np.arange(H + 1.0), "force_step": np.arange(float(H))}, {}

    def record(label, key, cost, xs, us, w=None):
        got = (f"{cost:.4f}", f"{np.abs(us).max():.2f}", f"{xs[-1][0]:.4f}", f"{xs[-1][1]:.4f}",
               None if w is None else w.converged, None if w is None else w.certified)
        got_all[label] = got
        runs[f"pos_{key}"], runs[f"force_{key}"] = xs[:, 0], us
        rows.append((label, got))
        print(f"{label:44s} cost {got[0]:>9s}  largest force {got[1]}  ends at position {got[2]}, velocity {got[3]}"
              + ("" if w is None else f"  converged {got[4]}  certified {got[5]}"))

    w = sel.load(out / "lqr.sel").run("lqr")
    plan = np.asarray(w["u"], float).ravel()
    cost, xs, us = simulate(lambda t, x: plan[t])
    assert abs(cost - float(w.objective)) < 1e-9 * cost, "the driver's cart is not sel's"
    (out / "plan.witness.txt").write_text(f"{w}\n")
    record("the plan as given", "plan", cost, xs, us, w)
    gains = riccati()
    fcost, fxs, fus = simulate(lambda t, x: -gains[t] @ x)
    assert np.abs(fus - plan).max() < 1e-9, "the plan is not the Riccati solution"
    for lim in LIMITS:
        tag = f"{lim:g}"
        record(f"the plan, clipped at {tag}", f"clipped_{tag}", *simulate(lambda t, x: np.clip(plan[t], -lim, lim)))
        record(f"the feedback law, clipped at {tag}", f"feedback_{tag}",
               *simulate(lambda t, x: np.clip(-gains[t] @ x, -lim, lim)))
        wb = sel.load(out / "lqr_bounded.sel").edit(umax=f"umax = {lim}").run("lqr")
        ub = np.asarray(wb["u"], float).ravel()
        cost, xs, us = simulate(lambda t, x: ub[t])
        assert abs(cost - float(wb.objective)) < 1e-9 * cost, "the driver's cart is not sel's"
        assert np.abs(ub).max() <= lim + 1e-6, "the bounded plan exceeds its limit"
        (out / f"bounded_{tag}.witness.txt").write_text(f"{wb}\n")
        record(f"a plan solved with the limit {tag} written in", f"bounded_{tag}", cost, xs, us, wb)
        runs[f"at_limit_{tag}"] = np.array(float((np.abs(ub) > lim - 1e-6).sum()))
        same = float(np.abs(runs[f"force_feedback_{tag}"] - ub).max())
        assert same < 1e-6, f"the clipped feedback law and the bounded plan differ ({same})"
        print(f"    {int(runs[f'at_limit_{tag}'])} of its 40 forces are at the limit; "
              f"the clipped feedback law applies the same forces to {same:.0e}")
    assert got_all == EXPECTED, got_all
    np.savez(out / "lqr_runs.npz", **runs)
    table = ["| What was applied | Cost | Largest force | Final position | Final velocity | Says |", "|---|---:|---:|---:|---:|---|"]
    for label, g in rows:
        says = "" if g[4] is None else ("converged" if g[4] else "NOT converged") + (", certified" if g[5] else "")
        table.append(f"| {label} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
