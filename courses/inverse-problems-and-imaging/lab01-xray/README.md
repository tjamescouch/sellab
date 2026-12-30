# Inverse problems and imaging, lab 01: clean residuals, six different answers

## What 23 readings can and cannot say about 109 numbers

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in imaging, medical physics, spectroscopy or applied mathematics.
**Prerequisites:** [lab 00](../lab00-ct/README.md). Exponential attenuation.
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts, and at `49f054a` (a working checkout), with the same pinned numbers on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 00 found structure in what a reconstruction left over. This lab is the other half of the course's claim: a leftover with no structure at all does not mean the answer is right. When the data are few and the unknowns many, quite different answers explain the data equally well, and the penalty picks among them. Some properties of the answer are fixed by the data and survive any penalty; others are the penalty's opinion. The way to tell which is which is to change the penalty and see what moves.

Students see this with **one program** that recovers an X-ray spectrum from transmission readings, and one number in it that changes: the strength of the smoothing.

### What moves and what does not

| | Across six smoothing strengths | The true value |
|---|---|---:|
| Misfit, in units of the reading noise | 0.59 to 0.70 | 0.87 |
| Mean energy of the beam | 63.50 to 63.57 keV | 63.58 keV |
| Share of beam energy in the K lines | 0.055 to 0.260 | 0.100 |

Every one of the six fits is converged and certified, and each explains the readings better than the true spectrum does. The mean energy moves by one part in a thousand. The K-line share moves by a factor of 4.7.

### Teaching objective in one sentence

Students should leave able to separate what the data determine from what the penalty supplies, by varying the penalty and watching which summaries hold still.

---

## 2. The source

Included in [`handouts/xray.sel`](handouts/xray.sel), with its data in [`handouts/xray_data.npz`](handouts/xray_data.npz), which is `xray.npz` from sel's gallery. The program is the gallery's `xray.sel` with its declarations replaced by ten lines that read the data, and less its three drawing lines.

```math
\begin{aligned}
\mathrm{fit}=\arg\min_{p\in\mathbb R^K,\ b\in\mathbb R}\ &\frac1{23}\Big[\frac1{\mathit{sg}^2}\Big(\sum_m\Big(\frac{\mathit{pa}_m/\mathit{pa}_0-\mathit{mA}_m}{\mathit{mA}_m}\Big)^2+\sum_m\Big(\frac{\mathit{pc}_m/\mathit{pc}_0-\mathit{mC}_m}{\mathit{mC}_m}\Big)^2\Big)+\mathit{lam}\sum_i(D_2\,p)_i^2\Big] \\
\text{s.t.}\quad&\sum_k\frac{\mathit{Ev}_k\,\mathit{sp}_k}{2000}=1 \\
\text{where}\quad&\mathit{sp}_k=\mathit{kram}_k\,p_k^2+b^2\,\mathit{lines}_k,\qquad \mathit{pa}=\mathit{KA}\,\mathit{sp},\qquad \mathit{pc}=\mathit{KC}\,\mathit{sp}
\end{aligned}
```

```sel
Ev    = npz("xray_data.npz", "E")
kram  = npz("xray_data.npz", "kram")
lines = npz("xray_data.npz", "lines")
KA    = npz("xray_data.npz", "KA")
KC    = npz("xray_data.npz", "KC")
mA    = npz("xray_data.npz", "m_al")
mC    = npz("xray_data.npz", "m_cu")
K = 109
sg = 0.003
lam = 30.0

eq(a, c) = 1.0 * (abs(a - c) < 0.5)
D2[i: 0..K-3, j: 0..K-1] = eq(j, i) - 2.0 * eq(j, i + 1) + eq(j, i + 2)

fit = @[p: [K], b: R]
  ((sum(((pa / pa[0] - mA) / mA)^2) + sum(((pc / pc[0] - mC) / mC)^2)) / sg^2
    + lam * sum((D2 p)^2)) / 23.0
  st +[k] Ev[k] * sp[k] / 2000.0 = 1.0
  where sp = kram * p^2 + b^2 * lines,
        pa = KA sp,
        pc = KC sp

p0[k: 0..K-1] = 1.0
fit via lbfgs >> lbfgs >> newton >> newton start p: p0, b: 0.1
```

```math
\begin{aligned}
S_k&=\mathrm{kram}_k\,p_k^2+b^2\,\mathrm{lines}_k,\qquad \hat T^{\mathrm{Al}}=\frac{K_A S}{(K_A S)_0},\quad \hat T^{\mathrm{Cu}}=\frac{K_C S}{(K_C S)_0}\\[4pt]
\text{fit}&=\arg\min_{p,\,b}\ \frac{1}{23}\Big[\sum_m\frac{1}{\sigma^2}\Big(\frac{\hat T_m-T_m}{T_m}\Big)^2+\lambda\,\lVert D_2\,p\rVert^2\Big]\quad\text{subject to}\quad \sum_k E_k S_k=2000
\end{aligned}
```

