# Inverse problems and imaging, lab 04: a real slice, and where the error lives

## One error number is an average over places that behave differently

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in imaging, medical physics or applied mathematics.
**Prerequisites:** [lab 00](../lab00-ct/README.md), whose program this is. Hounsfield units help and are explained below.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6, pydicom 3.0.2 (only to rebuild the data file). Every number in this lab was produced by the driver in section 9 on 2026-12-24.

**Not for clinical use.** This is a teaching exercise on one small slice.

---

## 1. The claim

Labs 00 to 03 looked at the leftover. This lab applies the same habit to the other number people quote: the error. A reconstruction's error against the truth is one number averaged over the whole picture, and a picture is made of regions that respond differently to the same setting. The setting that is best on average can be poor exactly where someone needs to look. The remedy is the course's remedy: break the number down by place, and draw it.

Students see this with **lab 00's program, unchanged**, on a real CT slice, with one number varied: the total-variation penalty.

### The same five reconstructions, scored four ways

Error in Hounsfield units (HU), against the slice itself.

| Penalty | Whole slice | Soft tissue | Lung | Bone | Misfit |
|---:|---:|---:|---:|---:|---:|
| 0.006 | 54.5 | 51.9 | 49.9 | 76.1 | 0.81 |
| 0.012 | 39.7 | 34.9 | 36.1 | **68.4** | 0.94 |
| 0.024, as given | **35.9** | **28.9** | **31.9** | 74.3 | 1.08 |
| 0.048 | 38.3 | **28.9** | 33.3 | 89.4 | 1.21 |
| 0.096 | 43.5 | 31.9 | 36.5 | 110.2 | 1.38 |

The whole-slice error picks 0.024. Bone is best at half that, and by 0.096 its error is 61% above its best while the whole-slice figure is 21% above its own. Soft tissue cannot tell 0.024 from 0.048.

### Teaching objective in one sentence

Students should leave able to ask of any single quality figure "averaged over what?", and to break it down by region before choosing a setting by it.

---

## 2. The source

Included in [`handouts/dicom.sel`](handouts/dicom.sel), with its data in [`handouts/dicom_data.npz`](handouts/dicom_data.npz). It is lab 00's `ct.sel` with six numbers changed in its first ten lines (the file it reads, the photon count, the size, the number of views, and the two penalties and `eps` as sel's gallery sets them for this slice). From `p = ...` down it is the same program.

```math
\begin{aligned}
\mathrm{ridge}&=\arg\min_{x\in\mathbb R^{m\times m}}\ \mathrm{fid}(x)+\tfrac12\,l_2\sum_{ij}x_{ij}^2,\qquad \mathrm{tvct}=\arg\min_{x\in\mathbb R^{m\times m},\ x\ge0}\ \mathrm{fid}(x)+l_{tv}\,\mathrm{tv}(x) \\
\mathrm{fid}(x)&=\tfrac12\sum_{v,t}\frac{I_{vt}}{I_0}\Big(\sum_{ij}A_{vtij}\,x_{ij}-p_{vt}\Big)^2,\qquad p=-\log(I/I_0) \\
\mathrm{tv}(x)&=\sum_{i=0}^{m-2}\sum_{j=0}^{m-2}\sqrt{(x_{i+1,j}-x_{ij})^2+(x_{i,j+1}-x_{ij})^2+\mathrm{eps}} \\
A_{vtij}&=\max\big(0,\ 1-|c_j\cos\mathit{th}_v+c_i\sin\mathit{th}_v-s_t|\big)
\end{aligned}
```

```sel
I  = npz("dicom_data.npz", "I")
th = npz("dicom_data.npz", "th")
s  = npz("dicom_data.npz", "s")
c  = npz("dicom_data.npz", "c")
I0 = 20000.0
m = 64
V = 90
l2 = 12.0
ltv = 0.024
eps = 0.00000001

p       = -log(I / I0)

A[v, t, i, j] = max(0, 1 - abs(c[j] cos(th[v]) + c[i] sin(th[v]) - s[t]))
proj(x)[v, t] = A[v, t, i, j] x[i, j]
back(q)[i, j] = (pi / V) A[v, t, i, j] q[v, t]

H[t, r] = h(abs(s[t] - s[r]))
h(n)    = (n = 0) * 0.25 - (sin(pi n / 2) / (pi max(n, 1)))^2
blur    = back(p)
fbp     = back(p H)

fid(x)  = 0.5 sum(I / I0 * (proj(x) - p)^2)
tv(x)   = +[i: 0..m-2, j: 0..m-2]
          sqrt((x[i+1, j] - x[i, j])^2 + (x[i, j+1] - x[i, j])^2 + eps)

ridge   = @[x: [m, m]]      fid(x) + 0.5 l2 sum(x^2)
tvct    = @[x: [m, m] >= 0] fid(x) + ltv tv(x)

ridge via newton
tvct  via lbfgs
```

