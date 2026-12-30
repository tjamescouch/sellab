# Inverse problems and imaging, lab 02: what the denoiser took away

## The removed part is a picture, and it should be a picture of the noise

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in imaging, signal processing or applied mathematics.
**Prerequisites:** [lab 00](../lab00-ct/README.md) and [lab 01](../lab01-xray/README.md). Gradients of an image.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A denoiser splits a noisy picture into two: what it kept and what it removed. The kept part is what everyone looks at. The removed part is the leftover of labs 00 and 01, and it has a job description: it should be the noise, all of the noise, and nothing but the noise. Where the removed part shows the outline of something in the scene, the denoiser has taken signal. Where it shows the instrument's faults, it has done its work, even though that is structure too.

Students see this with **one program** holding five denoisers that differ in one term each, run on one noisy picture.

### What each removed, against what the noise put there

Root mean square of the removed part in three kinds of place. The first row is the target.

| | Flat regions | Next to an edge | At the 64 spikes | Error against the clean picture |
|---|---:|---:|---:|---:|
| **the noise itself** | 0.054 | 0.055 | 0.895 | |
| `tikhonov` | 0.098 | 0.304 | 0.752 | 0.1320 |
| `laplacian` | 0.081 | 0.307 | 0.809 | 0.1200 |
| `tv` | 0.063 | 0.112 | 0.626 | 0.0743 |
| `huber_tv` | 0.060 | 0.127 | 0.619 | 0.0762 |
| `l1_tv` | 0.045 | 0.060 | 0.832 | 0.0419 |

`tikhonov` removes five and a half times the noise next to edges: it has taken the edges. `tv` removes twice the noise there and too little at the spikes. `l1_tv` is closest to the target in all three columns and has the lowest error.

### Teaching objective in one sentence

Students should leave able to judge a denoiser by drawing what it removed, and to say which structure in that picture belongs to the noise and which to the scene.

---

## 2. The source

Included in [`handouts/denoise.sel`](handouts/denoise.sel). It is `denoise.sel` from sel's gallery, unchanged. It builds its own picture and its own noise, so there is no data file.

```math
\begin{aligned}
\mathrm{tikhonov}&=\arg\min_u\ \mathrm{fid2}(u)+\mathrm{lam\_h1}\sum g_2(u) \\
\mathrm{laplacian}&=\arg\min_u\ \mathrm{fid2}(u)+\mathrm{lam\_h2}\sum\,(Lu+uL)^2,\qquad L=-D^\top D \\
\mathrm{tv}&=\arg\min_u\ \mathrm{fid2}(u)+\mathrm{lam\_tv}\sum\sqrt{g_2(u)+\mathrm{eps}} \\
\mathrm{huber\_tv}&=\arg\min_u\ \mathrm{fid2}(u)+\mathrm{lam\_tv}\sum h,\qquad h=\begin{cases}r^2/(2\delta)&r\le\delta\\ r-\delta/2&r\gt\delta\end{cases},\quad r=\sqrt{g_2(u)+\mathrm{eps}} \\
\mathrm{l1\_tv}&=\arg\min_u\ \mathrm{fid1}(u)+\mathrm{lam\_l1}\sum\sqrt{g_2(u)+\mathrm{eps}} \\
\mathrm{fid2}(u)&=\tfrac12\sum\,(u-y)^2,\qquad \mathrm{fid1}(u)=\sum\sqrt{(u-y)^2+\mathrm{eps}},\qquad g_2(u)=(Du)^2+(uD^\top)^2 \\
&\text{squares, roots and }h\text{ are taken entry by entry, and }\textstyle\sum\text{ adds up all the entries}
\end{aligned}
```

