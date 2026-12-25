"""Inverse problems and imaging, lab 03 driver: zero residual, four answers.

A surface colour is three numbers: three weighted integrals of its
reflectance spectrum. The program recovers a whole spectrum from those
three numbers by choosing, among all spectra that give them exactly, the
one with the least total slope. The driver solves it with that
preference and with three others, and for each answer measures:
  - how exactly the three integrals are met (in numpy, by the trapezoid
    rule on 601 points);
  - the range of the spectrum;
  - the three numbers the same surface would give under three other
    lights, which the program was never shown.

It checks that every answer's three integrals, recomputed in numpy, are
the targets to 1e-4.

Reads:  handouts/upsample.sel next to this script (sel's gallery example,
        unchanged).
Writes, into the output folder:
  <name>.sel               each variant solved (one line changed)
  <name>.witness.txt       what sel printed for each solve (the handout)
  color_runs.npz           for the figures: the four spectra, the three
                           weighting curves and the four lights
  summary.md               the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_color.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About a minute.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
GIVEN = "  int[t: 0..1] R'(t)^2\n"
# (name, the preference in words, the line that replaces the objective)
VARIANTS = [
    ("slope", "least total slope, as given", GIVEN),
    ("size", "least total size", "  int[t: 0..1] R(t)^2\n"),
    ("bend", "least total bending", "  int[t: 0..1] R''(t)^2\n"),
    ("half", "nearest to one half everywhere", "  int[t: 0..1] (R(t) - 0.5)^2\n"),
]
T = np.linspace(0.0, 1.0, 601)
TARGET = (0.18, 0.11, 0.04)
WEIGHTS = (1.05 * np.exp(-((T - 0.68) / 0.13) ** 2) + 0.35 * np.exp(-((T - 0.16) / 0.08) ** 2),
           1.00 * np.exp(-((T - 0.50) / 0.14) ** 2),
           1.70 * np.exp(-((T - 0.18) / 0.10) ** 2))
LIGHTS = {"flat": np.ones_like(T), "warm": 0.4 + 1.2 * T, "cool": 1.6 - 1.2 * T,
          "spiky": 1.0 + 0.8 * np.sin(12 * np.pi * T)}

# Pinned: lowest and highest value of the spectrum (three places), the
# three numbers under the warm, cool and spiky lights (four places each),
# converged, certified.
EXPECTED = {
    "slope": ("0.107", "0.853", (0.2181, 0.1145, 0.0253), (0.1419, 0.1055, 0.0547), (0.1806, 0.1102, 0.0406), True, True),
    "size": ("0.002", "0.948", (0.2121, 0.1171, 0.0241), (0.1479, 0.1029, 0.0559), (0.1819, 0.1091, 0.0392), True, True),
    "bend": ("0.049", "1.001", (0.2187, 0.1143, 0.0256), (0.1413, 0.1057, 0.0544), (0.1806, 0.1102, 0.0409), True, True),
    "half": ("-0.002", "0.870", (0.2167, 0.1140, 0.0242), (0.1433, 0.1060, 0.0558), (0.1807, 0.1098, 0.0337), True, True),
}


def three(spectrum, light):
    """The three numbers a surface with this spectrum gives under this light."""
    return tuple(round(float(np.sum((f[1:] + f[:-1]) / 2) * (T[1] - T[0])), 4)
                 for f in (w * spectrum * light for w in WEIGHTS))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "upsample.sel").read_text()
    assert source.count(GIVEN) == 1
    runs = {"t": T, "weight_x": WEIGHTS[0], "weight_y": WEIGHTS[1], "weight_z": WEIGHTS[2]}
    runs.update({f"light_{k}": v for k, v in LIGHTS.items()})
    rows = []
    for name, words, line in VARIANTS:
        path = out / ("upsample.sel" if name == "slope" else f"upsample_{name}.sel")
        path.write_text(source.replace(GIVEN, line))
        w = sel.load(path).run("upsample")
        R = w["R"]
        spectrum = np.array([float(R(t)) for t in T])
        met = three(spectrum, LIGHTS["flat"])
        # every answer gives the three target numbers
        gap = max(abs(a - b) for a, b in zip(met, TARGET))
        assert gap <= 1e-4, f"{name}: the three integrals are not the targets ({gap})"
        got = (f"{spectrum.min():.3f}", f"{spectrum.max():.3f}", three(spectrum, LIGHTS["warm"]),
               three(spectrum, LIGHTS["cool"]), three(spectrum, LIGHTS["spiky"]), w.converged, w.certified)
        assert got == EXPECTED[name], (name, got)
        (out / f"{name}.witness.txt").write_text(f"{words}\n\n{w}\n")
        runs[f"spectrum_{name}"] = spectrum
        rows.append((name, words, got, float(w.violation)))
        print(f"{name:6s} spectrum from {got[0]} to {got[1]}  constraints met to {float(w.violation):.0e}  "
              f"warm {got[2]}  spiky {got[4]}")
    np.savez(out / "color_runs.npz", **runs)
    table = ["| Preference | Spectrum runs from | to | Under the warm light | Under the cool light | Under the spiky light |",
             "|---|---:|---:|---|---|---|"]
    for name, words, got, _ in rows:
        table.append(f"| {words} | {got[0]} | {got[1]} | {got[2]} | {got[3]} | {got[4]} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
