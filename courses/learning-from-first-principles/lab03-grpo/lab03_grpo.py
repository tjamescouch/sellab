"""Learning from first principles, lab 03 driver: one reward, thirty-two learners.

A policy learns, by trial and reward, which of 16 answers is right for
each of 32 prompts. Each round it tries 8 answers per prompt (a group),
sees which were rewarded, and moves toward them; a penalty of weight
0.04 holds it near where it started. The headline is one number, the
average reward. The driver opens it:

  * per prompt: the probability the final policy gives the right answer;
  * over time: that probability for single prompts, round by round;
  * four variants: as written, no penalty, a penalty ten times smaller,
    and groups of 16.

Reads:  handouts/grpo.sel next to this script (sel's gallery example,
        without its closing picture line). The task (which answer is
        right for which prompt) is built here from a fixed seed, as
        sel's gallery builds it.
Writes, into the output folder:
  grpo_runs.npz    for the figures
  summary.md       the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_grpo.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
PROMPTS, ANSWERS, ROUNDS = 32, 16, 40
SEEDS = (0, 1, 2, 3)
VARIANTS = [("as written", {}), ("no penalty", {"b": 0.0}), ("penalty / 10", {"b": 0.004}), ("groups of 16", {"G": 16})]
LEARNED = 0.2          # a prompt counts as learned if its right answer ends above this

# Pinned, per variant and seed: final reward (three places), prompts not
# learned, and the median probability of the right answer among the rest.
EXPECTED = {
    ("as written", 0): ("0.701", 3, "0.79"),
    ("as written", 1): ("0.709", 4, "0.80"),
    ("as written", 2): ("0.742", 1, "0.78"),
    ("as written", 3): ("0.714", 3, "0.80"),
    ("no penalty", 0): ("0.979", 0, "0.98"),
    ("no penalty", 1): ("0.980", 0, "0.98"),
    ("no penalty", 2): ("0.978", 0, "0.98"),
    ("no penalty", 3): ("0.980", 0, "0.98"),
    ("penalty / 10", 0): ("0.781", 3, "0.87"),
    ("penalty / 10", 1): ("0.803", 2, "0.87"),
    ("penalty / 10", 2): ("0.823", 1, "0.85"),
    ("penalty / 10", 3): ("0.788", 3, "0.87"),
    ("groups of 16", 0): ("0.879", 0, "0.88"),
    ("groups of 16", 1): ("0.883", 0, "0.89"),
    ("groups of 16", 2): ("0.888", 0, "0.89"),
    ("groups of 16", 3): ("0.883", 0, "0.88"),
}
# Pinned, for seed 0: the prompt followed, how many of its 40 rounds
# moved it up by 0.01 or more as written, and in how many of the 41
# iterates the as-written and penalty / 10 runs agree to 0.005.
EXPECTED_TRACE = (30, 16, 41)


def task():
    r = np.random.default_rng(100)
    reward = np.zeros((PROMPTS, ANSWERS))
    reward[np.arange(PROMPTS), r.integers(0, ANSWERS, size=PROMPTS)] = 1.0
    return dict(r=reward, cs=np.arange(PROMPTS), C=PROMPTS, K=ANSWERS, G=8, e=0.2, b=0.04,
                W0=np.zeros((PROMPTS, ANSWERS)))


def train(source, data, seed):
    """Reward by round, and the probability of the right answer [round, prompt]."""
    p = sel.Program(source, data=data, seed=seed)
    curve = np.asarray(p.eval("curve"), float)
    W = np.asarray(p.eval("th"), float)
    policy = np.exp(W - W.max(axis=2, keepdims=True))
    policy /= policy.sum(axis=2, keepdims=True)
    right = policy[:, np.arange(PROMPTS), np.argmax(data["r"], axis=1)]
    assert np.allclose(right.mean(axis=1), curve, atol=1e-9), "the reward is not the mean probability of the right answer"
    assert abs(curve[0] - 1.0 / ANSWERS) < 1e-9, "the starting policy is not uniform"
    return curve, right


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "grpo.sel").read_text()
    chance = {g: 1 - (1 - 1 / ANSWERS) ** g for g in (8, 16)}
    print(f"at the start, the chance a group contains the right answer: {chance[8]:.3f} with 8, {chance[16]:.3f} with 16")
    got_all, rows, runs, first = {}, [], {"round": np.arange(ROUNDS + 1, dtype=float), "rank": np.arange(1.0, PROMPTS + 1)}, {}
    for label, edits in VARIANTS:
        key = label.replace(" / ", "_over_").replace(" ", "_")
        for seed in SEEDS:
            data = task()
            data.update(edits)
            curve, right = train(source, data, seed)
            final = right[-1]
            low = final < LEARNED
            got = (f"{curve[-1]:.3f}", int(low.sum()), f"{np.median(final[~low]):.2f}")
            got_all[(label, seed)] = got
            rows.append((label, seed, got))
            if seed == 0:
                first[label] = right
                runs[f"reward_{key}"] = curve
                runs[f"final_{key}"] = np.sort(final)
            print(f"{label:13s} seed {seed}: reward {got[0]}  not learned {got[1]:2d}  the rest at {got[2]}")
    base, tenth, free = first["as written"], first["penalty / 10"], first["no penalty"]
    stuck = int(np.argmin(base.max(axis=0)))                    # the prompt that never got furthest
    best = int(np.argmax(base[-1]))
    ups = int((np.diff(base[:, stuck]) >= 0.01).sum())
    agree = int((np.abs(base[:, stuck] - tenth[:, stuck]) < 0.005).sum())
    falls_free = int((np.diff(free, axis=0) < -1e-9).sum())
    assert falls_free == 0, "with no penalty a probability fell"
    trace = (stuck, ups, agree)
    print(f"seed 0, prompt {stuck}: never above {base[:, stuck].max():.3f}; moved up by 0.01 or more in {ups} of {ROUNDS} rounds; "
          f"as written and penalty / 10 agree to 0.005 at {agree} of {ROUNDS + 1} iterates; with no penalty, no probability ever fell")
    runs.update(trace_stuck=base[:, stuck], trace_stuck_tenth=tenth[:, stuck], trace_stuck_free=free[:, stuck], trace_best=base[:, best],
                start=np.full(2, 1.0 / ANSWERS), span=np.array([0.0, ROUNDS]))
    assert got_all == EXPECTED, got_all
    assert trace == EXPECTED_TRACE, trace
    np.savez(out / "grpo_runs.npz", **runs)
    table = ["| Variant | Seed | Final reward | Prompts not learned, of 32 | Right answer's probability in the rest (median) |", "|---|---:|---:|---:|---:|"]
    table += [f"| {label} | {seed} | {g[0]} | {g[1]} | {g[2]} |" for label, seed, g in rows]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} runs match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
