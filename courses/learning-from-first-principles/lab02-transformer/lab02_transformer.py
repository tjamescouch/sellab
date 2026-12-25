"""Learning from first principles, lab 02 driver: a loss with a floor.

A small transformer learns to predict the next character of a text.
The text was made by a known rule: over the letters a, b, c, d, the
next letter is (the letter two back, plus one) nine times in ten, and
random otherwise. So how well any predictor can do is known in advance:

  * using only the previous letter: no better than chance, ln 4 = 1.386;
  * using the letter two back: 0.349, and nothing can do better.

The driver trains the program three ways and opens each result:
  * as written;
  * with the mask that hides the future switched off;
  * with the position encoding removed.
For each: the loss on held-out text, that loss at each of the twelve
positions in the window, and where the attention looks (the average
weight each position puts on the position one before it, on itself, and
on the position one after it).

Reads:  handouts/transformer.sel and handouts/markov2.txt next to this
        script (sel's gallery example, unchanged, and its corpus).
Writes, into the output folder:
  <variant>.sel, <variant>.witness.txt   each variant and the head of what sel printed
  transformer_runs.npz                   for the figures
  summary.md                             the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_transformer.py [output_dir]
       python3 lab02_transformer.py --make-corpus   rebuilds handouts/markov2.txt
Needs: sel importable (it comes with sellab), numpy. About 20 seconds.
"""
import pathlib
import shutil
import sys
from collections import Counter

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
WINDOW = 12
CHANCE = float(np.log(4.0))
FLOOR = float(-(0.925 * np.log(0.925) + 3 * 0.025 * np.log(0.025)))     # the rule's own uncertainty
MASK = "1e9 ((pos[j] - pos[i]) > 0)"
VARIANTS = [("as written", {}),
            ("no mask", {MASK: "0 ((pos[j] - pos[i]) > 0)"}),
            ("no positions", {" >> posenc(L, 16)": ""})]

# Pinned: training loss, held-out loss, held-out loss at position 0, the
# mean over positions 1 to 10, and at position 11 (three places each).
EXPECTED = {
    "as written": ("0.448", "0.437", "1.407", "0.349", "0.347"),
    "no mask": ("0.033", "0.031", "0.001", "0.001", "0.369"),
    "no positions": ("0.999", "0.999", "1.444", "0.954", "1.012"),
}
# Pinned: average attention weight on the position before, on itself,
# and on the position after (two places), over positions 1 to 10.
EXPECTED_LOOKS = {
    "as written": ("0.88", "0.04", "0.00"),
    "no mask": ("0.03", "0.02", "0.86"),
    "no positions": ("0.20", "0.20", "0.00"),
}


def corpus():
    r = np.random.default_rng(1)
    toks = [0, 1]
    for _ in range(20000):
        toks.append(int((toks[-2] + 1) % 4 if r.uniform() < 0.9 else r.integers(0, 4)))
    return "".join("abcd"[t] for t in toks)


def counted_uncertainty(tokens, order):
    """How uncertain the next letter is, given the `order` letters before it, by counting."""
    context, joint = Counter(), Counter()
    for k in range(order, len(tokens)):
        c = tuple(tokens[k - order:k])
        joint[(c, tokens[k])] += 1
        context[c] += 1
    n = sum(joint.values())
    return float(-sum(m * np.log(m / context[c]) for (c, _), m in joint.items()) / n)


def attention(V, windows, masked, positions):
    """Average attention weights over windows: [query position, looked-at position]."""
    Em, Wq, Wk = V["embed0.Em"], V["attn0.Wq"], V["attn0.Wk"]
    future = np.arange(WINDOW)[None, :] > np.arange(WINDOW)[:, None]
    total = np.zeros((WINDOW, WINDOW))
    for idx in windows:
        xs = Em[idx] + (V["posenc0.P"] if positions else 0.0)
        score = ((xs @ Wq.T) @ (xs @ Wk.T).T - (1e9 * future if masked else 0.0)) / np.sqrt(Wq.shape[0])
        score = score - score.max(axis=1, keepdims=True)
        weights = np.exp(score)
        total += weights / weights.sum(axis=1, keepdims=True)
    return total / len(windows)


