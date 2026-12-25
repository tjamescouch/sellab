"""Circuits and control, lab 05 driver: two perfect matches, and what the objective did not ask.

A load on a transmission line reflects part of the power sent to it. A
short-circuited stub, of length ls, attached a distance d from the load,
can cancel the reflection exactly at one frequency. The program chooses
d and ls to minimise the reflected power. The driver solves it from 25
starting pairs and records where each ends, the reflection there, and
what sel says. It then asks of each distinct answer a question the
program did not: how much is reflected when the frequency moves 10%
either way.

Lengths are electrical lengths in radians at the design frequency, so a
length and the same length plus pi are the same circuit at that
frequency, and a negative length cannot be built. The driver reduces
each answer to lengths between 0 and pi.

It checks that its own numpy formula for the reflection (written with
complex numbers) reproduces sel's objective at every answer.

Reads:  handouts/match.sel next to this script.
Writes, into the output folder:
  match.sel                 the program as given to students
  start_<d0>_<l0>.witness.txt   what sel printed for four of the solves
  match_runs.npz            for the figures
  summary.md                the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab05_match.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 10 seconds.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
LOAD = 0.4 + 0.9j
GL = (LOAD - 1) / (LOAD + 1)
GRID = [0.3, 0.9, 1.5, 2.1, 2.7]
KEEP = [(1.5, 1.5), (0.3, 0.3), (1.5, 2.7), (0.9, 2.7)]

# Pinned: for each start, the answer's two lengths as sel returned them
# and reduced to 0..pi (three places), the reflected power there (as
# "0" when below 1e-12, else three places), converged, certified.
EXPECTED = {
    (0.3, 0.3): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.3, 0.9): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.3, 1.5): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.3, 2.1): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.3, 2.7): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.9, 0.3): ('-1.209', '0.529', '1.933', '0.529', '0', True, True),
    (0.9, 0.9): ('-0.345', '2.612', '2.796', '2.612', '0', True, True),
    (0.9, 1.5): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (0.9, 2.1): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (0.9, 2.7): ('7.077', '-1.571', '0.794', '1.571', '0.422', False, False),
    (1.5, 0.3): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (1.5, 0.9): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (1.5, 1.5): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (1.5, 2.1): ('2.796', '-0.529', '2.796', '2.612', '0', True, True),
    (1.5, 2.7): ('-0.345', '-0.529', '2.796', '2.612', '0', True, True),
    (2.1, 0.3): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (2.1, 0.9): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (2.1, 1.5): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (2.1, 2.1): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (2.1, 2.7): ('1.933', '0.529', '1.933', '0.529', '0', True, True),
    (2.7, 0.3): ('2.796', '2.612', '2.796', '2.612', '0', True, True),
    (2.7, 0.9): ('2.796', '2.612', '2.796', '2.612', '0', True, True),
    (2.7, 1.5): ('2.365', '1.571', '2.365', '1.571', '0.422', False, False),
    (2.7, 2.1): ('2.796', '2.612', '2.796', '2.612', '0', True, True),
    (2.7, 2.7): ('2.796', '2.612', '2.796', '2.612', '0', True, True),
}
# Pinned: for each distinct match, the fraction of the wave's amplitude
# reflected at 0.9 and 1.1 times the design frequency (three places).
EXPECTED_BAND = {("1.933", "0.529"): ("0.485", "0.420"), ("2.796", "2.612"): ("0.567", "0.888")}


def reflection(d, ls, f=1.0):
    """|Gamma| seen by the generator, at f times the design frequency."""
    g = GL * np.exp(-2j * d * f)
    y = (1 - g) / (1 + g) - 1j / np.tan(ls * f)
    return np.abs((1 - y) / (1 + y))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab05_out")
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "handouts" / "match.sel", out / "match.sel")
    got_all, rows, matches = {}, [], {}
    for d0 in GRID:
        for l0 in GRID:
            w = sel.load(out / "match.sel").edit(d0=f"d0 = {d0}", l0=f"l0 = {l0}").run("match")
            d, ls, power = float(w["d"]), float(w["ls"]), float(w.objective)
            assert abs(reflection(d, ls) ** 2 - power) < 1e-9, "the driver's reflection is not sel's objective"
            reduced = (f"{d % np.pi:.3f}", f"{ls % np.pi:.3f}")
            got = (f"{d:.3f}", f"{ls:.3f}") + reduced + ("0" if power < 1e-12 else f"{power:.3f}", w.converged, w.certified)
            got_all[(d0, l0)] = got
            rows.append(((d0, l0), got))
            if power < 1e-12:
                matches.setdefault(reduced, (d % np.pi, ls % np.pi))
            if (d0, l0) in KEEP:
                (out / f"start_{d0}_{l0}.witness.txt").write_text(f"start d: {d0}, ls: {l0}\n\n{w}\n")
            print(f"start ({d0}, {l0}): d {got[0]:>7s}  ls {got[1]:>7s}   reduced ({got[2]}, {got[3]})  "
                  f"reflected power {got[4]:>5s}  converged {got[5]}  certified {got[6]}")
    assert got_all == EXPECTED, got_all
    negative = sum(1 for _, g in rows if g[4] == "0" and (float(g[0]) < 0 or float(g[1]) < 0))
    print(f"{sum(1 for _, g in rows if g[4] == '0')} of the {len(rows)} starts reach an exact match; "
          f"{negative} of those return a negative length")
    freq = np.linspace(0.8, 1.2, 161)
    runs, band = {"freq": freq, "unmatched": np.full_like(freq, abs(GL))}, {}
    for i, (key, (d, ls)) in enumerate(sorted(matches.items())):
        runs[f"match_{i}"] = reflection(d, ls, freq)
        runs[f"lengths_{i}"] = np.array([d, ls])
        band[key] = (f"{reflection(d, ls, 0.9):.3f}", f"{reflection(d, ls, 1.1):.3f}")
        n = sum(1 for _, g in rows if (g[2], g[3]) == key and g[4] == "0")
        print(f"match at d = {key[0]}, ls = {key[1]}: reached from {n} starts; "
              f"reflects {band[key][0]} at 0.9 of the design frequency, {band[key][1]} at 1.1")
    assert band == EXPECTED_BAND, band
    print(f"with no stub the load reflects {abs(GL):.3f} of the amplitude, {abs(GL) ** 2:.3f} of the power")
    np.savez(out / "match_runs.npz", **runs)
    table = ["| Start (d, ls) | d as returned | ls as returned | Reduced to 0..pi | Reflected power | Says |", "|---|---:|---:|---|---:|---|"]
    for (d0, l0), g in rows:
        says = ("converged" if g[5] else "NOT converged") + (", certified" if g[6] else "")
        table.append(f"| ({d0}, {l0}) | {g[0]} | {g[1]} | ({g[2]}, {g[3]}) | {g[4]} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves and {len(band)} matches agree with the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
