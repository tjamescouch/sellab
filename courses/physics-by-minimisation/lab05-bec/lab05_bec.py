"""Physics by minimisation, lab 05 driver: a lower energy from a smaller box.

A cloud of cold atoms in a bowl-shaped trap, repelling one another: a
Bose-Einstein condensate. Its wavefunction minimises an energy with
three parts (kinetic, trap, repulsion) at fixed norm. The program
integrates over a square box of half-width L and puts no condition on
the wavefunction at the walls.

The driver solves in four boxes (L = 2.5, 3.5, 4.5 and 6) and, for each,
reports
  * the energy sel found and what sel says;
  * the density on the wall as a fraction of the peak density;
  * the three parts of the energy, recomputed by the driver;
  * the virial balance (kinetic - trap + repulsion) / energy, which is
    zero for the true cloud in an unbounded plane.
One more solve, in the largest box with 20 terms each way, checks the basis.

Reads:  handouts/bec.sel next to this script (sel's gallery example
        with the rotation switched off, a plain start, a smaller basis,
        and the box written as one number).
Writes, into the output folder:
  box<L>.witness.txt   what sel printed for each box
  bec_runs.npz         for the figures
  summary.md           the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab05_bec.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 3 minutes,
       and about 4.5 GB of memory at its peak.
"""
import pathlib
import sys

import numpy as np
import sel
from numpy.polynomial import chebyshev as cheb
from numpy.polynomial.legendre import leggauss

HERE = pathlib.Path(__file__).parent
BOXES = [2.5, 3.5, 4.5, 6.0]
G = 80.0
THOMAS_FERMI = (4.0 * G / np.pi) ** 0.25          # the cloud's radius when kinetic energy is neglected

# Pinned: energy (four places), wall density over peak density (two
# significant figures), virial balance (two significant figures),
# converged, certified.
EXPECTED = {
    2.5: ("3.4541", "0.52", "0.053", True, True),
    3.5: ("3.5355", "0.092", "-0.046", True, True),
    4.5: ("3.5642", "0.00041", "-0.00076", True, True),
    6.0: ("3.5655", "3.1e-07", "-0.0016", True, True),
}
# Pinned: the largest box again with 20 terms each way.
EXPECTED_FINE = ("3.5644", "2.1e-09", "-8.3e-05", True, True)


def fields(c, x, y, half):
    tx, ty = x / half, y / half
    value = cheb.chebval2d(tx, ty, c)
    dx = cheb.chebval2d(tx, ty, cheb.chebder(c, 1, axis=0)) / half
    dy = cheb.chebval2d(tx, ty, cheb.chebder(c, 1, axis=1)) / half
    return value, dx, dy


def measure(w, half):
    cu = np.asarray(w.values["u"].coefficients, float)
    cv = np.asarray(w.values["v"].coefficients, float)
    grid = np.linspace(-half, half, 121)
    X, Y = np.meshgrid(grid, grid, indexing="ij")
    u, _, _ = fields(cu, X, Y, half)
    v, _, _ = fields(cv, X, Y, half)
    assert np.abs(u - np.asarray(w.fn("u")(X, Y), float)).max() < 1e-10, "the driver's polynomial is not sel's"
    density = u ** 2 + v ** 2
    wall = max(density[0].max(), density[-1].max(), density[:, 0].max(), density[:, -1].max())
    nodes, weights = leggauss(80)
    QX, QY = np.meshgrid(half * nodes, half * nodes, indexing="ij")
    QW = np.outer(weights, weights) * half * half
    u, ux, uy = fields(cu, QX, QY, half)
    v, vx, vy = fields(cv, QX, QY, half)
    rho = u ** 2 + v ** 2
    norm = float((QW * rho).sum())
    kinetic = float((QW * 0.5 * (ux ** 2 + uy ** 2 + vx ** 2 + vy ** 2)).sum())
    trap = float((QW * 0.5 * (QX ** 2 + QY ** 2) * rho).sum())
    repulsion = float((QW * 0.5 * G * rho ** 2).sum())
    assert abs(norm - 1.0) < 1e-6, f"box {half}: norm {norm}"
    total = kinetic + trap + repulsion
    assert abs(total - float(w.objective)) < 1e-5, f"box {half}: the driver's energy {total} is not sel's {float(w.objective)}"
    return density, float(wall / density.max()), kinetic, trap, repulsion, (kinetic - trap + repulsion) / total, grid


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab05_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "bec.sel").read_text()
    assert source.count("L = 6.0") == 1 and source.count("cheb(16, 16)") == 2 and "g = 80.0" in source and "omega = 0.0" in source
    got_all, rows, runs = {}, [], {}
    for half in BOXES:
        w = sel.Program(source.replace("L = 6.0", f"L = {half}")).run("bec")
        density, wall, kinetic, trap, repulsion, virial, grid = measure(w, half)
        got = (f"{float(w.objective):.4f}", f"{wall:.2g}", f"{virial:.2g}", w.converged, w.certified)
        got_all[half] = got
        rows.append((half, got, kinetic, trap, repulsion))
        runs[f"density_{half}"] = density.T
        runs[f"cut_{half}"] = density[:, 60]
        runs[f"x_{half}"] = grid
        (out / f"box{half}.witness.txt").write_text(f"L = {half}\n\n{w}\n")
        print(f"box {half}: energy {got[0]}  wall/peak {got[1]:>8s}  kinetic {kinetic:.4f}  trap {trap:.4f}  "
              f"repulsion {repulsion:.4f}  virial balance {got[2]:>8s}  "
              f"{'converged' if got[3] else 'NOT converged'}{', certified' if got[4] else ''}")
    assert got_all == EXPECTED, got_all
    w = sel.Program(source.replace("cheb(16, 16)", "cheb(20, 20)").replace("quad 30", "quad 36")).run("bec")
    _, wall, kinetic, trap, repulsion, virial, _ = measure(w, 6.0)
    fine = (f"{float(w.objective):.4f}", f"{wall:.2g}", f"{virial:.2g}", w.converged, w.certified)
    print(f"box 6.0, 20 terms: energy {fine[0]}  wall/peak {fine[1]}  virial balance {fine[2]}  "
          f"{'converged' if fine[3] else 'NOT converged'}{', certified' if fine[4] else ''}")
    assert fine == EXPECTED_FINE, fine
    runs.update(box=np.array(BOXES), energy=np.array([float(r[1][0]) for r in rows]),
                radius=np.array([THOMAS_FERMI, THOMAS_FERMI]), radius_span=np.array([3.4, 3.6]))
    np.savez(out / "bec_runs.npz", **runs)
    table = ["| Box half-width | Energy | Kinetic | Trap | Repulsion | Wall density / peak | Virial balance | Says |",
             "|---:|---:|---:|---:|---:|---:|---:|---|"]
    for half, g, kinetic, trap, repulsion in rows:
        table.append(f"| {half} | {g[0]} | {kinetic:.4f} | {trap:.4f} | {repulsion:.4f} | {g[1]} | {g[2]} | "
                     f"{'converged' if g[3] else 'NOT converged'}{', certified' if g[4] else ''} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} boxes and the finer basis match the pinned values; the cloud's radius with kinetic energy "
          f"neglected is {THOMAS_FERMI:.2f}; handouts in {out}/")


if __name__ == "__main__":
    main()
