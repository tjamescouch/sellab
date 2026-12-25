"""Physics by minimisation, lab 04 driver: the area converged; the film did not.

A soap film on a wire frame over the unit square minimises its area.
One edge of the frame is a wave of height a; the other three are flat.
The surface of least area has zero mean curvature at every point: that
is the equation the minimisation stands in for, and the program never
states it.

The driver solves for the film on three wires (a = 0.1, 0.2 and 0.4,
the last being sel's gallery example) in five bases (6, 10, 14, 18 and
24 terms each way), and for each answer reports

  * the area, and how far it is from the 24-term area;
  * the largest difference in height from the 24-term film;
  * the largest mean curvature anywhere on a 201 by 201 grid, and in
    the middle of the square (0.2 to 0.8 each way);
  * the film's steepest slope where it meets the wavy wire.

Derivatives are taken exactly from the answer's own polynomial
coefficients. The driver checks its polynomial against sel's, its area
against sel's objective, its curvature against finite differences, and
the curvature formula on a surface known to be minimal (Scherk's).

Reads:  handouts/soapfilm.sel next to this script (sel's gallery
        example, unchanged; the driver edits a and the basis).
Writes, into the output folder:
  wire<a>_terms<n>.witness.txt   what sel printed for four of the solves
  soapfilm_runs.npz              for the figures
  summary.md                     the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab04_soapfilm.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About a minute.
"""
import pathlib
import sys

import numpy as np
import sel
from numpy.polynomial import chebyshev as cheb
from numpy.polynomial.legendre import leggauss

HERE = pathlib.Path(__file__).parent
BASES = [6, 10, 14, 18, 24]
WIRES = [0.1, 0.2, 0.4]
GRID = np.linspace(0.0, 1.0, 201)
KEEP = {(0.1, 14), (0.4, 6), (0.4, 14), (0.4, 24)}

# Pinned: area (six places), largest height difference from the 24-term
# film, largest mean curvature anywhere and in the middle (two significant
# figures each), steepest slope at the wavy wire (three significant
# figures), converged.
EXPECTED = {
    (0.1, 6): ('1.015000', '0.00013', '0.24', '0.014', '0.682', True),
    (0.1, 10): ('1.015000', '5e-06', '0.038', '0.0016', '0.694', True),
    (0.1, 14): ('1.015000', '2.2e-07', '0.0047', '0.00014', '0.695', True),
    (0.1, 18): ('1.015000', '1.2e-08', '0.0005', '9.5e-06', '0.695', True),
    (0.1, 24): ('1.015000', '0', '6e-05', '1.7e-07', '0.695', True),
    (0.2, 6): ('1.053671', '0.0024', '0.95', '0.11', '1.66', True),
    (0.2, 10): ('1.053638', '0.00029', '0.44', '0.035', '1.86', True),
    (0.2, 14): ('1.053637', '4.1e-05', '0.18', '0.0091', '1.91', True),
    (0.2, 18): ('1.053637', '5.8e-06', '0.065', '0.0022', '1.92', True),
    (0.2, 24): ('1.053637', '0', '0.012', '0.00027', '1.92', True),
    (0.4, 6): ('1.163625', '0.041', '2.5', '0.52', '4.64', True),
    (0.4, 10): ('1.162519', '0.02', '2.7', '0.31', '6.85', True),
    (0.4, 14): ('1.162373', '0.0096', '2.5', '0.19', '8.64', True),
    (0.4, 18): ('1.162346', '0.004', '2.1', '0.12', '10.1', True),
    (0.4, 24): ('1.162338', '0', '1.7', '0.057', '11.7', True),
}


def film(coefficients, x, y, a):
    """Height and derivatives of u = g + x(1-x) y(1-y) v on the points (x, y)."""
    tx, ty = 2.0 * x - 1.0, 2.0 * y - 1.0

    def d(i, j):
        c = coefficients
        if i:
            c = cheb.chebder(c, i, axis=0)
        if j:
            c = cheb.chebder(c, j, axis=1)
        return cheb.chebval2d(tx, ty, c) * 2.0 ** (i + j)

    v, vx, vy, vxx, vxy, vyy = d(0, 0), d(1, 0), d(0, 1), d(2, 0), d(1, 1), d(0, 2)
    b, bx, by = x * (1 - x) * y * (1 - y), (1 - 2 * x) * y * (1 - y), x * (1 - x) * (1 - 2 * y)
    bxx, byy, bxy = -2 * y * (1 - y), -2 * x * (1 - x), (1 - 2 * x) * (1 - 2 * y)
    k = 2.0 * np.pi
    g, gx, gy = a * np.sin(k * x) * (1 - y), a * k * np.cos(k * x) * (1 - y), -a * np.sin(k * x)
    gxx, gxy = -k * k * g, -a * k * np.cos(k * x)
    u = g + b * v
    ux, uy = gx + bx * v + b * vx, gy + by * v + b * vy
    uxx = gxx + bxx * v + 2 * bx * vx + b * vxx
    uyy = byy * v + 2 * by * vy + b * vyy
    uxy = gxy + bxy * v + bx * vy + by * vx + b * vxy
    return v, u, ux, uy, uxx, uxy, uyy


def mean_curvature(ux, uy, uxx, uxy, uyy):
    return ((1 + uy ** 2) * uxx - 2 * ux * uy * uxy + (1 + ux ** 2) * uyy) / (2 * (1 + ux ** 2 + uy ** 2) ** 1.5)


