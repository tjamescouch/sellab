"""Physics by minimisation, lab 00 driver: every basis gives a certified answer.

The ground state of a quantum particle in a well is the function that
minimises an energy integral, subject to having unit norm. The program
represents the function as a polynomial with a fixed number of terms,
and that number is the only thing the driver changes.

  1. The harmonic well, whose ground state is known exactly (energy
     1/2, a Gaussian). Seven basis sizes from 6 to 48 terms: the energy,
     its error, the wavefunction's largest error, and what sel says.
  2. A double well, where nothing is known in closed form. Five basis
     sizes from 16 to 64: the two lowest energies and their difference,
     and how much each changes from one size to the next.

Reads:  handouts/schrodinger.sel next to this script (sel's gallery
        example, unchanged).
Writes, into the output folder:
  h0_<terms>.witness.txt   what sel printed for three of the harmonic solves
  schrodinger_runs.npz     for the figures
  summary.md               the results tables

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab00_schrodinger.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 40 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
X = np.linspace(-6.0, 6.0, 1201)
EXACT = np.pi ** -0.25 * np.exp(-X ** 2 / 2)
HARMONIC = [6, 8, 12, 16, 24, 32, 48]
WELL = [16, 24, 32, 48, 64]

# Pinned: energy (six places), energy error and largest wavefunction
# error (two significant figures; "0" for an energy error below 1e-12),
# converged, certified.
EXPECTED = {
    6: ('1.136242', '0.64', '0.24', True, True),
    8: ('0.760633', '0.26', '0.18', True, True),
    12: ('0.535974', '0.036', '0.066', True, True),
    16: ('0.502749', '0.0027', '0.015', True, True),
    24: ('0.500002', '2.1e-06', '0.00025', True, True),
    32: ('0.500000', '2.5e-10', '1.5e-06', True, True),
    48: ('0.500000', '0', '1.2e-08', True, True),
}
# Pinned: the two lowest double-well energies and their difference (five places).
EXPECTED_WELL = {
    16: ("0.92336", "0.98210", "0.05874"),
    24: ("0.90072", "0.94887", "0.04814"),
    32: ("0.90041", "0.94826", "0.04785"),
    48: ("0.90041", "0.94825", "0.04785"),
    64: ("0.90041", "0.94825", "0.04785"),
}


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab00_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "schrodinger.sel").read_text()
    assert source.count("cheb(48)") == 5
    runs, got_all, rows, raw = {"x": X, "exact": EXACT}, {}, [], []
    for n in HARMONIC:
        w = sel.Program(source.replace("cheb(48)", f"cheb({n})")).run("h0")
        u = np.asarray(w.fn("u0")(X), float)
        u = u * np.sign(u[len(X) // 2])              # the sign of a state is arbitrary
        energy = float(w.objective)
        # an energy from a restricted set of functions cannot lie below the true one
        assert energy > 0.5 - 1e-12, f"{n} terms: energy {energy} is below the exact 0.5"
        err = energy - 0.5
        got = (f"{energy:.6f}", "0" if abs(err) < 1e-12 else f"{err:.2g}", f"{np.abs(u - EXACT).max():.2g}",
               w.converged, w.certified)
        got_all[n] = got
        raw.append((max(err, 1e-16), float(np.abs(u - EXACT).max())))
        runs[f"state_{n}"] = u
        rows.append((n, got))
        if n in (6, 24, 48):
            (out / f"h0_{n}.witness.txt").write_text(f"disc u0: cheb({n})\n\n{w}\n")
        print(f"{n:2d} terms: energy {got[0]}  error {got[1]:>8s}  wavefunction error {got[2]:>8s}  "
              f"converged {got[3]}  certified {got[4]}")
    assert got_all == EXPECTED, got_all
    runs.update(terms=np.array(HARMONIC, float),
                energy_error=np.array([r[0] for r in raw]), state_error=np.array([r[1] for r in raw]))
    well, well_rows = {}, []
    for n in WELL:
        p = sel.Program(source.replace("cheb(48)", f"cheb({n})"))
        w0, w1 = p.run("w0"), p.run("w1")
        assert w0.converged and w1.converged, f"double well, {n} terms: not converged"
        e0, e1 = float(w0.objective), float(w1.objective)
        well[n] = (f"{e0:.5f}", f"{e1:.5f}", f"{e1 - e0:.5f}")
        well_rows.append((n, e0, e1))
        print(f"double well, {n:2d} terms: lowest {well[n][0]}  next {well[n][1]}  difference {well[n][2]}")
    assert well == EXPECTED_WELL, well
    runs.update(well_terms=np.array(WELL, float), well_e0=np.array([r[1] for r in well_rows]),
                well_e1=np.array([r[2] for r in well_rows]), well_gap=np.array([r[2] - r[1] for r in well_rows]))
    np.savez(out / "schrodinger_runs.npz", **runs)
    table = ["| Terms | Energy | Energy error | Largest wavefunction error | Says |", "|---:|---:|---:|---:|---|"]
    for n, g in rows:
        table.append(f"| {n} | {g[0]} | {g[1]} | {g[2]} | {'converged' if g[3] else 'NOT converged'}{', certified' if g[4] else ''} |")
    table += ["", "| Terms | Lowest energy | Next | Difference | Change in the difference from the row above |", "|---:|---:|---:|---:|---:|"]
    for i, (n, e0, e1) in enumerate(well_rows):
        change = "" if i == 0 else f"{(e1 - e0) - (well_rows[i - 1][2] - well_rows[i - 1][1]):.1e}"
        table.append(f"| {n} | {e0:.5f} | {e1:.5f} | {e1 - e0:.5f} | {change} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} harmonic and {len(well_rows)} double-well results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
