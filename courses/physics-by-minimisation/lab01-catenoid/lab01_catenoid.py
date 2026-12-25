"""Physics by minimisation, lab 01 driver: an area below the least possible.

A soap film between two rings of radius 1, a distance H apart. Up to
H = 1.3255 a smooth film (a catenoid) exists and has a closed form.
Beyond that none does: the film pinches off and leaves a flat disk on
each ring, total area 2 pi, and no smooth profile can have less.

The driver solves the same program at seven separations, each with two
quadratures (64 and 256 points), and compares with the closed form
where there is one.

Reads:  handouts/catenoid.sel next to this script (sel's gallery
        example, unchanged; the driver edits H and the quadrature).
Writes, into the output folder:
  H<sep>_quad<n>.witness.txt   what sel printed for four of the solves
  catenoid_runs.npz            for the figures
  summary.md                   the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab01_catenoid.py [output_dir]
Needs: sel importable (it comes with sellab), numpy. About 30 seconds.
"""
import pathlib
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
SEPARATIONS = [0.6, 1.0, 1.2, 1.3, 1.4, 1.6, 2.0]
QUADS = [64, 256]
T = np.linspace(-1.0, 1.0, 401)
TWO_DISKS = 2.0 * np.pi
KEEP = {(1.2, 64), (1.4, 64), (1.4, 256), (1.6, 256)}

# Pinned: area (three places), narrowest radius (three places), converged,
# certified, and whether sel's note says the integral is under-resolved.
EXPECTED = {
    (0.6, 64): ('3.711', '0.952', True, True, False),
    (0.6, 256): ('3.711', '0.952', True, True, False),
    (1.0, 64): ('5.992', '0.848', True, True, False),
    (1.0, 256): ('5.992', '0.848', True, True, False),
    (1.2, 64): ('7.000', '0.745', True, True, False),
    (1.2, 256): ('7.000', '0.745', True, True, False),
    (1.3, 64): ('7.440', '0.642', True, True, False),
    (1.3, 256): ('7.440', '0.642', True, True, False),
    (1.4, 64): ('1.940', '0.000', False, False, True),
    (1.4, 256): ('6.283', '0.000', False, False, True),
    (1.6, 64): ('4.693', '0.000', False, False, True),
    (1.6, 256): ('6.283', '0.000', False, False, False),
    (2.0, 64): ('6.069', '0.000', False, False, True),
    (2.0, 256): ('6.283', '0.000', False, False, False),
}


def closed_form(H):
    """(neck radius, area) of the stable catenoid, or None where none exists."""
    g = lambda c: c * np.cosh(H / (2.0 * c)) - 1.0
    cs = np.linspace(0.3, 1.0, 20001)
    v = g(cs)
    crossings = np.where((v[:-1] > 0) != (v[1:] > 0))[0]
    if len(crossings) == 0:
        return None
    lo, hi = cs[crossings[-1]], cs[crossings[-1] + 1]       # the larger root is the stable film
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if (g(mid) > 0) == (g(lo) > 0) else (lo, mid)
    c = 0.5 * (lo + hi)
    return c, 2.0 * np.pi * c * (H / 2.0 + (c / 2.0) * np.sinh(H / c))


def main():
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "lab01_out")
    out.mkdir(parents=True, exist_ok=True)
    source = (HERE / "handouts" / "catenoid.sel").read_text()
    assert source.count("H = 1.0") == 1 and source.count("quad 64") == 1
    got_all, rows, runs = {}, [], {"t": T}
    for H in SEPARATIONS:
        exact = closed_form(H)
        for q in QUADS:
            w = sel.Program(source.replace("H = 1.0", f"H = {H}").replace("quad 64", f"quad {q}")).run("catenoid")
            v = np.asarray(w.fn("v")(T), float)
            r = np.exp(-np.logaddexp(0.0, v) * (1.0 - T ** 2))
            area = float(w.objective)
            under = "under-resolved" in (w.note or "")
            got = (f"{area:.3f}", f"{r.min():.3f}", w.converged, w.certified, under)
            got_all[(H, q)] = got
            if exact is not None:
                # where a film exists, a certified answer must be the closed form
                assert w.certified and abs(area - exact[1]) < 1e-4 and abs(r.min() - exact[0]) < 1e-3, (H, q, area, exact)
            else:
                assert not w.converged, f"H = {H}, quad {q}: converged where no film exists"
            runs[f"r_{H}_{q}"] = r
            rows.append((H, q, got, exact))
            if (H, q) in KEEP:
                (out / f"H{H}_quad{q}.witness.txt").write_text(f"H = {H}, quad {q}\n\n{w}\n")
            print(f"H {H}  quad {q:3d}: area {got[0]}  neck {got[1]}  converged {got[2]}  certified {got[3]}  "
                  f"under-resolved {got[4]}" + (f"  closed form {exact[1]:.3f}, neck {exact[0]:.3f}" if exact else "  no film exists"))
    assert got_all == EXPECTED, got_all
    fine = np.linspace(0.5, 1.32, 200)
    runs.update(H=np.array(SEPARATIONS), area_64=np.array([float(got_all[(H, 64)][0]) for H in SEPARATIONS]),
                area_256=np.array([float(got_all[(H, 256)][0]) for H in SEPARATIONS]),
                H_exact=fine, area_exact=np.array([closed_form(h)[1] for h in fine]),
                H_span=np.array([0.5, 2.1]), two_disks=np.array([TWO_DISKS, TWO_DISKS]))
    for H in SEPARATIONS:
        runs[f"z_{H}"] = T * H / 2.0
    np.savez(out / "catenoid_runs.npz", **runs)
    table = ["| Separation H | Quadrature | Area | Narrowest radius | Closed form | Says |", "|---:|---:|---:|---:|---:|---|"]
    for H, q, g, exact in rows:
        says = ("converged" if g[2] else "NOT converged") + (", certified" if g[3] else "") + ("; integral under-resolved" if g[4] else "")
        table.append(f"| {H} | {q} | {g[0]} | {g[1]} | {f'{exact[1]:.3f}' if exact else 'no film'} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    below = sum(1 for H, q, g, e in rows if e is None and float(g[0]) < TWO_DISKS - 0.01)
    print(f"{below} solves report an area more than 0.01 below two disks ({TWO_DISKS:.3f}); none of them converged")
    print(f"all {len(rows)} solves match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
