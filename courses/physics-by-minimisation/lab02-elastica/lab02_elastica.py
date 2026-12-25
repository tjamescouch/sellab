"""Physics by minimisation, lab 02 driver: a basis too small is a rod too stiff.

A thin rod of unit length, compressed end to end by a load. Below
Euler's critical load, pi^2 = 9.8696, it stays straight; above, it
buckles. The program represents the rod's angle as a polynomial, and
the driver changes the number of terms.

  1. Five bases (2, 3, 4, 6 and 20 terms) at four loads: the energy,
     the largest angle, and what sel says.
  2. For each basis, the load at which it first buckles, bracketed by
     bisection.
  3. The largest angle against load for 2 and for 20 terms, from 9 to 14.
  4. What the model permits: the rod turned end for end, at load 5
     (from a start near it) and at load 40 (from the program as written).

The 20-term amplitudes are checked against the exact relation
sqrt(load) = 2 K(sin(angle / 2)), K the complete elliptic integral.

Reads:  handouts/elastica.sel next to this script (sel's gallery
        example without its picture lines).
Writes, into the output folder:
  load<load>_terms<n>.witness.txt   what sel printed for four of the solves
  elastica_runs.npz                 for the figures
  summary.md                        the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab02_elastica.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 4 minutes.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
BASES = [2, 3, 4, 6, 20]
LOADS = [9.0, 10.5, 11.5, 12.5]
SWEEP = [9.0 + 0.5 * i for i in range(11)]
S = np.linspace(0.0, 1.0, 201)
EULER = np.pi ** 2
KEEP = {(10.5, 2), (10.5, 20), (12.5, 2), (40.0, 20)}

# Pinned: energy (four places), largest angle in radians (three places),
# converged, certified.
EXPECTED = {
    (2, 9.0): ('9.0000', '0.000', True, True),
    (2, 10.5): ('10.5000', '0.000', True, True),
    (2, 11.5): ('11.5000', '0.000', True, True),
    (2, 12.5): ('12.4832', '0.637', True, False),
    (3, 9.0): ('9.0000', '0.000', True, True),
    (3, 10.5): ('10.5000', '0.000', True, True),
    (3, 11.5): ('11.5000', '0.000', True, True),
    (3, 12.5): ('12.4832', '0.637', True, True),
    (4, 9.0): ('9.0000', '0.000', True, True),
    (4, 10.5): ('10.4626', '0.695', True, False),
    (4, 11.5): ('11.2643', '1.084', True, False),
    (4, 12.5): ('11.9240', '1.336', True, False),
    (6, 9.0): ('9.0000', '0.000', True, True),
    (6, 10.5): ('10.4616', '0.699', True, True),
    (6, 11.5): ('11.2602', '1.088', True, True),
    (6, 12.5): ('11.9145', '1.340', True, True),
    (20, 9.0): ('9.0000', '0.000', True, True),
    (20, 10.5): ('10.4616', '0.699', True, True),
    (20, 11.5): ('11.2601', '1.088', True, True),
    (20, 12.5): ('11.9143', '1.340', True, True),
}
# Pinned: the bracket of loads within which each basis first buckles.
EXPECTED_BRACKET = {2: ("12.00", "12.01"), 3: ("12.00", "12.01"), 4: ("9.87", "9.88"), 6: ("9.87", "9.88"), 20: ("9.87", "9.88")}
# Pinned: the turned-round rod. (energy, largest angle, converged, certified)
EXPECTED_TURNED = {
    "load 5, as written": ("5.0000", "0.000", True, True),
    "load 5, started at angle 3": ("-5.0000", "3.142", True, True),
    "load 40, as written": ("-40.0000", "3.142", True, True),
}


def elliptic_k(k):
    """Complete elliptic integral of the first kind, by the arithmetic-geometric mean."""
    a, b = 1.0, np.sqrt(1.0 - k * k)
    for _ in range(40):
        a, b = 0.5 * (a + b), np.sqrt(a * b)
    return np.pi / (2.0 * a)


def shape(theta):
    """The rod's centre line from its angle: x along the load, y across."""
    ds = S[1] - S[0]
    x = np.concatenate([[0.0], np.cumsum(0.5 * (np.cos(theta[1:]) + np.cos(theta[:-1])) * ds)])
    y = np.concatenate([[0.0], np.cumsum(0.5 * (np.sin(theta[1:]) + np.sin(theta[:-1])) * ds)])
    return x, y


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab02_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "elastica.sel").read_text()
    assert source.count("lam = 10.5") == 1 and source.count("cheb(20)") == 1

    def solve(load, terms):
        text = source.replace("lam = 10.5", f"lam = {load}").replace("cheb(20)", f"cheb({terms})")
        w = sel.Program(text).run("elastica")
        theta = np.asarray(w.fn("th")(S), float)
        if theta[0] < 0:
            theta = -theta                                  # buckling left or right is the same rod
        return w, theta

    got_all, rows, runs = {}, [], {}
    for terms in BASES:
        for load in LOADS:
            w, theta = solve(load, terms)
            amp = float(np.abs(theta).max())
            got = (f"{float(w.objective):.4f}", f"{amp:.3f}", w.converged, w.certified)
            got_all[(terms, load)] = got
            rows.append((terms, load, got))
            if terms == 20 and amp > 1e-3:
                # the exact pitchfork: sqrt(load) = 2 K(sin(amplitude / 2))
                assert abs(np.sqrt(load) - 2.0 * elliptic_k(np.sin(amp / 2.0))) < 1e-5, (load, amp)
            if (load, terms) in KEEP:
                (out / f"load{load}_terms{terms}.witness.txt").write_text(f"lam = {load}, cheb({terms})\n\n{w}\n")
            if load == 12.5 and terms in (2, 20) or load == 10.5 and terms == 20:
                runs[f"x_{load}_{terms}"], runs[f"y_{load}_{terms}"] = shape(theta)
            print(f"{terms:2d} terms, load {load:4.1f}: energy {got[0]}  largest angle {got[1]}  "
                  f"converged {got[2]}  certified {got[3]}")
    assert got_all == EXPECTED, got_all

    brackets = {}
    for terms in BASES:
        lo, hi = 9.0, 14.0
        for _ in range(9):
            mid = 0.5 * (lo + hi)
            _, theta = solve(mid, terms)
            lo, hi = (lo, mid) if np.abs(theta).max() > 1e-3 else (mid, hi)
        brackets[terms] = (f"{lo:.2f}", f"{hi:.2f}")
        print(f"{terms:2d} terms: first buckles between load {lo:.3f} and {hi:.3f}")
    assert brackets == EXPECTED_BRACKET, brackets

    for terms in (2, 20):
        runs[f"amp_{terms}"] = np.array([float(np.abs(solve(load, terms)[1]).max()) for load in SWEEP])
    exact_amp = np.linspace(0.0, 1.5, 151)
    runs.update(sweep=np.array(SWEEP), exact_amp=exact_amp,
                exact_load=np.array([(2.0 * elliptic_k(np.sin(a / 2.0))) ** 2 for a in exact_amp]))

    turned = {}
    assert "start" not in source
    w5, theta5 = solve(5.0, 20)
    text = source.replace("lam = 10.5", "lam = 5.0").replace("disc th: cheb(20) quad 48", "disc th: cheb(20) quad 48 start th: turned")
    assert text.count("start th: turned") == 1
    w = sel.Program(text + "\nturned(s) = 3.0\n").run("elastica")
    theta = np.asarray(w.fn("th")(S), float)
    turned["load 5, as written"] = (f"{float(w5.objective):.4f}", f"{np.abs(theta5).max():.3f}", w5.converged, w5.certified)
    turned["load 5, started at angle 3"] = (f"{float(w.objective):.4f}", f"{np.abs(theta).max():.3f}", w.converged, w.certified)
    (out / "load5.0_turned.witness.txt").write_text(f"lam = 5.0, cheb(20), start th: turned, turned(s) = 3.0\n\n{w}\n")
    w40, theta40 = solve(40.0, 20)
    turned["load 40, as written"] = (f"{float(w40.objective):.4f}", f"{np.abs(theta40).max():.3f}", w40.converged, w40.certified)
    (out / "load40.0_terms20.witness.txt").write_text(f"lam = 40.0, cheb(20)\n\n{w40}\n")
    for k, v in turned.items():
        print(f"{k}: energy {v[0]}  largest angle {v[1]}  converged {v[2]}  certified {v[3]}")
    assert turned == EXPECTED_TURNED, turned

    np.savez(out / "elastica_runs.npz", **runs)
    table = ["| Terms | Load | Energy | Straight rod's energy | Largest angle | Says |", "|---:|---:|---:|---:|---:|---|"]
    for terms, load, g in rows:
        table.append(f"| {terms} | {load} | {g[0]} | {load:.4f} | {g[1]} | "
                     f"{'converged' if g[2] else 'NOT converged'}{', certified' if g[3] else ''} |")
    table += ["", "| Terms | First buckles between |", "|---:|---|"]
    table += [f"| {t} | {b[0]} and {b[1]} |" for t, b in brackets.items()]
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} solves, {len(brackets)} brackets and {len(turned)} turned-rod results match the pinned values; "
          f"handouts in {out}/")


if __name__ == "__main__":
    main()
