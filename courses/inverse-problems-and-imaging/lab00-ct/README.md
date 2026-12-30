# Inverse problems and imaging, lab 00: the smallest residual is not the best picture

## What a reconstruction leaves over, and how to read it

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in imaging, medical physics, signal processing or applied mathematics.
**Prerequisites:** [Selections and solvers](../../selections-and-solvers/README.md), in particular lab 02 (what a fit leaves over) and lab 03 (choosing a penalty). Line integrals; Poisson noise.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

In an inverse problem the answer is a picture and the data are something else: here, photon counts along rays. A reconstruction is judged first by how well its own projections match the counts. That match can be driven as low as you like, and the picture gets worse as it goes. What is left over has to be read as a picture in its own right: it should look like the noise the instrument makes, and where it does not, the pattern says whether the reconstruction or the model is at fault.

Students see this with **one program** that reconstructs a 48 by 48 slice from 30 views, and one number in it that changes: the strength of the penalty.

### What the leftover shows

| Reconstruction | Misfit | Error against the phantom | What its leftover looks like |
|---|---:|---:|---|
| TV penalty 0.003 | 1.25 | 0.00777 | too quiet in the middle: it has fitted the noise |
| TV penalty 0.1, as given | 2.20 | 0.00207 | noise, and two thin stripes |
| the phantom itself | 2.46 | 0 | noise, and the same two stripes |
| TV penalty 3 | 26.41 | 0.01026 | the anatomy |

The misfit is the mean over rays of the squared leftover in units of that ray's photon noise; noise alone would give about 1. The lowest misfit in the table belongs to the second-worst picture, and the true picture does not have a misfit of 1.

### Teaching objective in one sentence

Students should leave able to say what a reconstruction's leftover ought to look like, to tell over-fitting from under-fitting from a model that is itself approximate, and to distrust a single misfit number.

---

## 2. The source

Included in [`handouts/ct.sel`](handouts/ct.sel), with its data in [`handouts/ct_data.npz`](handouts/ct_data.npz) (the driver writes both). It is `ct.sel` from sel's gallery with ten lines added at the top to read the counts and set the constants.

```math
\begin{aligned}
\mathrm{ridge}&=\arg\min_{x\in\mathbb R^{m\times m}}\ \mathrm{fid}(x)+\tfrac12\,l_2\sum_{ij}x_{ij}^2,\qquad \mathrm{tvct}=\arg\min_{x\in\mathbb R^{m\times m},\ x\ge0}\ \mathrm{fid}(x)+l_{tv}\,\mathrm{tv}(x) \\
\mathrm{fid}(x)&=\tfrac12\sum_{v,t}\frac{I_{vt}}{I_0}\Big(\sum_{ij}A_{vtij}\,x_{ij}-p_{vt}\Big)^2,\qquad p=-\log(I/I_0) \\
\mathrm{tv}(x)&=\sum_{i=0}^{m-2}\sum_{j=0}^{m-2}\sqrt{(x_{i+1,j}-x_{ij})^2+(x_{i,j+1}-x_{ij})^2+\mathrm{eps}} \\
A_{vtij}&=\max\big(0,\ 1-|c_j\cos\mathit{th}_v+c_i\sin\mathit{th}_v-s_t|\big)
\end{aligned}
```

```sel
I  = npz("ct_data.npz", "I")
th = npz("ct_data.npz", "th")
s  = npz("ct_data.npz", "s")
c  = npz("ct_data.npz", "c")
I0 = 5000.0
m = 48
V = 30
l2 = 6.0
ltv = 0.1
eps = 0.000001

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
p&=-\log(I/I_0),\qquad (Ax)_{v,t}=\sum_{i,j}A_{v,t,i,j}\,x_{i,j}\\
\mathrm{fid}(x)&=\tfrac12\sum_{v,t}\frac{I_{v,t}}{I_0}\,\big((Ax)_{v,t}-p_{v,t}\big)^2,\qquad
\mathrm{TV}_\epsilon(x)=\sum_{i,j}\sqrt{(x_{i+1,j}-x_{i,j})^2+(x_{i,j+1}-x_{i,j})^2+\epsilon}\\[4pt]
\text{ridge}&=\arg\min_{x}\ \mathrm{fid}(x)+\tfrac{\lambda_2}{2}\lVert x\rVert^2,\qquad
\text{tvct}=\arg\min_{x\ge 0}\ \mathrm{fid}(x)+\lambda_{\mathrm{TV}}\,\mathrm{TV}_\epsilon(x)
\end{aligned}
```