```sel
N      = 48
eps    = 1e-4
delta  = 0.06
lam_h1 = 1.5
lam_h2 = 2.0
lam_tv = 0.22
lam_l1 = 0.70

xs[i: 0..N-1] = i / (N - 1)
onrmp(i, j) = 1.0 * (xs[j] < 0.5)
onplt(i, j) = 1.0 * ((i >= 6) * (i <= 19) * (j >= 27) * (j <= 41))
ondsk(i, j) = 1.0 * ((xs[j] - 0.72)^2 + (xs[i] - 0.72)^2 < 0.14^2)
clean[i: 0..N-1, j: 0..N-1] =
  select(ondsk(i, j) > 0, 0.95,
  select(onplt(i, j) > 0, 0.85, onrmp(i, j) * 0.70 * xs[i]))

frac(s)   = s - floor(s)
hsh(i, j, c) = frac(sin(12.9898 * i + 78.233 * j + c) * 43758.5453)
gz(i, j)  = sqrt(0 - 2.0 * log(hsh(i, j, 1.0) * 0.999998 + 1e-6))
            * cos(2.0 * pi * hsh(i, j, 2.0))
imp[i: 0..N-1, j: 0..N-1] = 1.0 * (hsh(i, j, 3.0) < 0.025)
spv(i, j) = select(hsh(i, j, 4.0) < 0.5, 0.0 - 0.25, 1.25)
y[i: 0..N-1, j: 0..N-1] =
  select(imp[i, j] > 0, spv(i, j), clean[i, j] + 0.055 * gz(i, j))

eq(a, b) = 1.0 * (abs(a - b) < 0.5)
D[i: 0..N-1, j: 0..N-1] = (i < N - 1) * (eq(j, i + 1) - eq(j, i))
DT[i: 0..N-1, j: 0..N-1] = D[j, i]
L = 0 - DT D

fid2(u)  = 0.5 sum((u - y)^2)
fid1(u)  = sum(sqrt((u - y)^2 + eps))

ux(u)    = D u
uy(u)    = u DT
g2(u)    = ux(u)^2 + uy(u)^2
lapu(u)  = L u + u L

tikhonov  = @[u: [N, N]] fid2(u) + lam_h1 * sum(g2(u))

laplacian = @[u: [N, N]] fid2(u) + lam_h2 * sum(lapu(u)^2)

tv        = @[u: [N, N]] fid2(u) + lam_tv * sum(sqrt(g2(u) + eps))

huber_tv  = @[u: [N, N]] fid2(u) + lam_tv * sum(h)
  where r = sqrt(g2(u) + eps)
        h = (r <= delta) * (r^2 / (2 delta)) + (r > delta) * (r - 0.5 delta)

l1_tv     = @[u: [N, N]] fid1(u) + lam_l1 * sum(sqrt(g2(u) + eps))

tikhonov  via lbfgs start u: y
laplacian via lbfgs start u: y
tv        via lbfgs start u: y
huber_tv  via lbfgs start u: y
l1_tv     via lbfgs start u: y
```

```math
\begin{aligned}
\text{tikhonov}&=\arg\min_u\ \tfrac12\lVert u-y\rVert^2+\lambda\sum\lvert\nabla u\rvert^2
&\text{laplacian}&=\arg\min_u\ \tfrac12\lVert u-y\rVert^2+\lambda\sum(\Delta u)^2\\
\text{tv}&=\arg\min_u\ \tfrac12\lVert u-y\rVert^2+\lambda\sum\sqrt{\lvert\nabla u\rvert^2+\epsilon}
&\text{huber\_tv}&=\arg\min_u\ \tfrac12\lVert u-y\rVert^2+\lambda\sum h_\delta\big(\lvert\nabla u\rvert\big)\\
\text{l1\_tv}&=\arg\min_u\ \sum\sqrt{(u-y)^2+\epsilon}+\lambda\sum\sqrt{\lvert\nabla u\rvert^2+\epsilon}
\end{aligned}
```

Things to know before class:

- **`clean` is a ramp on the left, a plateau and a disc on the right.** Smooth shading and sharp edges in one picture.
- **`y` is the noisy picture.** Every pixel gets Gaussian noise of standard deviation 0.055, and 64 of the 2304 pixels (`imp`) are replaced outright by -0.25 or 1.25: spikes. The randomness is a hash written in the program, so it is the same on every run.
- **Each denoiser is a fit term plus a penalty.** The first four share the fit term `fid2`, the squared difference from `y`, and differ in the penalty on roughness. The fifth swaps the fit term for `fid1`, the absolute difference.
- **Every one starts from `y`** and is solved by `lbfgs`.

---

## 3. Measured results

