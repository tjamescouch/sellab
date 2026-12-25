"""Inverse problems and imaging, lab 04 driver: a real slice, and where the error lives.

Lab 00's program on a real CT slice. The slice (128 by 128, in Hounsfield
units) is scanned again in software: 90 views of line integrals through
the full-resolution slice, 20,000 photons per ray, Poisson counts. The
program reconstructs it at 64 by 64. The truth it is compared with is
the slice averaged down to 64 by 64.

For filtered back-projection and for total variation at five penalties
the driver measures the error in Hounsfield units over the whole slice
and separately over three kinds of tissue (by the truth: lung below
-500, soft tissue between -150 and 150, bone above 300), and the misfit
as in lab 00.

It also runs one check on the test itself: the same reconstruction on
counts made with the program's own projector from the 64 by 64 truth,
which is how a careless test would make them.

It checks that its numpy misfit reproduces the fit term of sel's
objective for one answer, to 1e-9.

Reads:  handouts/dicom.sel and handouts/dicom_data.npz next to this
        script. With --from-dicom it also rebuilds the data from
        pydicom's bundled CT_small.dcm and checks that the file in
        handouts/ is what that gives (needs pydicom).
Writes, into the output folder:
  dicom.sel, dicom_data.npz   the program and its data, as given to students
  tv_<penalty>.witness.txt    what sel printed for each solve (the handout)
  dicom_runs.npz              for the figures
  summary.md                  the results table

The expected results below are pinned. If sel changes them, this script
fails, and the lab's numbers must be updated before teaching.

Run:   python3 lab04_dicom.py [output_dir] [--from-dicom]
Needs: sel importable (it comes with sellab), numpy. About 45 seconds
       and 2.5 GB of memory on the machine it was written on.
"""
import pathlib
import shutil
import sys

import numpy as np
import sel

HERE = pathlib.Path(__file__).parent
M, VIEWS, I0 = 64, 90, 20000.0
MU_WATER = 0.0193      # per mm, near 70 keV
SWEEP = [0.006, 0.012, 0.024, 0.048, 0.096]

# Pinned: error in Hounsfield units over the whole slice, soft tissue,
# lung and bone (one place); misfit (two places); converged.
EXPECTED = {
    "the truth itself": ('0.0', '0.0', '0.0', '0.0', '1.17', None),
    "fbp": ('60.8', '65.8', '44.8', '64.3', '2.64', None),
    "tv 0.006": ('54.5', '51.9', '49.9', '76.1', '0.81', True),
    "tv 0.012": ('39.7', '34.9', '36.1', '68.4', '0.94', True),
    "tv 0.024": ('35.9', '28.9', '31.9', '74.3', '1.08', True),
    "tv 0.048": ('38.3', '28.9', '33.3', '89.4', '1.21', True),
    "tv 0.096": ('43.5', '31.9', '36.5', '110.2', '1.38', True),
    "the truth, own projector": ('0.0', '0.0', '0.0', '0.0', '1.01', None),
    "tv 0.024, own projector": ('36.0', '28.3', '31.4', '80.3', '0.94', False),
}


