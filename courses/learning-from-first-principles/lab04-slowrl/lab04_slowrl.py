"""Learning from first principles, lab 04 driver: a fall needs a control.

A predictor of the next letter has two ways to look back: a short
window (the last 4 letters) and one block of 4 letters further back,
chosen for it by a router. The text's rule needs both: the next letter
is (the letter 2 back + the letter 10 back) mod 4, nine times in ten.
The router is a table: for each position, how much to read each block.

Two learners take turns for 8 rounds. The predictor trains by Adam
under the router it is given (the sel program). The router is then
moved by reward: tables are sampled from it, scored by the frozen
predictor's loss, and the better-scoring choices made more likely.
That second step is plain numpy here, as in sel's gallery.

The driver runs three arms:
  learned   as above;
  frozen    the router never moves: every allowed block equally;
  given     the router is handed the right block from the start.
and opens each result by position.

Reads:  handouts/slowrl.sel and handouts/duallag.txt next to this
        script (sel's gallery example, unchanged, and its corpus).
Writes, into the output folder:
  learned.witness.txt     the head of what sel printed for the last round
  slowrl_runs.npz         for the figures
  summary.md              the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab04_slowrl.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 3 minutes;
       peak memory about 7 GB.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent / "handouts"
WINDOW, BLOCKS, BLOCK = 24, 6, 4
GROUP, CLIP, ROUTER_RATE, ROUNDS = 16, 0.2, 0.6, 8
CHANCE = float(np.log(4.0))
FLOOR = float(-(0.925 * np.log(0.925) + 3 * 0.025 * np.log(0.025)))
TRAIN_LINE = "fit via adam(0.01, 250) batch 32"

# Pinned, per arm: held-out loss after round 0 and after the last round
# (three places); of the 15 positions that can be solved, how many end
# at chance (above 1.0); the mean loss of the rest (two places); and the
# router's weight on the right block, first and last (three places).
EXPECTED = {
    "frozen": ("1.388", "0.838", 2, "0.37", "0.309", "0.309"),
    "given": ("0.838", "0.741", 0, "0.35", "1.000", "1.000"),
    "learned": ("1.388", "0.834", 2, "0.36", "0.308", "0.413"),
}
# Pinned: the learned arm's spread of rewards over the group, round 0 and
# the largest (five places).
EXPECTED_SPREAD = ("0.00015", "0.20089")


def softmax(z):
    z = z - z.max(axis=-1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=-1, keepdims=True)


def allowed(i):
    """Blocks that end before position i."""
    return [b for b in range(BLOCKS) if (b + 1) * BLOCK - 1 < i]


def right_block(i):
    """The block holding the far letter for the target after position i (9 back from i)."""
    return (i - 9) // BLOCK if i >= 9 else -1


BAR = np.full((WINDOW, BLOCKS), -1e9)
for _i in range(WINDOW):
    for _b in allowed(_i):
        BAR[_i, _b] = 0.0
SOLVABLE = [i for i in range(WINDOW) if i >= 2 * BLOCK and right_block(i) in allowed(i)]


def run_arm(mode, source, seed=0):
    rng = np.random.default_rng(seed)
    scores = np.zeros((WINDOW, BLOCKS))
    if mode == "given":
        for i in SOLVABLE:
            scores[i, right_block(i)] = 50.0
    frozen_predictor = source.replace(TRAIN_LINE, "fit via adam(0.0, 1) batch 32", 1)
    weights, history, report = None, [], ""
    for r in range(ROUNDS):
        router = softmax(scores + BAR)
        # the predictor trains under this router
        p = sel.Program(source, data={"PI": router}, base_dir=str(HERE), seed=seed + r)
        w = p.run("fit", start=weights)
        report = str(w)
        weights = {k: np.asarray(v) for k, v in w.values.items()}
        loss = float(np.asarray(p.eval("loss")))
        by_position = np.asarray(p.eval("ploss"), float)
        assert abs(by_position.mean() - loss) < 1e-5, "the per-position losses do not average to the loss"
        spread = 0.0
        if mode == "learned":
            # the loss at each position with each block forced open, on the predictor as it stands
            field = np.zeros((BLOCKS, WINDOW))
            for b in range(BLOCKS):
                one = np.zeros((WINDOW, BLOCKS))
                one[:, b] = 1.0
                pb = sel.Program(frozen_predictor, data={"PI": one}, base_dir=str(HERE), seed=seed)
                pb.run("fit", start=weights)
                field[b] = np.asarray(pb.eval("ploss"), float)
            # sample whole tables, score them, move toward the better ones
            tables = np.stack([np.array([rng.choice(BLOCKS, p=router[i]) for i in range(WINDOW)]) for _ in range(GROUP)])
            reward = np.array([-np.mean([field[tables[g, i], i] for i in SOLVABLE]) for g in range(GROUP)])
            advantage = (reward - reward.mean()) / (reward.std() + 1e-6)
            step = np.zeros_like(scores)
            for g in range(GROUP):
                for i in SOLVABLE:
                    chose = np.zeros(BLOCKS)
                    chose[tables[g, i]] = 1.0
                    step[i] += min(advantage[g], np.clip(1.0, 1 - CLIP, 1 + CLIP) * advantage[g]) * (chose - router[i])
            scores += ROUTER_RATE * step / GROUP
            spread = float(reward.std())
        after = softmax(scores + BAR)
        on_right = float(np.mean([after[i, right_block(i)] for i in SOLVABLE]))
        history.append((loss, on_right, spread, by_position))
        print(f"  {mode:8s} round {r}: held-out loss {loss:.4f}  router's weight on the right block {on_right:.3f}"
              + (f"  spread of rewards {spread:.5f}" if mode == "learned" else ""), flush=True)
    return history, softmax(scores + BAR), report


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "slowrl.sel").read_text()
    assert source.count(TRAIN_LINE) == 1
    print(f"chance {CHANCE:.3f}; the rule's floor {FLOOR:.3f}; positions that can be solved: {SOLVABLE[0]} to {SOLVABLE[-1]} "
          f"({len(SOLVABLE)} of {WINDOW})")
    got_all, rows, runs = {}, [], {"round": np.arange(ROUNDS, dtype=float), "position": np.arange(WINDOW, dtype=float)}
    spread = ()
    for mode in ("frozen", "given", "learned"):
        history, router, report = run_arm(mode, source)
        final = history[-1][3]
        solvable = final[SOLVABLE]
        stuck = [SOLVABLE[k] for k in range(len(SOLVABLE)) if solvable[k] > 1.0]
        got = (f"{history[0][0]:.3f}", f"{history[-1][0]:.3f}", len(stuck), f"{solvable[solvable <= 1.0].mean():.2f}",
               f"{history[0][1]:.3f}", f"{history[-1][1]:.3f}")
        got_all[mode] = got
        rows.append((mode, got, stuck))
        runs[f"loss_{mode}"] = np.array([h[0] for h in history])
        runs[f"weight_{mode}"] = np.array([h[1] for h in history])
        runs[f"by_position_{mode}"] = final
        runs[f"right_weight_{mode}"] = np.array([router[i, right_block(i)] for i in SOLVABLE])
        if mode == "learned":
            spreads = [h[2] for h in history]
            spread = (f"{spreads[0]:.5f}", f"{max(spreads):.5f}")
            runs["spread"] = np.array(spreads)
            (out / "learned.witness.txt").write_text("learned, last round\n\n" + "\n".join(report.splitlines()[:2]) + "\n")
        print(f"{mode:8s}: held-out loss {got[0]} -> {got[1]}; of {len(SOLVABLE)} solvable positions, at chance: {stuck}; "
              f"the rest at {got[3]}; weight on the right block {got[4]} -> {got[5]}")
    unsolvable = [i for i in range(WINDOW) if i not in SOLVABLE]
    for mode in ("frozen", "given", "learned"):
        assert runs[f"by_position_{mode}"][unsolvable].min() > 1.3, "a position with no far letter in reach did better than chance"
    assert got_all == EXPECTED, got_all
    assert spread == EXPECTED_SPREAD, spread
    runs.update(solvable=np.array(SOLVABLE, dtype=float), floor=np.full(2, FLOOR), chance=np.full(2, CHANCE), span_rounds=np.array([0.0, ROUNDS - 1.0]),
                span_positions=np.array([0.0, WINDOW - 1.0]))
    np.savez(out / "slowrl_runs.npz", **runs)
    table = ["| Arm | Held-out loss, round 0 | After 8 rounds | Solvable positions still at chance, of 15 | Loss at the rest | "
             "Router's weight on the right block, first | Last |", "|---|---:|---:|---|---:|---:|---:|"]
    table += [f"| {mode} | {g[0]} | {g[1]} | {g[2]} ({', '.join(str(i) for i in stuck) or 'none'}) | {g[3]} | {g[4]} | {g[5]} |"
              for mode, g, stuck in rows]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} arms match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