def by_differences(u, h):
    """Mean curvature at interior grid points from heights alone."""
    ux, uy = (u[2:, 1:-1] - u[:-2, 1:-1]) / (2 * h), (u[1:-1, 2:] - u[1:-1, :-2]) / (2 * h)
    uxx = (u[2:, 1:-1] - 2 * u[1:-1, 1:-1] + u[:-2, 1:-1]) / h ** 2
    uyy = (u[1:-1, 2:] - 2 * u[1:-1, 1:-1] + u[1:-1, :-2]) / h ** 2
    uxy = (u[2:, 2:] - u[2:, :-2] - u[:-2, 2:] + u[:-2, :-2]) / (4 * h * h)
    return mean_curvature(ux, uy, uxx, uxy, uyy)


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "soapfilm.sel").read_text()
    assert source.count("a = 0.4") == 1 and "g(x, y) = a sin(2 pi x) (1 - y)" in source and source.count("cheb(14, 12)") == 1

    # the formula, on a surface known to be minimal
    s = np.linspace(-1.0, 1.0, 401)
    sx, sy = np.meshgrid(s, s, indexing="ij")
    scherk = np.abs(by_differences(np.log(np.cos(sx) / np.cos(sy)), s[1] - s[0])).max()
    assert scherk < 1e-4, f"the mean-curvature formula gives {scherk} on Scherk's minimal surface"

    X, Y = np.meshgrid(GRID, GRID, indexing="ij")
    nodes, weights = leggauss(80)
    QX, QY = np.meshgrid(0.5 * (nodes + 1), 0.5 * (nodes + 1), indexing="ij")
    QW = np.outer(weights, weights) / 4.0
    near = np.linspace(0.0, 0.1, 201)                      # a close look at the wavy wire, along x = 0.75
    got_all, rows, runs = {}, [], {"near_y": near, "terms": np.array(BASES[:-1], float), "all_terms": np.array(BASES, float)}
    for a in WIRES:
        solved = {}
        for n in BASES:
            w = sel.Program(source.replace("a = 0.4", f"a = {a}").replace("cheb(14, 12)", f"cheb({n}, {n})")).run("area")
            c = np.asarray(w.values["v"].coefficients, float)
            v, u, ux, uy, uxx, uxy, uyy = film(c, X, Y, a)
            assert np.abs(v - np.asarray(w.fn("v")(X, Y), float)).max() < 1e-10, "the driver's polynomial is not sel's"
            _, _, qx, qy, *_ = film(c, QX, QY, a)
            own_area = float((QW * np.sqrt(1 + qx ** 2 + qy ** 2)).sum())
            assert abs(own_area - float(w.objective)) < 1e-6, f"the driver's area {own_area} is not sel's {float(w.objective)}"
            H = mean_curvature(ux, uy, uxx, uxy, uyy)
            if n == 14:
                fd = by_differences(u, GRID[1] - GRID[0])
                assert np.abs(fd - H[1:-1, 1:-1]).max() < 0.1, "exact and finite-difference curvature disagree"
            solved[n] = (w, u, H, float(np.abs(uy[:, 0]).max()))
            runs[f"profile_{a}_{n}"] = film(c, np.full_like(near, 0.75), near, a)[1]
            if (a, n) in KEEP:
                (out / f"wire{a}_terms{n}.witness.txt").write_text(f"a = {a}, disc v: cheb({n}, {n})\n\n{w}\n")
        reference, best = solved[BASES[-1]][1], float(solved[BASES[-1]][0].objective)
        for n in BASES:
            w, u, H, slope = solved[n]
            size = np.abs(H)
            off = float(np.abs(u - reference).max())
            got = (f"{float(w.objective):.6f}", f"{off:.2g}", f"{size.max():.2g}", f"{size[40:161, 40:161].max():.2g}",
                   f"{slope:.3g}", w.converged)
            got_all[(a, n)] = got
            rows.append((a, n, got, w.certified, abs(float(w.objective) - best), off, float(size.max()), slope))
            print(f"wire {a}, {n:2d} terms: area {got[0]}  height off by {got[1]:>8s}  mean curvature up to {got[2]:>7s} "
                  f"(middle {got[3]:>7s})  slope at the wire {got[4]:>5s}  "
                  f"{'converged' if got[5] else 'NOT converged'}{', certified' if w.certified else ''}")
        mine = [r for r in rows if r[0] == a]
        runs[f"area_change_{a}"] = np.array([r[4] for r in mine[:-1]])
        runs[f"height_change_{a}"] = np.array([r[5] for r in mine[:-1]])
        runs[f"curvature_{a}"] = np.array([r[6] for r in mine])
        runs[f"slope_{a}"] = np.array([r[7] for r in mine])
        if a == 0.4:
            runs.update(film=solved[14][1].T, curvature_map_14=np.abs(solved[14][2]).T, curvature_map_24=np.abs(solved[24][2]).T)
    assert got_all == EXPECTED, got_all
    np.savez(out / "soapfilm_runs.npz", **runs)
    table = ["| Wire height | Terms each way | Area | Area differs from 24 terms by | Height differs by | Largest mean curvature | In the middle | Slope at the wire | Says |",
             "|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for a, n, g, certified, darea, *_ in rows:
        last = n == BASES[-1]
        table.append(f"| {a} | {n} | {g[0]} | {'' if last else f'{darea:.1e}'} | {'' if last else g[1]} | {g[2]} | {g[3]} | {g[4]} | "
                     f"{'converged' if g[5] else 'NOT converged'}{', certified' if certified else ''} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} films match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