```math
\begin{aligned}
p&=-\log(I/I_0),\qquad \mathrm{fbp}=\tfrac{\pi}{V}A^{\top}(pH)\\[2pt]
\mathrm{tvct}&=\arg\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}\tfrac{I}{I_0}\,(Ax-p)^2+\lambda\sum_{i,j}\sqrt{(x_{i+1,j}-x_{i,j})^2+(x_{i,j+1}-x_{i,j})^2+\epsilon}
\end{aligned}
```

Things to know before class:

- **The slice is real.** It is a 128 by 128 chest CT image: a vertebra with the spinal canal, ribs, the aorta, lung on both sides, and the muscles of the back. Its source and credit are in section 7.
- **The scan is simulated.** The driver's recipe (sel's gallery's) takes line integrals through the full-resolution slice along 90 directions, and draws Poisson counts at 20,000 photons per ray. Those counts are `I`.
- **The reconstruction is 64 by 64,** half the slice's resolution. The truth it is scored against is the slice averaged down to 64 by 64.
- **Hounsfield units** put water at 0 and air at -1000. In this slice soft tissue runs from about -107 to 94 (the middle 90% of it), lung is below -500, and bone averages 508.
- **A "window" is a choice of grey scale.** A wide window (-1000 to 1200) shows everything from air to bone. A soft-tissue window (-160 to 240) spends all the greys on the range where muscle, fat and blood differ.
- **Tissue classes are set from the truth:** soft tissue between -150 and 150 (2447 pixels), lung below -500 (883), bone above 300 (246), of 4096.

---

## 3. Measured results

Produced by the driver in section 9. Errors are root mean square, in HU. The misfit is lab 00's: the mean over rays of (predicted - measured)², weighted by the counts; noise alone gives about 1.

| Picture | Whole slice | Soft tissue | Lung | Bone | Misfit | Says |
|---|---:|---:|---:|---:|---:|---|
| the truth itself | 0.0 | 0.0 | 0.0 | 0.0 | 1.17 | |
| `fbp` | 60.8 | 65.8 | 44.8 | 64.3 | 2.64 | |
| `tvct`, penalty 0.006 | 54.5 | 51.9 | 49.9 | 76.1 | 0.81 | converged |
| `tvct`, penalty 0.012 | 39.7 | 34.9 | 36.1 | 68.4 | 0.94 | converged |
| `tvct`, penalty 0.024 | 35.9 | 28.9 | 31.9 | 74.3 | 1.08 | converged |
| `tvct`, penalty 0.048 | 38.3 | 28.9 | 33.3 | 89.4 | 1.21 | converged |
| `tvct`, penalty 0.096 | 43.5 | 31.9 | 36.5 | 110.2 | 1.38 | converged |

A check on the test itself: the same reconstruction on counts made with the program's own projector from the 64 by 64 truth.

| Counts made by | Whole slice | Soft tissue | Lung | Bone | Misfit | The truth's misfit | Says |
|---|---:|---:|---:|---:|---:|---:|---|
| line integrals of the full slice | 35.9 | 28.9 | 31.9 | 74.3 | 1.08 | 1.17 | converged |
| the program's own projector | 36.0 | 28.3 | 31.4 | 80.3 | 0.94 | 1.01 | NOT converged |

Other measurements used in the session: within soft tissue the truth has a standard deviation of 63.8 HU. In bone, the mean error (not the root mean square) is -14.0 HU at penalty 0.024 and -49.6 HU at 0.096: bone reads low, and lower as the penalty grows.

What sel prints for the program as given ([`handouts/tv_0.024.witness.txt`](handouts/tv_0.024.witness.txt)):

