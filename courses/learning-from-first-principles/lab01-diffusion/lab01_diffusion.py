"""Learning from first principles, lab 01 driver: one loss, forty problems.

A diffusion model makes pictures by starting from noise and removing a
little of it at a time, forty times. The part that is trained is a
denoiser: shown a picture with noise mixed in, the step number, and a
class label, it predicts the noise. Its loss is the mean squared error
of that prediction, averaged over all forty steps.

The pictures are 8 by 8 sprites of four kinds (plus, cross, box, ring),
with every pixel -1 or +1.

The driver trains the denoiser for 200, 2000 and 6000 steps and, for each:
  * the loss sel reports, and the same loss on 4096 examples it never saw;
  * that unseen loss split by step number, 0 (almost no noise) to 39
    (almost all noise);
  * 100 pictures made from noise, 25 per class: how many are recognised
    as the class asked for, and what share of their pixels are within
    0.2 of -1 or +1;
  * 24 pictures made with no class given.

After training, everything is computed here in numpy from the learned
weights, with the driver's own forward pass.

Reads:  handouts/ddpm.sel next to this script (the denoiser and its
        fit from sel's gallery example).
Writes, into the output folder:
  steps<n>.witness.txt   the head of what sel printed for each training
  diffusion_runs.npz     for the figures
  summary.md             the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_diffusion.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
T = 40
BETAS = np.linspace(1e-4, 0.25, T)
ALPHAS = 1.0 - BETAS
KEPT = np.cumprod(ALPHAS)                 # the share of the picture's variance left at each step
TRAININGS = [200, 2000, 6000]
NAMES = ["plus", "cross", "box", "ring"]

# Pinned: sel's loss, the loss on unseen examples (three places each),
# pictures recognised out of 100, share of crisp pixels (two places),
# pictures with no class recognised as each of the four classes.
EXPECTED = {
    200: ("0.213", "0.229", 94, "0.28", (5, 11, 2, 6)),
    2000: ("0.103", "0.138", 100, "0.60", (3, 7, 4, 10)),
    6000: ("0.084", "0.132", 100, "0.67", (1, 2, 6, 15)),
}
# Pinned: unseen loss at steps 0, 1, 5, 20 and 39 (two places).
EXPECTED_BY_STEP = {
    200: ("1.09", "0.92", "0.53", "0.10", "0.07"),
    2000: ("1.08", "0.65", "0.23", "0.06", "0.02"),
    6000: ("1.09", "0.57", "0.23", "0.06", "0.01"),
}


def time_features(t):
    tn = t / (T - 1)
    return np.stack([tn, np.sin(np.pi * tn), np.cos(np.pi * tn), np.sin(2.0 * np.pi * tn)], axis=-1)


def sprite(kind, rng):
    """One 8 by 8 sprite, every pixel -1 or +1, shifted a little at random."""
    c = np.linspace(-1.0, 1.0, 8)
    yy, xx = np.meshgrid(c, c, indexing="ij")
    x, y = xx - rng.uniform(-0.10, 0.10), yy - rng.uniform(-0.10, 0.10)
    w = 0.24
    if kind == 0:
        m = ((np.abs(x) < w) & (np.abs(y) < 0.78)) | ((np.abs(y) < w) & (np.abs(x) < 0.78))
    elif kind == 1:
        m = ((np.abs(x - y) / np.sqrt(2.0) < w) | (np.abs(x + y) / np.sqrt(2.0) < w)) & (np.abs(x) < 0.78) & (np.abs(y) < 0.78)
    elif kind == 2:
        a = np.maximum(np.abs(x), np.abs(y))
        m = (a > 0.44) & (a < 0.80)
    else:
        r = np.sqrt(x * x + y * y)
        m = (r > 0.42) & (r < 0.78)
    return m.astype(np.float32) * 2.0 - 1.0


def examples(rows, seed):
    """Noisy sprites with their step and class, and the noise that was mixed in."""
    rng = np.random.default_rng(seed)
    kinds = rng.integers(0, 4, size=rows)
    clean = np.stack([sprite(int(k), rng).reshape(-1) for k in kinds])
    steps = rng.integers(0, T, size=rows)
    noise = rng.standard_normal(clean.shape).astype(np.float32)
    kept = KEPT[steps][:, None].astype(np.float32)
    noisy = np.sqrt(kept) * clean + np.sqrt(1.0 - kept) * noise
    inputs = np.concatenate([noisy, time_features(steps).astype(np.float32), np.eye(4, dtype=np.float32)[kinds]], axis=1)
    return inputs.astype(np.float32), noise, steps


def forward(V, X):
    """The denoiser, from its learned weights."""
    h = X @ V["lin0.W"].T + V["lin0.b"]
    for block in ("res0", "res1"):
        h = h + np.maximum(h @ V[block + ".W1"].T + V[block + ".b1"], 0.0) @ V[block + ".W2"].T + V[block + ".b2"]
    return h @ V["lin1.W"].T + V["lin1.b"]


def make_pictures(V, label, count, rng):
    """Reverse diffusion from pure noise, `count` pictures at once. label: one-hot or zeros."""
    x = rng.standard_normal((count, 64))
    for t in range(T - 1, -1, -1):
        feats = np.tile(np.concatenate([time_features(np.array(t)), label]), (count, 1))
        predicted = forward(V, np.concatenate([x, feats], axis=1))
        x = (x - BETAS[t] / np.sqrt(1.0 - KEPT[t]) * predicted) / np.sqrt(ALPHAS[t])
        if t > 0:
            x = x + np.sqrt(BETAS[t]) * rng.standard_normal((count, 64))
    return x


def recognise(pictures, templates):
    """For each picture, the class whose average sprite it correlates with best."""
    flat = pictures - pictures.mean(axis=1, keepdims=True)
    tm = templates - templates.mean(axis=1, keepdims=True)
    score = (flat @ tm.T) / (np.linalg.norm(flat, axis=1, keepdims=True) * np.linalg.norm(tm, axis=1)[None, :] + 1e-9)
    return score.argmax(axis=1)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "ddpm.sel").read_text()
    assert source.count("adam(0.003, 2000)") == 1
    Xin, Yeps, _ = examples(8192, seed=7)
    Xun, Yun, steps_un = examples(4096, seed=1234)
    rng = np.random.default_rng(7)
    templates = np.stack([np.mean([sprite(k, rng).reshape(-1) for _ in range(64)], axis=0) for k in range(4)])
    assert (recognise(np.stack([sprite(k, rng).reshape(-1) for k in range(4) for _ in range(25)]), templates)
            == np.repeat(np.arange(4), 25)).all(), "the recogniser does not recognise real sprites"
    got_all, by_step_all, rows, runs = {}, {}, [], {"step": np.arange(T, dtype=float), "noise_share": 1.0 - KEPT}
    for n in TRAININGS:
        p = sel.Program(source.replace("adam(0.003, 2000)", f"adam(0.003, {n})"),
                        data={"Xin": Xin, "Yeps": Yeps, "Din": Xin.shape[1], "Dout": Yeps.shape[1]})
        w = p.run("fit")
        V = {k: np.asarray(v, float) for k, v in w.values.items()}
        assert np.abs(forward(V, Xun[:1])[0] - np.asarray(p.fn("net")(Xun[0]), float)).max() < 1e-9, "the driver's network is not sel's"
        seen = float(((forward(V, Xin) - Yeps) ** 2).mean())
        assert abs(seen - float(w.objective)) < 1e-6, f"{n} steps: the driver's loss {seen} is not sel's {float(w.objective)}"
        each = ((forward(V, Xun) - Yun) ** 2).mean(axis=1)
        by_step = np.array([each[steps_un == t].mean() for t in range(T)])
        rng = np.random.default_rng(123)
        pictures = np.concatenate([make_pictures(V, np.eye(4)[k], 25, rng) for k in range(4)])
        hits = int((recognise(pictures, templates) == np.repeat(np.arange(4), 25)).sum())
        crisp = float((np.abs(np.abs(pictures) - 1.0) < 0.2).mean())
        blank = make_pictures(V, np.zeros(4), 24, rng)
        as_class = tuple(int(c) for c in np.bincount(recognise(blank, templates), minlength=4))
        got = (f"{float(w.objective):.3f}", f"{each.mean():.3f}", hits, f"{crisp:.2f}", as_class)
        got_all[n] = got
        by_step_all[n] = tuple(f"{by_step[t]:.2f}" for t in (0, 1, 5, 20, 39))
        rows.append((n, got, by_step, float((np.abs(np.abs(blank) - 1.0) < 0.2).mean())))
        runs[f"by_step_{n}"] = by_step
        for k in range(4):
            runs[f"made_{n}_{NAMES[k]}"] = pictures[25 * k].reshape(8, 8)
        runs[f"blank_{n}"] = blank[0].reshape(8, 8)
        (out / f"steps{n}.witness.txt").write_text(f"adam(0.003, {n})\n\n" + "\n".join(str(w).splitlines()[:2]) + "\n")
        print(f"{n:4d} steps: loss {got[0]}  unseen {got[1]}  recognised {hits}/100  crisp pixels {got[3]}  "
              f"no class -> {as_class}, crisp {rows[-1][3]:.2f}  by step: " + "  ".join(f"{t}: {by_step[t]:.2f}" for t in (0, 1, 5, 20, 39)))
    assert got_all == EXPECTED, got_all
    assert by_step_all == EXPECTED_BY_STEP, by_step_all
    rng = np.random.default_rng(11)
    for k in range(4):
        runs[f"real_{NAMES[k]}"] = sprite(k, rng)
    noisy_demo = sprite(0, rng).reshape(-1)
    for t in (0, 5, 20, 39):
        runs[f"noisy_{t}"] = (np.sqrt(KEPT[t]) * noisy_demo + np.sqrt(1 - KEPT[t]) * rng.standard_normal(64)).reshape(8, 8)
    runs["one"] = np.array([1.0, 1.0])
    runs["span"] = np.array([0.0, 39.0])
    np.savez(out / "diffusion_runs.npz", **runs)
    table = ["| Training steps | Loss sel reports | Loss on unseen examples | Pictures recognised, of 100 | Crisp pixels | With no class, recognised as plus, cross, box, ring |",
             "|---:|---:|---:|---:|---:|---|"]
    for n, g, *_ in rows:
        table.append(f"| {n} | {g[0]} | {g[1]} | {g[2]} | {g[3]} | {', '.join(str(c) for c in g[4])} |")
    table += ["", "| Step | Share of the input that is noise | " + " | ".join(f"Unseen loss, {n} steps" for n in TRAININGS) + " |", "|---:|---:|" + "---:|" * len(TRAININGS)]
    for t in (0, 1, 2, 5, 10, 20, 30, 39):
        table.append(f"| {t} | {1 - KEPT[t]:.4f} | " + " | ".join(f"{r[2][t]:.3f}" for r in rows) + " |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} trainings match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