Things to know before class:

- **The unknown is a spectrum on 109 energies,** 12 to 120 keV: a smooth continuum (`kram * p^2`, a physical shape times a positive correction) plus the tungsten K lines at a strength `b^2`. 110 unknowns.
- **The data are 23 readings:** the signal of an energy-integrating detector behind 13 thicknesses of aluminium and 10 of copper, each divided by the unfiltered reading. Reading noise is 0.3%.
- **`KA` and `KC` are the physics:** how much of each energy gets through each filter and how much the detector counts it. `KA sp` is the predicted signal.
- **`lam * sum((D2 p)^2)` penalises curvature** of the correction `p`. It says nothing about the lines.
- **`st ... = 1.0` fixes the scale,** which normalised readings cannot.
- **The readings were made from a known spectrum** with the same physics tables, so here the model is exact and only the noise and the shortage of readings are in play. Students are not told the true line share until minute 55.

---

## 3. Measured results

Produced by the driver in section 9. The misfit is the root mean square, over the 23 readings, of (predicted - measured) / measured, in units of the 0.3% noise; noise alone would give about 1.

| Smoothing | Misfit | Mean energy, keV | K-line share | Says |
|---:|---:|---:|---:|---|
| 3 | 0.59 | 63.50 | 0.218 | converged |
| 30, as given | 0.60 | 63.51 | 0.260 | converged |
| 300 | 0.63 | 63.55 | 0.214 | converged |
| 3000 | 0.66 | 63.57 | 0.128 | converged |
| 10000 | 0.67 | 63.57 | 0.083 | converged |
| 100000 | 0.70 | 63.56 | 0.055 | converged |
| the true spectrum | 0.87 | 63.58 | 0.100 | |

All six are also certified. The largest single leftover among the fits shown in the figures is 1.5 noise units; the true spectrum's is 2.3.

What sel prints for the program as given ([`handouts/fit_30.witness.txt`](handouts/fit_30.witness.txt)):

```text
argmin fit: objective 0.377008 via lbfgs >> lbfgs >> newton >> newton
  converged in 2 iterations, gradient norm 3.12e-10, constraint violation 4.00e-11
  p = array(109,)
  b = 1.6886
  note: local search; convexity is not checked, so this may be a local optimum
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab01_xray.py lab01_out

The driver takes about 30 seconds. It reads `handouts/xray_data.npz` and checks all seven results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `xray.sel`, the six `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** students open `sellab` inside this lab directory:

```text
sel> :load handouts/xray.sel
sel> fit
sel> lam = 3000.0
sel> fit
```

[`handouts/xray_runs.npz`](handouts/xray_runs.npz) holds what the figures draw: the energies `E`, the true spectrum, each recovered one (`spectrum_3` to `spectrum_100000`), each one's leftover reading by reading in noise units (`left_...`, `left_truth`), and the sweep (`lam`, `misfit`, `mean`, `share`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: read the source

Walk through `xray.sel`. Students identify the unknowns, the data and the penalty, and count: 110 unknowns, 23 readings. Ask how that compares with lab 00 (2304 against 2130), and what they expect of the leftover.

### 15 to 30: a clean fit

Run `fit`, or hand out its answer. Converged; the constraint is met to `4e-11`. Show the left panel of [`handouts/clean_leftovers.png`](handouts/clean_leftovers.png) with only the first curve named:

<img src="handouts/clean_leftovers.png" width="760" alt="Left: the leftover of three fits at each of 23 readings, in units of the noise: three ragged lines that stay within about 1.5 of zero and cross it often, nearly on top of one another. Right: the leftover of the true spectrum: a ragged line of the same character reaching 2.3 at one reading">

Apply lab 00's test. The leftover is inside the noise, changes sign from reading to reading, and has no trend with thickness. Misfit 0.60. By lab 00's standard this is as good as a leftover gets.

Ask:

> What would you now report about this X-ray tube?

Let students propose: its spectrum, its mean energy, how much of its output is in the K lines. Record what they would be willing to state.

### 30 to 45: change the smoothing

Students predict what a hundred times the smoothing does to the misfit, and to the spectrum. Then reveal the other two curves in the left panel: the three leftovers are nearly indistinguishable. Misfits 0.60, 0.66, 0.70.

Now the spectra. Show the left panel of [`handouts/six_spectra.png`](handouts/six_spectra.png), without the dashed curve if you can cover it:

<img src="handouts/six_spectra.png" width="760" alt="Left: three recovered spectra and the true one against photon energy. At smoothing 30 the spectrum has three humps, near 40, 60 and 95 keV, with a K-line spike to 3.1 at 59 keV. At smoothing 3000 and 100000 it is a single broad hump with spikes of 1.9 and 1.2. The true spectrum is a single hump with a spike of 1.6. Right: the K-line share against the smoothing on a log axis, rising from 0.22 to 0.26 and then falling to 0.055, crossing a dashed line at the true value 0.100 near smoothing 7000">