```text
argmin tvct: objective 0.368039 via lbfgs
  converged in 188 iterations, gradient norm 6.24e-07
  x = array(64, 64)
  note: local search; convexity is not checked, so this may be a local optimum; a search for a saddle along the constraints found none, but there are too many unknowns to rule one out; the objective is not smooth (abs, max), so the gradient test of convergence is unreliable -- check the solution directly; the simple bounds are enforced by L-BFGS-B projection
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab04_dicom.py lab04_out

The driver takes about 45 seconds and 2.5 GB of memory on the machine used here. It reads the data file in `handouts/` and checks all nine results against pinned values. If it fails, update this document before teaching.

To rebuild the data file from the DICOM slice and check that the one in `handouts/` is what that gives:

    pip install pydicom
    python3 lab04_dicom.py lab04_out --from-dicom

**Students** need only the handouts: `dicom.sel`, the five `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** each solve takes a few seconds once the projector is built.

```text
sel> :load handouts/dicom.sel
sel> tvct
sel> ltv = 0.096
sel> tvct
```

[`handouts/dicom_runs.npz`](handouts/dicom_runs.npz) holds what the figures draw, all in HU: `truth`, `fbp`, each reconstruction (`tv_0.006` to `tv_0.096`), the three tissue masks, and the error curves against `penalty`. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 10: the same program

Put `dicom.sel` beside lab 00's `ct.sel`. Students find what changed: the numbers at the top. Explain Hounsfield units and what a window is.

### 10 to 25: does it look right?

Show the top row of [`handouts/two_windows.png`](handouts/two_windows.png) only:

<img src="handouts/two_windows.png" width="640" alt="Four grey pictures of a chest slice. Top row, wide window: the slice and its total-variation reconstruction look alike, with a bright vertebra around a dark round canal, dark lung at the upper corners and grey muscle below. Bottom row, soft-tissue window: bone is solid white and lung solid black. In the slice the muscle below the vertebra has fine horizontal streaks and distinct darker bands. In the reconstruction the muscle is smooth flat patches with a few dark blobs, and the streaks are gone">

In the wide window the reconstruction looks like the slice. Give the error: 35.9 HU, on a scale that runs from -1000 to over 1000. Let the class agree it is good.

Then the bottom row: the same two pictures in the soft-tissue window. The streaks in the back muscles are gone, replaced by flat patches. Give the error within soft tissue, 28.9 HU, and the spread of soft tissue itself, 63.8 HU.

Ask:

> The error got smaller, from 35.9 to 28.9, and the picture got worse. What changed?

What changed is the scale it is read against. An error of 29 HU is nothing across 2000 and nearly half the spread across soft tissue.

### 25 to 45: one setting, four scores

Students predict: as the penalty grows, which tissue suffers first?

Show [`handouts/error_by_tissue.png`](handouts/error_by_tissue.png):

<img src="handouts/error_by_tissue.png" width="760" alt="Left: four curves of error against the penalty on a log axis. Whole slice, soft tissue and lung are shallow bowls with their lowest points near 0.024, between 29 and 36. Bone lies far above them, lowest at 0.012 at 68, and climbs to 110 at 0.096. Right: a map of the error at penalty 0.024 in red and blue: pale almost everywhere, with strong red and blue pixels strung along the outline of the vertebra and the edges of the lung">

Put up the table of section 1. Students mark each column's best row:

- whole slice: 0.024;
- soft tissue: 0.024 and 0.048, equal to one decimal place;
- bone: 0.012.

Someone choosing by the whole-slice error picks 0.024. Someone reading bone would have chosen half that, and at 0.096 would be looking at an error of 110 HU where the whole-slice figure says 43.5.

Ask why the whole-slice figure tracks soft tissue. Count the pixels: 2447 soft, 246 bone. The average is mostly a soft-tissue average.

### 45 to 60: draw the error

Right panel of `error_by_tissue.png`. The error is pale over most of the slice and strong along the outline of the vertebra and the lung edges.

Ask what total variation does to an edge that it does not do to a flat region. It charges for the height of every step, so it shaves the tops off bright, thin structures. Give the mean error in bone: -14.0 HU at 0.024 and -49.6 HU at 0.096. Bone reads low, and that is a bias, not noise: averaging more scans would not remove it.

A sentence for students:

> An average hides where; a root mean square hides which way.

### 60 to 75: two checks on the test