Things to know before class:

- **`I` holds photon counts, 30 views by 71 detector bins: 2130 rays.** `p = -log(I / I0)` turns each count into a line integral of density (Beer-Lambert).
- **`A` is the projector:** how much each of the 2304 pixels contributes to each ray. `proj(x)` is the sinogram the picture `x` would produce.
- **There are more unknowns than rays** (2304 against 2130), and the rays are noisy. Something beyond the data must choose among pictures; that is the penalty.
- **`fid` weights each ray by its count.** A ray that passed more photons is known better.
- **`fbp` is a formula, not a selection:** filtered backprojection. `ridge` and `tvct` are selections.
- **The counts were not made with `A`.** The driver computes exact line integrals through six ellipses and draws Poisson counts from them. The program's projector is a model of the scanner, as it would be in practice. Students are not told this until minute 60.

---

## 3. Measured results

Produced by the driver in section 9. "Misfit" and "leftover" are computed by the driver in numpy with the program's own projector; "error" is the root mean square difference from the phantom, which the program never sees.

| Picture | Misfit | Error against the phantom | Says |
|---|---:|---:|---|
| the phantom itself | 2.46 | 0 | |
| `fbp` | 1.67 | 0.00414 | a formula: no report |
| `ridge` | 2.60 | 0.00424 | converged |

| TV penalty | Misfit | Error against the phantom | Says |
|---:|---:|---:|---|
| 0.003 | 1.25 | 0.00777 | NOT converged in 201 iterations, gradient norm 1.64e-06 |
| 0.01 | 1.47 | 0.00455 | converged in 100 iterations |
| 0.03 | 1.80 | 0.00274 | converged in 89 iterations |
| 0.1, as given | 2.20 | 0.00207 | converged in 127 iterations |
| 0.3 | 3.38 | 0.00311 | NOT converged in 169 iterations, gradient norm 7.72e-06 |
| 1 | 9.58 | 0.00641 | converged in 184 iterations |
| 3 | 26.41 | 0.01026 | converged in 221 iterations |

The misfit falls with every reduction of the penalty. The error is lowest at 0.1 and rises on both sides. The phantom's densities run from 0 to about 0.1, so an error of 0.002 is about two per cent of the range.

Two of the seven solves report `NOT converged`. Their pictures are in the table as they stood when the solver stopped, and the lab says so where it uses them.

What sel prints for the program as given ([`handouts/tvct_0.1.witness.txt`](handouts/tvct_0.1.witness.txt)):

```text
argmin tvct: objective 1.6583 via lbfgs
  converged in 127 iterations, gradient norm 4.48e-07
  x = array(48, 48)
  note: local search; convexity is not checked, so this may be a local optimum; a search for a saddle along the constraints found none, but there are too many unknowns to rule one out; the objective is not smooth (abs, max), so the gradient test of convergence is unreliable -- check the solution directly; the simple bounds are enforced by L-BFGS-B projection
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab00_ct.py lab00_out

The driver takes about 30 seconds. It checks all ten results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `ct.sel`, the eight `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory:

```text
sel> :load handouts/ct.sel
sel> tvct
sel> :panel the picture ; ; ; bare, equal
sel> :add image x ; range=0..0.1, cmap=gray
sel> :figure
sel> ltv = 0.003
sel> tvct
```

