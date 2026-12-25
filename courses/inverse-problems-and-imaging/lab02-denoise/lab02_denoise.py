"""Inverse problems and imaging, lab 02 driver: what five denoisers took away.

One noisy 48 by 48 picture (a ramp, a plateau and a disc, with Gaussian
noise on every pixel and 64 pixels replaced by black or white spikes) is
cleaned by five selections that differ in one term each. For each the
driver measures the error against the clean picture, and what the
denoiser removed (noisy picture less cleaned one) in three kinds of
place: flat regions, pixels next to an edge of the clean picture, and
the spiked pixels. A denoiser that removed the noise and nothing else
would remove, in each place, exactly what the noise put there; the
driver measures that too.

It checks that the fit term it computes in numpy from the removed part
reproduces sel's objective for the `tikhonov` answer, to 1e-9.

Reads:  handouts/denoise.sel next to this script (sel's gallery example,
        unchanged; it builds its own picture and noise).
Writes, into the output folder:
  <name>.witness.txt       what sel printed for each solve (the handout)
  denoise_runs.npz         for the figures: clean and noisy pictures, the
                           five cleaned ones, and what each removed
  summary.md               the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_denoise.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 10 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
NAMES = ["tikhonov", "laplacian", "tv", "huber_tv", "l1_tv"]

# Pinned: error against the clean picture (four places); root mean square
# of what was removed on flat pixels, next to edges, and at the spikes
# (three places each); converged.
EXPECTED = {
    "tikhonov": ("0.1320", "0.098", "0.304", "0.752", True),
    "laplacian": ("0.1200", "0.081", "0.307", "0.809", True),
    "tv": ("0.0743", "0.063", "0.112", "0.626", True),
    "huber_tv": ("0.0762", "0.060", "0.127", "0.619", True),
    "l1_tv": ("0.0419", "0.045", "0.060", "0.832", True),
}
# Pinned: the same three for the noise itself, and the counts of pixels.
NOISE = ("0.054", "0.055", "0.895", 1979, 261, 64)


def rms(a):
    return float(np.sqrt(np.mean(np.asarray(a) ** 2)))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    prog = sel.load(HERE / "handouts" / "denoise.sel")
    clean, y = np.asarray(prog["clean"], float), np.asarray(prog["y"], float)
    spike = np.asarray(prog["imp"], float) > 0
    # next to an edge: the clean picture differs by more than 0.1 from one of its four neighbours
    step = np.zeros(clean.shape, bool)
    dv, dh = np.abs(np.diff(clean, axis=0)) > 0.1, np.abs(np.diff(clean, axis=1)) > 0.1
    step[:-1] |= dv; step[1:] |= dv; step[:, :-1] |= dh; step[:, 1:] |= dh
    edge, flat = step & ~spike, ~step & ~spike
    noise = y - clean
    got = (f"{rms(noise[flat]):.3f}", f"{rms(noise[edge]):.3f}", f"{rms(noise[spike]):.3f}",
           int(flat.sum()), int(edge.sum()), int(spike.sum()))
    assert got == NOISE, got
    print(f"the noise itself: flat {got[0]}  edge {got[1]}  spikes {got[2]}   ({got[3]} flat, {got[4]} edge, {got[5]} spiked pixels)")
    runs = {"clean": clean, "noisy": y, "noise": noise}
    rows = []
    for name in NAMES:
        w = prog.run(name)
        u = np.asarray(w["u"], float)
        removed = y - u
        if name == "tikhonov":
            gx, gy = np.diff(u, axis=0), np.diff(u, axis=1)
            mine = 0.5 * np.sum(removed ** 2) + 1.5 * (np.sum(gx ** 2) + np.sum(gy ** 2))
            assert abs(mine - float(w.objective)) < 1e-9 * abs(mine), "the driver's removed part is not sel's fit term"
        got = (f"{rms(u - clean):.4f}", f"{rms(removed[flat]):.3f}", f"{rms(removed[edge]):.3f}",
               f"{rms(removed[spike]):.3f}", w.converged)
        assert got == EXPECTED[name], (name, got)
        (out / f"{name}.witness.txt").write_text(f"{w}\n")
        runs[name], runs[f"removed_{name}"] = u, removed
        runs[f"row_{name}"] = u[12]
        rows.append((name, got, rms((u - clean)[spike])))
        print(f"{name:10s} error {got[0]}   removed: flat {got[1]}  edge {got[2]}  spikes {got[3]}   converged {got[4]}")
    runs.update(row_clean=clean[12], row_noisy=y[12], column=np.arange(48.0))
    np.savez(out / "denoise_runs.npz", **runs)
    table = ["| Denoiser | Error against the clean picture | Removed, flat | Removed, next to edges | Removed, at spikes | Error left at the spikes |",
             "|---|---:|---:|---:|---:|---:|"]
    for name, got, left in rows:
        table.append(f"| `{name}` | {got[0]} | {got[1]} | {got[2]} | {got[3]} | {left:.3f} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows) + 1} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
