# Circuits and control, lab 03: tuning a loop, and a certified answer on the edge of a cliff

## Where the loop loses lock, the landscape stops being a landscape

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in control, communications or applied mathematics.
**Prerequisites:** [lab 00](../lab00-tunnel/README.md). What a phase-locked loop is for; proportional and integral gain.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A controller's gains can be tuned by differentiating through the whole closed loop and walking downhill. That works where the loop is locked, and there the tuning landscape is a smooth bowl. Outside that region the loop slips cycles, its error depends on the gains erratically, and the landscape is a cliff with a ragged edge. A search can start on the cliff and not move; it can stop in a pocket of the edge and be certified there. The landscape, drawn around the answer, shows which happened.

Students see this with **one program** that tunes the two gains of a phase-locked loop, started from six places.

### Six starts, one noise record

| Start (kp, ki) | Ends at | Mean squared phase error | What sel says |
|---|---|---:|---|
| (0.2, 0.01), as given | (0.1418, 0.0034) | 0.0400 | converged, certified |
| (0.02, 0.001) | (0.1418, 0.0034) | 0.0400 | converged, certified |
| (1.8, 0.02) | (0.1418, 0.0034) | 0.0400 | converged, certified |
| (0.0, 0.0) | (0.0063, 0.0237) | 0.1951 | converged, certified |
| (1.0, 0.2) | (0.5199, 0.0037) | 0.1026 | NOT converged |
| (0.05, 0.25) | (0.0500, 0.2500) | 119,000 | NOT converged |

Two certified answers, one with nearly five times the error of the other. One start that never moved.

### Teaching objective in one sentence

Students should leave able to tune a loop by selection and check the result: draw the landscape around the answer, and recognise a start from which the loop was never locked.

---

## 2. The source

Included in [`handouts/pll.sel`](handouts/pll.sel), with its noise in [`handouts/pll_data.npz`](handouts/pll_data.npz). It is `pll.sel` from sel's gallery, with two lines added at the top that name the noise record and the start, and less its drawing line.

```math
\begin{aligned}
\mathrm{tune}&=\arg\min_{k\in\mathbb R^2,\ k\ge0}\ \frac1T\sum_{t=0}^{T}e(k_0,k_1)_t^2,\qquad e(k_p,k_i)_t=\mathit{th}_t-\mathit{ph}_t \\
\mathit{ph}_t&=\mathit{ph}_{t-1}+\mathit{om}_{t-1}+k_p\sin(\mathit{th}_{t-1}+\mathit{nz}_{t-1}-\mathit{ph}_{t-1}),\qquad \mathit{ph}_0=0 \\
\mathit{om}_t&=\mathit{om}_{t-1}+k_i\sin(\mathit{th}_{t-1}+\mathit{nz}_{t-1}-\mathit{ph}_{t-1}),\qquad \mathit{om}_0=0
\end{aligned}
```

```sel
nz = npz("pll_data.npz", "nz_06")
k0 = [0.2, 0.01]
T = 400
th[t: 0..T] = 0.8 + 0.05 * t

e(kp, ki) = err
  where ph[t: 0..T] = ph[t-1] + om[t-1] + kp * sin(th[t-1] + nz[t-1] - ph[t-1])
        om[t: 0..T] = om[t-1] + ki * sin(th[t-1] + nz[t-1] - ph[t-1])
        ph[0] = 0
        om[0] = 0
        err[t] = th[t] - ph[t]

tune = @[k: [2] >= 0] (+[t] e(k[0], k[1])[t]^2) / T
tune via lbfgs start k: k0
```

```math
\begin{aligned}
\phi_t&=\phi_{t-1}+\omega_{t-1}+k_p\,\sin(\theta_{t-1}+n_{t-1}-\phi_{t-1}),\qquad
\omega_t=\omega_{t-1}+k_i\,\sin(\theta_{t-1}+n_{t-1}-\phi_{t-1})\\
\text{tune}&=\arg\min_{k_p,\,k_i\,\ge 0}\ \frac1T\sum_{t}\big(\theta_t-\phi_t\big)^2
\end{aligned}
```