[`handouts/ct_runs.npz`](handouts/ct_runs.npz) holds what the figures draw: the phantom (`truth`), the measured sinogram, each picture (`fbp`, `ridge`, `tv_0.003` to `tv_3.0`), each one's leftover ray by ray in units of that ray's noise (`left_truth`, `left_fbp`, `left_tv_...`), and the sweep (`ltv`, `misfit`, `error` in thousandths, `misfit_truth`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: read the source

Walk through `ct.sel` from the top. Students identify the data, the projector, the two selections and their penalties. Have them count: 2130 rays, 2304 unknowns. Ask what follows from that before any noise is considered.

### 15 to 25: one reconstruction

Run `tvct`, or hand out its answer and the lower-left panel of `four_pictures.png` alone. It converged in 127 iterations.

Read the note with the class. It is the longest in either course so far, and it says three separate things: local search; a saddle check that could not be completed for this many unknowns; and that the objective is not smooth, "so the gradient test of convergence is unreliable -- check the solution directly". Ask what "directly" could mean when the answer is a picture.

### 25 to 40: turn the penalty down

Ask how to judge the picture without knowing the truth. Lead to the misfit: project the picture, subtract the measured sinogram, and scale each ray by its own noise. Define the number: about 1 if only noise is left.

As given, the misfit is 2.20. Students predict what happens to the misfit, and to the picture, as the penalty is reduced. Then show the left panel of [`handouts/misfit_and_error.png`](handouts/misfit_and_error.png), and the top row of [`handouts/four_pictures.png`](handouts/four_pictures.png):

<img src="handouts/four_pictures.png" width="640" alt="Four grey pictures of an elliptical slice with two dark lobes, a bright disc at the top and a faint one at the bottom. The phantom is clean. Penalty 0.003 is the same anatomy covered in speckle, with a bright ragged rim. Penalty 0.1 is clean with slightly soft edges. Penalty 3 is a featureless grey ellipse">

At penalty 0.003 the misfit is 1.25, the closest to 1 in the sweep, and the picture is covered in speckle. (That solve reports NOT converged; more iterations would lower its misfit further.)

Ask:

> The misfit says this picture explains the data best. What is it explaining?

### 40 to 55: both curves

Show both panels of `misfit_and_error.png`:

<img src="handouts/misfit_and_error.png" width="760" alt="Left: the misfit against the penalty on log axes, rising steadily from 1.25 at penalty 0.003 to 26 at penalty 3, crossing a dashed line at 2.46 marked as the phantom itself between penalties 0.1 and 0.3. Right: the error against the phantom, falling from 7.8 thousandths at penalty 0.003 to a minimum of 2.1 at penalty 0.1 and rising to 10.3 at penalty 3">

The misfit only falls as the penalty shrinks. The error against the phantom, which no one has outside a classroom, has a minimum at 0.1. This is lab 03 of the foundation course again: the training error only improves, and the quantity you care about turns.

Ask where on the left-hand curve the best picture sits, and whether anything about the curve marks the spot. Nothing does. Then point to the dashed line.

### 55 to 70: the phantom does not fit either

The dashed line is the misfit of the phantom itself, projected with the program's `A`: **2.46**. The true picture does not explain the data to within the noise.

Now tell the class how the counts were made: exact line integrals through ellipses, then Poisson counts. The program's projector spreads each pixel over two detector bins; it is a model. Show [`handouts/what_is_left.png`](handouts/what_is_left.png):

<img src="handouts/what_is_left.png" width="760" alt="Four maps of the leftover, 30 views by 71 detector bins, red for positive and blue for negative. Penalty 0.003: pale in the middle with two thin dark wavering stripes near bins 16 and 54. Penalty 0.1: speckle throughout and the same two stripes. The phantom itself: speckle and the same two stripes. Penalty 3: broad solid bands of red and blue tracing the anatomy across all views">

Read the four maps:

- **The phantom itself:** even speckle, and two thin stripes that wander with the view. The stripes are the outer edge of the body, where a pixel grid cannot follow an ellipse. They are in the model, not the picture.
- **Penalty 0.1:** the same speckle and the same two stripes. Its leftover looks like the truth's.
- **Penalty 0.003:** the stripes are still there, and the middle has gone pale. A leftover quieter than the noise means the picture has absorbed the noise.
- **Penalty 3:** broad bands. The anatomy is in the leftover because it is missing from the picture.

A sentence for students:

> The leftover of a good reconstruction looks like the leftover of the truth, and that need not look like nothing.

### 70 to 80: three methods

Put up the first table of section 3. `fbp` has the lowest misfit of the three (1.67) and about the same error as `ridge` (0.0041 against 0.0042); `tvct` has a higher misfit than `fbp` and half the error. Ask the class to rank the three by misfit and by error, and to say what the two rankings share. (Nothing.)

### 80 to 90: exit ticket

Students answer on paper:

1. A reconstruction's misfit is 0.6. What has happened?
2. A reconstruction's misfit is 2.4 and you are told the scanner model is exact. What do you conclude? What if you are told it is approximate?
3. Describe in words the leftover map you would hope to see.

Expected: it has fitted noise; the picture has structure the data do not support. With an exact model, 2.4 means the picture is missing something; with an approximate one it may be the model, and the map has to be read to tell. For the third: even speckle with no pattern that follows the anatomy, plus whatever the truth would leave under this model.

---

## 6. What students hand back

One page, using the tables in section 3 and the three figures.

1. Rank the seven TV reconstructions by misfit and by error against the phantom. Say in one sentence why the two orders differ.
2. In `what_is_left.png`, the stripes near bins 16 and 54 appear in three of the four maps. Argue from that whether they come from the reconstruction or the model.
3. You have no phantom. Using only the leftover maps, which of penalties 0.003, 0.1 and 3 would you choose, and on what evidence?
4. The solve at penalty 0.003 reports `NOT converged in 201 iterations`. Would running it to convergence make its picture better or worse? Give your reasoning.

**Grading.** For question 2: they appear for the phantom itself, so no picture could remove them under this projector. For question 3, look for the argument from pattern: 3 leaves anatomy, 0.003 is quieter than noise in the middle, 0.1 leaves speckle. For question 4, either answer can earn full marks if reasoned: further iterations lower the objective, which at so small a penalty is nearly the misfit alone, so the picture would fit the noise more closely. I did not run it. A student who chooses 0.003 because its misfit is nearest 1 has missed the lab.

---

## 7. Instructor notes

- **"About 1 for noise alone" is the usual approximation** for counts in the thousands: the variance of `-log(I / I0)` is close to `1 / I`. The counts here run from 669 to 5225. One check supports it: over the ten outermost detector bins, which see no body, the mean squared leftover is 0.95 to 0.97 for every picture measured.
- **The phantom's misfit of 2.46 mixes two things:** photon noise, which would give about 1, and the gap between exact line integrals and the pixel projector. The driver does not separate them. The stripes are where the second is visible.
- **"Too quiet in the middle" was measured.** Over detector bins 25 to 45 the mean squared leftover is 0.38 at penalty 0.003, against 1.56 at penalty 0.1 and 1.37 for the phantom itself.
- **The stripes' explanation is mine, from the picture.** They sit at the outer boundary of the largest ellipse, where the density steps from 0 to 0.05. I did not test it by, say, reprojecting a finer grid.
- **The two NOT converged solves stopped at sel's iteration limit** for this method. Their gradients (`1.64e-06`, `7.72e-06`) are of the same order as the converged ones'. The lab uses the picture at 0.003 as an example of over-fitting; it is over-fitted as it stands and I make no claim about its limit.
- **"The error is lowest at 0.1" is over seven penalties,** spaced by factors of about three. sel's gallery notes that 0.1 was tuned for error on a different noise draw of this phantom.
- **`A` is stored densely,** 2130 by 2304. That is fine here and does not scale; the gallery's README says the same.
- **Laptop variant:** loading `ct.sel` builds `A` and takes a few seconds; each `tvct` takes one to two seconds on the machine used here.

---

## 8. Checklist

- [ ] The driver runs and prints `all 10 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `ct.sel`, the eight `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The phantom panel and the error curve are held back until minute 40.
- [ ] How the counts were made is held back until minute 55.

---

## 9. The driver

[`lab00_ct.py`](lab00_ct.py). It needs only sel (which comes with sellab) and numpy. It makes the phantom and the counts by the recipe of sel's gallery example, writes the source, its data, one file per solve holding what sel printed, and `ct_runs.npz` into the folder it is given, along with a `summary.md` holding the tables of section 3.