def main():
    if "--make-corpus" in sys.argv:
        (HERE / "handouts" / "markov2.txt").write_text(corpus())
        print("wrote handouts/markov2.txt")
        return
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "transformer.sel").read_text()
    text = (HERE / "handouts" / "markov2.txt").read_text()
    assert text == corpus(), "handouts/markov2.txt is not the corpus this driver generates"
    shutil.copy(HERE / "handouts" / "markov2.txt", out / "markov2.txt")
    tokens = ["abcd".index(ch) for ch in text]
    counted = [counted_uncertainty(tokens, k) for k in (1, 2)]
    print(f"chance {CHANCE:.3f}; using one letter back, by counting: {counted[0]:.3f}; "
          f"two letters back, by counting: {counted[1]:.3f}; the rule's own floor: {FLOOR:.3f}")
    held = tokens[int(0.9 * len(tokens)):]
    windows = [np.array(held[k:k + WINDOW]) for k in range(0, len(held) - WINDOW, 7)]
    got_all, looks_all, rows, runs = {}, {}, [], {"position": np.arange(WINDOW, dtype=float)}
    for label, edits in VARIANTS:
        variant = source
        for old, new in edits.items():
            assert variant.count(old) == 1, old
            variant = variant.replace(old, new)
        key = label.replace(" ", "_")
        (out / f"{key}.sel").write_text(variant)
        p = sel.load(out / f"{key}.sel")
        w = p.run("fit")
        loss = float(np.asarray(p.eval("loss")))
        by_position = np.asarray(p.eval("picture"), float)
        assert abs(by_position.mean() - loss) < 1e-5, "the per-position losses do not average to the loss"
        V = {k: np.asarray(v, float) for k, v in w.values.items()}
        A = attention(V, windows, masked=(label != "no mask"), positions=(label != "no positions"))
        middle = range(1, WINDOW - 1)
        looks = (float(np.mean([A[i, i - 1] for i in middle])), float(np.mean([A[i, i] for i in middle])),
                 float(np.mean([A[i, i + 1] for i in middle])))
        got = (f"{float(w.objective):.3f}", f"{loss:.3f}", f"{by_position[0]:.3f}", f"{by_position[1:11].mean():.3f}",
               f"{by_position[11]:.3f}")
        got_all[label] = got
        looks_all[label] = tuple(f"{v:.2f}" for v in looks)
        rows.append((label, got, looks, by_position))
        runs[f"by_position_{key}"] = by_position
        runs[f"attention_{key}"] = A
        (out / f"{key}.witness.txt").write_text(f"{label}\n\n" + "\n".join(str(w).splitlines()[:2]) + "\n")
        print(f"{label:13s}: training {got[0]}  held-out {got[1]}  position 0: {got[2]}  positions 1-10: {got[3]}  "
              f"position 11: {got[4]}  attention on the one before {looks[0]:.2f}, itself {looks[1]:.2f}, the one after {looks[2]:.2f}")
    assert got_all == EXPECTED, got_all
    assert looks_all == EXPECTED_LOOKS, looks_all
    runs.update(floor=np.array([FLOOR, FLOOR]), chance=np.array([CHANCE, CHANCE]), span=np.array([0.0, WINDOW - 1.0]))
    np.savez(out / "transformer_runs.npz", **runs)
    table = ["| Variant | Training loss | Held-out loss | At position 0 | Positions 1 to 10 | At position 11 |", "|---|---:|---:|---:|---:|---:|"]
    table += [f"| {label} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {g[4]} |" for label, g, _, _ in rows]
    table += ["", "| Variant | Attention on the position before | On itself | On the position after |", "|---|---:|---:|---:|"]
    table += [f"| {label} | {l[0]:.2f} | {l[1]:.2f} | {l[2]:.2f} |" for label, _, l, _ in rows]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} variants match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