def make_data():
    """The data file, from pydicom's bundled slice: sel's gallery recipe (dicom/run.py)."""
    import pydicom
    from pydicom.data import get_testdata_file
    d = pydicom.dcmread(get_testdata_file("CT_small.dcm"))
    hu = np.maximum(d.pixel_array * float(d.RescaleSlope) + float(d.RescaleIntercept), -1000.0)
    n, mm = hu.shape[0], float(d.PixelSpacing[0])
    assert hu.shape == (128, 128)
    scale = MU_WATER * mm * n / M                         # water, per coarse pixel
    half = int(np.ceil(M / np.sqrt(2))) + 1
    s, th = np.arange(-half, half + 1.0), np.arange(VIEWS) * np.pi / VIEWS
    # line integrals of the full-resolution slice, not the projector the program inverts
    sub = 3
    g = ((np.arange(n * sub) + 0.5) / (n * sub) - 0.5) * M
    f = np.repeat(np.repeat(scale * (1 + hu / 1000), sub, 0), sub, 1).ravel() * (M / (n * sub)) ** 2
    yy, xx = np.meshgrid(g, g, indexing="ij")
    p = np.zeros((VIEWS, len(s)))
    for v, t in enumerate(th):
        k = np.rint((xx * np.cos(t) + yy * np.sin(t)).ravel() - s[0]).astype(int)
        p[v] = np.bincount(k, weights=f, minlength=len(s))
    counts = np.maximum(np.random.default_rng(0).poisson(I0 * np.exp(-p)).astype(float), 1)
    truth = hu.reshape(M, n // M, M, n // M).mean(axis=(1, 3))
    return dict(I=counts, th=th, s=s, c=np.arange(M) - (M - 1) / 2, truth=truth, scale=np.float64(scale))


def rms(a):
    return float(np.sqrt(np.mean(np.asarray(a) ** 2)))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = pathlib.Path(args[0] if args else "lab04_out")
    out.mkdir(parents=True, exist_ok=True)
    data = dict(np.load(HERE / "handouts" / "dicom_data.npz"))
    if "--from-dicom" in sys.argv:
        fresh = make_data()
        for k in fresh:
            assert np.array_equal(fresh[k], data[k]), f"handouts/dicom_data.npz is not what the DICOM file gives ({k})"
        print("handouts/dicom_data.npz is what pydicom's CT_small.dcm gives")
    shutil.copy(HERE / "handouts" / "dicom.sel", out / "dicom.sel")
    shutil.copy(HERE / "handouts" / "dicom_data.npz", out / "dicom_data.npz")
    truth, scale = data["truth"], float(data["scale"])
    hu = lambda x: 1000 * (np.asarray(x, float) / scale - 1)
    soft, lung, bone = (truth > -150) & (truth < 150), truth < -500, truth > 300
    print(f"{int(soft.sum())} soft-tissue pixels, {int(lung.sum())} lung, {int(bone.sum())} bone, of {truth.size}")
    base = sel.load(out / "dicom.sel")
    A = np.asarray(base["A"], float)
    A = A.reshape(A.shape[0] * A.shape[1], -1)

    def measure(x, counts):
        p = -np.log(counts / I0)
        left = (A @ np.asarray(x, float).ravel()).reshape(p.shape) - p
        e = hu(x) - truth
        return (f"{rms(e):.1f}", f"{rms(e[soft]):.1f}", f"{rms(e[lung]):.1f}", f"{rms(e[bone]):.1f}",
                f"{float(np.mean(left ** 2 * counts)):.2f}"), left

    runs = {"truth": truth, "soft": soft * 1.0, "lung": lung * 1.0, "bone": bone * 1.0}
    rows, got_all = [], {}

    def record(name, x, counts, converged):
        got, left = measure(x, counts)
        got = got + (converged,)
        got_all[name] = got
        assert got == EXPECTED[name], (name, got)
        rows.append((name, got))
        print(f"{name:22s} error {got[0]:>5s} HU   soft {got[1]:>5s}  lung {got[2]:>5s}  bone {got[3]:>6s}   misfit {got[4]}   converged {got[5]}")
        return left

    x_true = scale * (1 + truth / 1000)
    record("the truth itself", x_true, data["I"], None)
    record("fbp", np.asarray(base["fbp"]), data["I"], None)
    runs["fbp"] = hu(np.asarray(base["fbp"]))
    for ltv in SWEEP:
        prog = sel.load(out / "dicom.sel").edit(ltv=f"ltv = {ltv}")
        w = prog.run("tvct")
        x = np.asarray(w["x"], float)
        left = record(f"tv {ltv}", x, data["I"], w.converged)
        if ltv == 0.024:
            # the driver's misfit is the fit term of sel's objective
            tv = np.sum(np.sqrt((x[1:, :-1] - x[:-1, :-1]) ** 2 + (x[:-1, 1:] - x[:-1, :-1]) ** 2 + 1e-8))
            mine = 0.5 * np.sum(left ** 2 * data["I"]) / I0 + ltv * tv
            assert abs(mine - float(w.objective)) < 1e-9 * abs(mine), "the driver's misfit is not sel's fit term"
        (out / f"tv_{ltv}.witness.txt").write_text(f"{w}\n")
        runs[f"tv_{ltv}"] = hu(x)
    # the check on the test: counts made with the program's own projector from the 64 by 64 truth
    own = np.maximum(np.random.default_rng(0).poisson(I0 * np.exp(-(A @ x_true.ravel()).reshape(data["I"].shape))).astype(float), 1)
    np.savez(out / "own_data.npz", I=own, th=data["th"], s=data["s"], c=data["c"])
    (out / "own.sel").write_text((out / "dicom.sel").read_text().replace("dicom_data.npz", "own_data.npz"))
    w = sel.load(out / "own.sel").run("tvct")
    record("the truth, own projector", x_true, own, None)
    record("tv 0.024, own projector", np.asarray(w["x"], float), own, w.converged)
    runs.update(penalty=np.array(SWEEP),
                err_all=np.array([float(got_all[f"tv {l}"][0]) for l in SWEEP]),
                err_soft=np.array([float(got_all[f"tv {l}"][1]) for l in SWEEP]),
                err_lung=np.array([float(got_all[f"tv {l}"][2]) for l in SWEEP]),
                err_bone=np.array([float(got_all[f"tv {l}"][3]) for l in SWEEP]))
    np.savez(out / "dicom_runs.npz", **runs)
    table = ["| Picture | Error, whole slice (HU) | Soft tissue | Lung | Bone | Misfit | Says |", "|---|---:|---:|---:|---:|---:|---|"]
    for name, got in rows:
        says = "" if got[5] is None else ("converged" if got[5] else "NOT converged")
        table.append(f"| {name} | {got[0]} | {got[1]} | {got[2]} | {got[3]} | {got[4]} | {says} |")
    (out / "summary.md").write_text("\n".join(table) + "\n")
    print(f"all {len(rows)} results match the pinned values; handouts in {out}/")


if __name__ == "__main__":
    main()