**The misfit.** The truth's own misfit is 1.17. Students find the penalty whose misfit is nearest: 0.024 (1.08) and 0.048 (1.21) bracket it. Here, matching the truth's misfit lands on the penalty with the lowest whole-slice error. Ask whether that helps the person reading bone. It does not: the misfit is one more whole-picture average.

**The projector.** Tell the class how a careless test would have made the counts: by applying the program's own projector to the 64 by 64 truth. Students predict how much better the reconstruction would score.

Show the second table of section 3. The whole-slice error is 36.0 against 35.9: no better. The truth's misfit falls from 1.17 to 1.01, which is what removing the model's error should do. And bone gets worse, 80.3 against 74.3, with a different draw of the noise.

Two things for students to take from that. The check was worth running because the answer was not known in advance. And its result is for this slice at this resolution; it does not show that the shortcut is safe in general.

### 75 to 90: exit ticket

Students answer on paper:

1. A paper reports "RMSE 36 HU" for a reconstruction method. Write two questions you would ask the authors.
2. Why is the whole-slice error nearly the soft-tissue error?
3. In lab 00 you chose a penalty by the error against a phantom. What would you do differently now?

Expected: over which region, and in which window is the picture meant to be read; is the error a bias or a scatter. Because most pixels are soft tissue. Score by region, or by the task, and look at the error map.

---

## 6. What students hand back

One page, using the tables in section 3 and both figures.

1. For a radiologist reading bone and one reading muscle, recommend a penalty each, citing the table. Say what each gives up.
2. Explain, using the error map, why bone has the largest error in every row of the table.
3. The own-projector reconstruction reports `NOT converged`. State what you can and cannot conclude from its row.
4. Propose one figure of merit that would have picked a good penalty for bone, and say what it would cost elsewhere.

**Grading.** For question 1: 0.012 for bone (68.4, at the cost of 34.9 in soft tissue against 28.9); 0.024 or 0.048 for muscle. For question 2: bone is thin and bright, so most of its pixels are edge pixels, and the error map shows the error on edges. For question 3: its numbers are the numbers of a stopped search and may not be the minimiser's; the comparison with the first row is weaker for it. A student who chooses a setting by the whole-slice error without saying what the picture is for has missed the lab.

---

## 7. Instructor notes

- **The slice and its credit.** `handouts/dicom_data.npz` is derived from `CT_small.dcm`, a test file distributed with pydicom. pydicom's own notes say it was downsized to 128 by 128 from `CT1_UNC` in the NEMA DICOM working group 4 sample data sets, and that its author believes there is no restriction on such use. The file here holds the simulated counts and the slice averaged to 64 by 64, not the DICOM file.
- **The own-projector solve reports `NOT converged`** on both sel versions, where the same penalty on the real counts converges. The guide shows it as it came. I did not rerun it with more iterations.
- **The witness note says the gradient test of convergence is unreliable** for this objective because it is not smooth. `converged` in the tables is what sel printed, subject to that note.
- **Every number is for one draw of the noise.** The 0.1 HU difference between the two projector rows is far inside what another draw would change; I did not measure how far.
- **"Matching the truth's misfit picks the best penalty"** is true of this table. It is known in the literature as the discrepancy principle; in practice the truth's misfit is not available and the expected value, 1, stands in for it. Here that would pick between 0.012 and 0.024.
- **The tissue thresholds are the driver's.** They are applied to the 64 by 64 truth, so a pixel that is half bone counts as soft tissue or is left out.
- **Total variation "shaves" thin bright structures** is the standard account and agrees with the measured mean error in bone. I did not test it on a structure of known width.
- **`ridge` is in the program and is not run by the driver.** It takes about a minute on its own.

---

## 8. Checklist

- [ ] The driver runs and prints `all 9 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `dicom.sel`, the five `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The bottom row of `two_windows.png` is covered until the class has agreed the top row looks right.
- [ ] Students have predicted the own-projector result before seeing it.

---

## 9. The driver

[`lab04_dicom.py`](lab04_dicom.py). It needs only sel (which comes with sellab) and numpy, and `handouts/dicom.sel` and `handouts/dicom_data.npz`; with `--from-dicom` it also needs pydicom. It writes the program and data, one file per solve holding what sel printed, and `dicom_runs.npz` into the folder it is given, along with a `summary.md` holding the tables of section 3.