Produced by the driver in section 9. "Removed" is the noisy picture less the cleaned one. A pixel is "next to an edge" if the clean picture differs by more than 0.1 from one of its four neighbours; there are 261 such pixels, 1979 flat ones and 64 spiked ones.

| Denoiser | Error against the clean picture | Removed, flat | Removed, next to edges | Removed, at spikes | Error left at the spikes | Says |
|---|---:|---:|---:|---:|---:|---|
| the noise itself | | 0.054 | 0.055 | 0.895 | | |
| `tikhonov` | 0.1320 | 0.098 | 0.304 | 0.752 | 0.185 | converged |
| `laplacian` | 0.1200 | 0.081 | 0.307 | 0.809 | 0.143 | converged |
| `tv` | 0.0743 | 0.063 | 0.112 | 0.626 | 0.338 | converged |
| `huber_tv` | 0.0762 | 0.060 | 0.127 | 0.619 | 0.336 | converged |
| `l1_tv` | 0.0419 | 0.045 | 0.060 | 0.832 | 0.207 | converged |

The noisy picture's own error against the clean one is 0.159.

What sel prints for `tikhonov` ([`handouts/tikhonov.witness.txt`](handouts/tikhonov.witness.txt)):

```text
argmin tikhonov: objective 57.4271 via lbfgs
  converged in 46 iterations, gradient norm 5.69e-07
  u = array(48, 48)
  note: local search; convexity is not checked, so this may be a local optimum; a search for a saddle found none, but there are too many unknowns to rule one out
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab02_denoise.py lab02_out

The driver takes about 10 seconds. It checks all six rows against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `denoise.sel`, the five `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** this lab works well live, since each solve takes well under a second:

```text
sel> :load handouts/denoise.sel
sel> tv
sel> :panel removed by tv ; ; ; bare, equal
sel> :add image y - u ; range=-0.4..0.4, cmap=coolwarm
sel> :figure
sel> lam_tv = 0.5
sel> tv
```

[`handouts/denoise_runs.npz`](handouts/denoise_runs.npz) holds what the figures draw: `clean`, `noisy`, `noise`, each cleaned picture by name, and what each removed (`removed_tikhonov` and so on). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `denoise.sel`. Students find the five selections and say, for each, which single term differs from `tv`. Have them describe the noise in words from the two lines that make it.

### 10 to 25: three cleaned pictures

Show [`handouts/three_cleaned.png`](handouts/three_cleaned.png):

<img src="handouts/three_cleaned.png" width="760" alt="Five grey pictures: the clean one, with a shaded ramp on the left and a bright rectangle and disc on the right; the noisy one, grainy with scattered black and white pixels; tikhonov, smooth and blurred with soft smudges where the spikes were; tv, sharp-edged with some spikes still visible as dots; l1_tv, sharp-edged and nearly free of spikes">

Students rank the three by eye and say what each got wrong. Typical: `tikhonov` is blurred, `tv` has dots left, `l1_tv` looks best. Give the errors: 0.132, 0.074, 0.042, against 0.159 for the noisy picture itself.

Then take the clean panel away, as it would be in practice, and ask how they would rank them now.

### 25 to 45: what was removed

Students sketch what the removed part of a perfect denoiser would look like for this picture. They should arrive at: grain everywhere, and 64 strong dots.

Show [`handouts/what_was_removed.png`](handouts/what_was_removed.png):

<img src="handouts/what_was_removed.png" width="640" alt="Four maps in red and blue. The noise itself: fine pale grain with scattered strong red and blue pixels. Removed by tikhonov: the same grain and dots, plus bold red-and-blue outlines of the disc and the rectangle and a vertical band where the ramp ends. Removed by tv: grain and dots, with the disc and rectangle faintly visible as pale filled shapes. Removed by l1_tv: grain and dots only, close to the first map">

The first map is the noise, which the class can see only because the picture is synthetic. Read the other three against it:

- **`tikhonov`:** the disc, the rectangle and the end of the ramp are drawn in the removed part. Those are objects in the scene.
- **`tv`:** no outlines, but the disc and rectangle show as faint filled shapes: it has lowered their brightness a little everywhere.
- **`l1_tv`:** grain and dots. It looks like the first map.

Ask which of these judgements needed the clean picture. None did: an outline of a disc in the removed part is recognisable as scene without knowing the truth.

