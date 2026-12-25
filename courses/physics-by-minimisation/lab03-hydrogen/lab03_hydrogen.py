"""Physics by minimisation, lab 03 driver: the box is part of the basis.

The hydrogen atom's radial wavefunction lives on 0 to infinity. The
program puts it on 0 to Rm and pins it to zero at Rm. The driver changes
Rm, with the number of polynomial terms held at 24, and solves for the
two lowest states (1s, exact energy -1/2; 2s, exact energy -1/8).

  1. Nine boxes from 4 to 240 Bohr radii, 24 terms.
  2. The two largest boxes again with 56 terms.

Reads:  handouts/hydrogen.sel next to this script (the radial solves of
        sel's gallery example, with the box size written as one number).
Writes, into the output folder:
  box<Rm>_terms<n>.witness.txt   what sel printed for four of the solves
  hydrogen_runs.npz              for the figures
  summary.md                     the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab03_hydrogen.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About a minute.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
BOXES = [4.0, 6.0, 8.0, 12.0, 20.0, 30.0, 60.0, 120.0, 240.0]
MORE_TERMS = [(120.0, 56), (240.0, 56)]
KEEP = {(4.0, 24), (12.0, 24), (30.0, 24), (240.0, 24)}
E1S, E2S = -0.5, -0.125

# Pinned: the two energies (six places), then whether each solve converged.
# Whether each is certified is recorded in the table and not pinned: it
# differs between the two sel versions this was run on.
EXPECTED = {
    (4.0, 24): ('-0.483265', '0.420236', True, True),
    (6.0, 24): ('-0.499277', '0.012725', True, True),
    (8.0, 24): ('-0.499975', '-0.084739', True, True),
    (12.0, 24): ('-0.500000', '-0.121416', True, True),
    (20.0, 24): ('-0.500000', '-0.124987', True, True),
    (30.0, 24): ('-0.500000', '-0.125000', True, True),
    (60.0, 24): ('-0.500000', '-0.125000', True, True),
    (120.0, 24): ('-0.498508', '-0.124996', True, True),
    (240.0, 24): ('-0.441478', '-0.120290', True, True),
    (120.0, 56): ('-0.500000', '-0.125000', True, True),
    (240.0, 56): ('-0.500000', '-0.125000', True, True),
}


def exact_1s(r):
    return 2.0 * r * np.exp(-r)


def exact_2s(r):
    return r * (2.0 - r) * np.exp(-r / 2.0) / (2.0 * np.sqrt(2.0))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab03_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "hydrogen.sel").read_text()
    assert source.count("Rm = 30.0") == 1 and source.count("cheb(24)") == 2
    got_all, rows, runs = {}, [], {}
    for box, terms in [(b, 24) for b in BOXES] + MORE_TERMS:
        p = sel.Program(source.replace("Rm = 30.0", f"Rm = {box}").replace("cheb(24)", f"cheb({terms})"))
        w1, w2 = p.run("h1s"), p.run("h2s")
        e1, e2 = float(w1.objective), float(w2.objective)
        # a state confined to a box cannot lie below the free atom's
        assert e1 > E1S - 1e-8 and e2 > E2S - 1e-8, (box, terms, e1, e2)
        got = (f"{e1:.6f}", f"{e2:.6f}", w1.converged, w1.certified, w2.converged, w2.certified)
        got_all[(box, terms)] = got[:3] + got[4:5]
        rows.append((box, terms, got, e1, e2))
        if terms == 24 and box in (6.0, 12.0, 30.0):
            r = np.linspace(0.0, box, 601)
            env = r * (box - r) / (box / 2.0) ** 2
            for name, w, var, ref in (("1s", w1, "w1", exact_1s), ("2s", w2, "w2", exact_2s)):
                u = env * np.asarray(w.fn(var)(r), float)
                u = u * np.sign(u[np.argmax(np.abs(u[:60]))])       # the sign of a state is arbitrary
                runs[f"u{name}_{box:g}"] = u
            runs[f"r_{box:g}"] = r
        if (box, terms) in KEEP:
            (out / f"box{box:g}_terms{terms}.witness.txt").write_text(f"Rm = {box}, cheb({terms})\n\n{w1}\n\n{w2}\n")
        print(f"box {box:5.0f}, {terms} terms: 1s {got[0]} ({'converged' if got[2] else 'NOT converged'}"
              f"{', certified' if got[3] else ''})  2s {got[1]} ({'converged' if got[4] else 'NOT converged'}"
              f"{', certified' if got[5] else ''})")
    assert got_all == EXPECTED, got_all
    first = [r for r in rows if r[1] == 24]
    rr = np.linspace(0.0, 30.0, 601)
    runs.update(box=np.array(BOXES), err_1s=np.array([max(r[3] - E1S, 1e-10) for r in first]),
                err_2s=np.array([max(r[4] - E2S, 1e-10) for r in first]),
                r_exact=rr, u1s_exact=exact_1s(rr), u2s_exact=exact_2s(rr))
    np.savez(out / "hydrogen_runs.npz", **runs)
    table = ["| Box (Bohr radii) | Terms | 1s energy | Error | 2s energy | Error | 1s says | 2s says |",
             "|---:|---:|---:|---:|---:|---:|---|---|"]
    for box, terms, g, e1, e2 in rows:
        says = lambda c, k: ("converged" if c else "NOT converged") + (", certified" if k else "")
        table.append(f"| {box:g} | {terms} | {g[0]} | {e1 - E1S:.1e} | {g[1]} | {e2 - E2S:.1e} | {says(g[2], g[3])} | {says(g[4], g[5])} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} pairs of solves match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