At smoothing 30 the spectrum has three humps and a K-line spike of 3.1. At 100000 it has one hump and a spike of 1.2. Both leave the same clean leftover.

A sentence for students:

> A clean leftover says the answer is consistent with the data. It does not say the data chose it.

### 45 to 60: what holds still

Put up the table of section 3 without its last row. Students mark, for each column, the spread across the six rows:

- misfit: 0.59 to 0.70;
- mean energy: 63.50 to 63.57 keV, one part in a thousand;
- K-line share: 0.055 to 0.260, a factor of 4.7.

Ask which of these the class would now report, and with what uncertainty. Then show the right panel of `six_spectra.png` and the last row. The true share is 0.100. The fits pass through it near smoothing 7000 and nothing in the data marks the spot. The true mean energy, 63.58, is within 0.08 keV of every fit.

Ask why the mean energy is pinned down and the line share is not. Lead to the physics: each reading is a weighted sum over the whole spectrum, so the readings fix a few broad averages of it. A narrow line and a nearby bump in the continuum attenuate almost alike.

### 60 to 75: the truth fits worse

The true spectrum's misfit is 0.87; every fit's is lower. Show the right panel of `clean_leftovers.png`.

Ask how a fit can explain the data better than the truth. With 110 unknowns and 23 readings, the fit has room to follow part of the noise, as in lab 00 at a small penalty. Here it does so without the picture looking noisy, because the smoothing still applies to what the readings do not constrain.

Then compare the two labs:

| | Lab 00 | Lab 01 |
|---|---|---|
| The model | approximate | exact |
| The truth's leftover | structured (2.46, two stripes) | clean (0.87) |
| A clean leftover means | the reconstruction matches the model's limit | nothing about the line share |

### 75 to 90: exit ticket

Students answer on paper:

1. Two fits have the same clean leftover and disagree about a number. What does that tell you about the number?
2. Name a property of this beam you would report from these readings, and one you would not.
3. What experiment would you add to pin down the line share?

Expected: the data do not determine it; the penalty did. Report the mean energy (or beam quality generally); do not report the line share or the shape of the continuum. For the third, anything that responds to narrow features: an energy-resolving detector, or a filter with an absorption edge between the lines and the continuum's bulk. I did not test either.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. State what the answer as given claims. Then list two things it says nothing about.
2. From the table, give the mean energy of the beam with an uncertainty you can defend, and say how you arrived at the uncertainty.
3. A colleague takes the fit at smoothing 30 and reports "K lines carry 26% of the beam energy; the fit residuals are within noise". Rewrite the report so that it says only what was shown.
4. In lab 00 the leftover was a way to catch a bad reconstruction. Say what it can and cannot catch, using both labs.

**Grading.** For question 2, look for the spread across smoothing strengths used as the uncertainty (about 0.07 keV), not a figure from one fit. For question 3, something like "the line share is not determined by these readings: fits that match them equally well give 6% to 26%". For question 4: it catches answers inconsistent with the data; it cannot rank answers that are all consistent. A student who reports the three-humped spectrum as a finding has missed the lab.

---

## 7. Instructor notes

- **The two sel versions agree on every pinned number and differ in the report line.** For example, at smoothing 300 the working checkout prints `converged in 101 iterations` and main prints `converged in 2 iterations`; at 10000 it is the other way round. The handouts are main's. The guide's table says only `converged` for that reason.
- **"The data fix a few broad averages" is the standard account** and matches what was measured. I did not compute how many independent combinations the 23 readings determine.
- **The spread of the mean energy across the sweep is not an error bar** in any formal sense. It is the part of the uncertainty that comes from the choice of penalty, at this one noise draw.
- **The sweep is six values over five decades.** The share is not monotone in it: 0.218, 0.260, 0.214, then falling. I did not look between them.
- **sel's gallery `run.py` for this example has a retry procedure** for solves that stall. None of the six solves here needed it on either version; a different sel may.
- **The physics tables are not in this folder.** Half-value layers, which the gallery example also reports, need them; this lab uses the mean energy instead, which needs only the spectrum.
- **`E` and `st` are reserved words in sel,** which is why the figure recipes call the energies `kev`.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `xray.sel`, the six `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have said what they would report before the smoothing is changed.
- [ ] The true spectrum and its row of the table are held back until minute 55.

---

## 9. The driver

[`lab01_xray.py`](lab01_xray.py). It needs only sel (which comes with sellab) and numpy, and `handouts/xray_data.npz`. It writes the source, a copy of the data, one file per solve holding what sel printed, and `xray_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