Things to know before class:

- **`th` is the reference phase.** It starts at 0.8 and advances 0.05 per step: a steady frequency the loop does not know.
- **`ph` is the loop's phase and `om` its estimate of the frequency.** Both start at zero.
- **The detector is `sin(th + nz - ph)`:** the sine of the phase difference, seen through noise `nz`. It cannot tell a difference of 0.1 from one of `0.1 + 2 pi`.
- **`kp` moves the phase directly;** `ki` accumulates into the frequency estimate.
- **The objective is the mean squared phase error over all 400 steps,** including the steps it takes to lock.
- **`k: [2] >= 0`** keeps both gains non-negative.
- **The noise record is fixed.** `nz_06` has standard deviation 0.6 radians; `nz_02` is the same record scaled to 0.2.

---

## 3. Measured results

Produced by the driver in section 9. It re-simulates the loop in numpy at every answer and checks the result against sel's objective.

| Noise | Start (kp, ki) | Ends at kp | ki | Mean squared error | Says |
|---:|---|---:|---:|---:|---|
| 0.2 | (0.2, 0.01) | 0.2296 | 0.0152 | 0.0112 | converged, certified |
| 0.2 | (0.02, 0.001) | 0.2296 | 0.0152 | 0.0112 | converged, certified |
| 0.2 | (0.0, 0.0) | 0.2296 | 0.0152 | 0.0112 | converged, certified |
| 0.2 | (1.0, 0.2) | 0.2296 | 0.0152 | 0.0112 | converged, certified |
| 0.2 | (1.8, 0.02) | 0.2296 | 0.0152 | 0.0112 | converged, certified |
| 0.2 | (0.05, 0.25) | 0.0500 | 0.2500 | 2.26e+05 | NOT converged |
| 0.6 | (0.2, 0.01) | 0.1418 | 0.0034 | 0.0400 | converged, certified |
| 0.6 | (0.02, 0.001) | 0.1418 | 0.0034 | 0.0400 | converged, certified |
| 0.6 | (0.0, 0.0) | 0.0063 | 0.0237 | 0.1951 | converged, certified |
| 0.6 | (1.0, 0.2) | 0.5199 | 0.0037 | 0.1026 | NOT converged |
| 0.6 | (1.8, 0.02) | 0.1418 | 0.0034 | 0.0400 | converged, certified |
| 0.6 | (0.05, 0.25) | 0.0500 | 0.2500 | 1.19e+05 | NOT converged |

What sel prints for two of the solves at noise 0.6 ([`handouts/noise06_start2.witness.txt`](handouts/noise06_start2.witness.txt), [`handouts/noise06_start5.witness.txt`](handouts/noise06_start5.witness.txt)):

```text
argmin tune: objective 0.195081 via lbfgs
  converged in 29 iterations, gradient norm 1.31e-07
  k = [0.00630513, 0.0237005]
  note: local search; convexity is not checked, so this may be a local optimum; the simple bounds are enforced by L-BFGS-B projection
```

```text
argmin tune: objective 119151 via lbfgs
  NOT converged in 7 iterations, gradient norm 8.72e+05
  k = [0.0500004, 0.25]
  note: local search; convexity is not checked, so this may be a local optimum; the simple bounds are enforced by L-BFGS-B projection; stopped early: the objective stopped decreasing before the gradient became small
```

What sellab's landscape view says when drawn around each certified answer at noise 0.6:

```text
from (0.2, 0.01), window kp 0..0.6, ki 0..0.04:  nothing lower than the answer in this window
from (0.0, 0.0),  window kp 0..0.3, ki 0..0.04:  a lower point is in view: 0.0399596 at 0.14, 0.003333, against 0.195081
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab03_pll.py lab03_out

The driver takes about 30 seconds. It checks all twelve solves against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `pll.sel`, the twelve `*.witness.txt` files (`noise06_start0` to `start5` are the ones used in class), and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** this lab is best done live. Each solve takes under a second.

```text
sel> :load handouts/pll.sel
sel> tune
sel> :landscape tune ; 0..0.6, 0..0.04
sel> k0 = [0.0, 0.0]
sel> tune
sel> :landscape tune ; 0..0.3, 0..0.04
```

[`handouts/pll_runs.npz`](handouts/pll_runs.npz) holds the phase error at every step for each of the twelve answers (`err_06_0` is noise 0.6, first start), and the error on a grid of gains. The two landscape figures are drawn from the program itself; the third reads only this file.

---

## 5. The 90 minutes

### 0 to 15: the loop

Walk through `pll.sel`. Students trace one step by hand: the detector output, the phase update, the frequency update. Ask what the two gains do, and what they would guess for good values.

Point out that the objective runs the whole loop: 400 steps of a nonlinear recurrence, differentiated end to end.

### 15 to 30: tune it

Run `tune`. Converged, certified: gains (0.1418, 0.0034), error 0.0400. Draw the landscape around it:

<img src="handouts/two_valleys.png" width="640" alt="A contour map of the tuning objective over kp from 0 to 0.6 and ki from 0 to 0.04. Smooth nested ovals surround the answer, marked at kp 0.14, ki 0.003. On the left, below kp of about 0.03, the contours crowd into a dark ragged band. The caption says nothing lower than the answer in this window">

A smooth bowl with the answer at the bottom. "Nothing lower than the answer in this window." Ask students to describe the left edge. The contours crowd together and turn ragged below `kp` of about 0.03.

Give the low-noise result for comparison: at noise 0.2 the tuned gains are (0.2296, 0.0152). More noise selects lower gains, a slower loop that averages more.

### 30 to 50: other starts

Put up the six starts at noise 0.6. Three agree. Students look at the other three.

Take the start (0, 0) first. Converged; certified; error 0.1951. Ask:

> Two certified answers. How would you find out which to believe, if you had only this one?

Draw the landscape around it:

<img src="handouts/from_zero.png" width="640" alt="A contour map over kp from 0 to 0.3 and ki from 0 to 0.04. The answer is marked at the far left, kp 0.006, ki 0.024, sitting in a notch of a dark ragged band that runs up the left edge. To its right the map is a broad pale bowl, with an orange diamond marked lower than the answer at kp 0.14, ki 0.003. The caption says a lower point is in view: 0.0399596 at 0.14, 0.003333, against 0.195081">

"A lower point is in view: 0.0399596 at 0.14, 0.003333, against 0.195081." The answer sits in a notch of the ragged band at the left edge; the bowl is to its right.

This is course 0's rule, applied to a controller: converged is a local claim, and the picture tells you whether it was the right valley.

### 50 to 65: what the two loops do

Show the left panel of [`handouts/three_loops.png`](handouts/three_loops.png):

<img src="handouts/three_loops.png" width="760" alt="Left: phase error against step for the two certified loops. The loop tuned from the given start drops from 0.8 to near zero within about 40 steps and then jitters within about 0.3. The loop tuned from zero swings between about plus and minus 0.8 in slow regular oscillations of period about 45 steps, shrinking only gradually. Right: the loop started from kp 0.05, ki 0.25: its phase error climbs steadily from zero to about 660 over 400 steps">

Both loops are locked: neither error runs away. The one from (0, 0) rings, swinging about 0.8 either way with a period of about 45 steps. Students look at its gains: almost no proportional gain and seven times the integral gain. Ask what a loop with only integral action does. It oscillates; the proportional path is what damps it.

So the second answer is a real loop, locked and poorly damped, and a small change in either gain makes it worse. That is what the certificate said, and all it said.

### 65 to 80: the start that never moved

Now (0.05, 0.25). It ends where it started. `NOT converged in 7 iterations, gradient norm 8.72e+05`.

Right panel of `three_loops.png`: the phase error climbs to about 660 radians. The reference advanced 20 radians in the same time. The loop is not following; it has run away.

Ask:

> The gradient is 872,000. Why did the search not go downhill?

Read the note: "the objective stopped decreasing before the gradient became small". The slope at that point is real and enormous and tells you nothing about where a better point is. When the loop slips a cycle the detector output jumps, and whether it slips depends delicately on the gains. A step along the gradient lands on a different count of slips.

A sentence for students:

> A gradient describes the landscape within a hair's breadth. Where the loop has lost lock, the landscape changes character within a hair's breadth.

Then the fourth outcome, (1.0, 0.2): it ends at (0.5199, 0.0037), error 0.1026, `NOT converged`. It left the cliff and stopped part of the way down the bowl. Its report says so, and students should take it at its word.

### 80 to 90: exit ticket

Students answer on paper:

1. You have tuned a loop and the report says converged, certified. Name the one further thing this lab says to do.
2. What does a very large gradient norm with `NOT converged` suggest about the start?
3. Why is the tuning landscape smooth near (0.14, 0.003) and ragged near `kp = 0`?

Expected: draw the landscape around the answer in a window wide enough to show other valleys. That the system was not operating at the start, here not locked. Because near the answer the loop stays locked for all nearby gains and its error varies smoothly; with too little proportional gain it slips cycles, and the number of slips changes abruptly with the gains.

---

## 6. What students hand back

One page, using the table in section 3 and the three figures.

1. Sort the six starts at noise 0.6 into outcomes and state, for each outcome, what sel's report said.
2. The answer from (0, 0) is certified. State what the certificate establishes and what the landscape view adds.
3. At noise 0.2 five of the six starts agree, and at noise 0.6 only three do. Suggest a reason and say how you would test it.
4. Propose a procedure for choosing a start for a loop you have not tuned before.

**Grading.** For question 2: a local minimum; the landscape shows a lower point at (0.14, 0.003). For question 3, credit any testable idea, for instance that more noise causes more cycle slips and so widens the ragged region; I did not test this. For question 4, look for "start from gains at which the loop is known to lock", or "check that the error at the start is of order one, not thousands". A student who reports (0.0063, 0.0237) as the tuned gains because it was certified has missed the lab.

---

## 7. Instructor notes

- **Everything here is for one noise record** at each of two levels. Another record would move the tuned gains and might change which starts fail.
- **"Cycle slips make the landscape ragged" is the standard account** of this loop and fits the pictures. The driver does not count slips.
- **The gains are tuned to this record,** startup transient included. Whether they are good gains for another record is a separate question this lab does not ask.
- **The (0, 0) start is a loop with no gain at all.** Its first gradient step is what puts it on the left edge. It is a natural thing for a student to try, which is why it is in the list.
- **The period of about 45 steps and the swing of about 0.8** for the second loop are read from the figure.
- **The first landscape window is wider than the second** (`kp` to 0.6 against 0.3), which is why the two quoted captions name different windows. Both are in `figures.txt`.
- **The two landscape figures solve the program when replayed,** so `replay.py` takes a few seconds longer on this lab than on the others.

---

## 8. Checklist

- [ ] The driver runs and prints `all 12 solves match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `pll.sel`, the six `noise06_*.witness.txt` files, and the figures in `handouts/`.
- [ ] The landscape around the (0, 0) answer is shown only after students have said how they would check it.

---

## 9. The driver

[`lab03_pll.py`](lab03_pll.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/pll.sel` and `handouts/pll_data.npz`. It writes the program and data, one file per solve holding what sel printed, and `pll_runs.npz` into the folder it is given, along with a `summary.md` holding the table of section 3.