A sentence for students:

> You cannot see whether the cleaned picture is right. You can see whether the removed part looks like something a camera does.

### 45 to 60: the numbers

Put up the table of section 1. For each denoiser students compare its three columns with the noise row:

- `tikhonov` next to edges: 0.304 against 0.055;
- `tv` at the spikes: 0.626 against 0.895, so it left part of each spike in the picture;
- `l1_tv` in flat regions: 0.045 against 0.054, a little under: it has left some grain in.

Ask why `tv` under-removes spikes and `l1_tv` does not. Lead to the fit term: `fid2` charges the square of what is removed, so removing a spike of size 0.9 costs 0.4, and the denoiser compromises. `fid1` charges 0.9 and the smoothness gained is worth it.

### 60 to 75: structure that belongs in the leftover

Return to the removed map of `l1_tv`. It has strong structure: 64 dots. By the rule of lab 00, structure in the leftover is a warning.

Ask what makes these dots acceptable and `tikhonov`'s outlines not. The dots are isolated pixels at random places, which is what a faulty sensor does and what no scene does. The outlines follow objects. The test is whether the pattern could be explained by the instrument.

Then the caution. Ask what `l1_tv` would do to a real feature one pixel wide: a star, a hairline crack. It cannot tell it from a spike.

### 75 to 90: exit ticket

Students answer on paper:

1. You are given a noisy picture and a cleaned one, and no truth. Describe what you would compute and look at first.
2. The removed part shows a faint copy of a face in the scene. What has the denoiser done?
3. The removed part shows a regular grid of dots. Give one explanation in which the denoiser is at fault and one in which it is not.

Expected: subtract and look at the removed part as a picture. It has reduced contrast or blurred the face, removing signal. For the third: at fault if the scene had a periodic texture; not at fault if the sensor has a fixed pattern.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. For each of the five denoisers, state in one sentence what it removed that was not noise, or what noise it left, citing a number from the table.
2. `tv` and `huber_tv` leave an error of about 0.34 at the spikes; `tikhonov` leaves 0.185 there, yet looks worse. Explain using the removed maps.
3. Change one number in `denoise.sel` so that `tv` removes more at the spikes. Predict the effect on its "next to edges" column. (Laptop students: check.)
4. Describe a scene for which `l1_tv` would be the wrong choice.

**Grading.** For question 2, the table and the maps together: `tikhonov` spreads each spike over its neighbours and blurs every edge, so its total error is higher even where its error at the spiked pixels themselves is lower. For question 3, raising `lam_tv`; removed-at-edges should rise as well. I did not run it. Grade question 4 on whether the scene has real features that look like the noise. A student who ranks denoisers by how smooth the result looks has missed the lab.

---

## 7. Instructor notes

- **The "next to an edge" set is the driver's definition,** stated in section 3. A different threshold moves the middle column a little; I tried only this one.
- **"Error left at the spikes" is not a ranking of spike handling.** It measures the error at the 64 spiked pixels only. `tikhonov`'s 0.185 there is lower than `l1_tv`'s 0.207, and I do not have a measured explanation for `l1_tv`'s figure; some spikes sit on edges, where any denoiser is uncertain what the pixel should be.
- **All five report `converged`, and none is certified.** The note says a search for a saddle found none but that there are too many unknowns to rule one out. By my reading of their form all five objectives are convex, which would make any minimum the global one; sel says "convexity is not checked", and I did not check it either.
- **The penalties are the gallery's,** tuned there for this picture. This lab does not sweep them; lab 00 did that for tomography.
- **The costs quoted at minute 45** (0.4 against 0.9) are `0.5 * 0.9^2` and `0.9`: the charge of each fit term for removing a spike of that size, ignoring the small `eps`.
- **The noise is a hash, not a generator,** so there is no seed and no second draw to compare with. Every number here is for this one noisy picture.

---

## 8. Checklist

- [ ] The driver runs and prints `all 6 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `denoise.sel`, the five `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have sketched the ideal removed part before `what_was_removed.png` is shown.

---

## 9. The driver

[`lab02_denoise.py`](lab02_denoise.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/denoise.sel`. It writes one file per denoiser holding what sel printed, and `denoise_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
