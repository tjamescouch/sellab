# Circuits and control, lab 04: a small residual next to a saddle

## How well the equation is satisfied, and how far the answer is from the truth, are different numbers

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in control, dynamics or applied mathematics.
**Prerequisites:** [lab 01](../lab01-schmitt/README.md). The pendulum equation; stable and unstable equilibria.
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts, and at `49f054a` (a working checkout), with the same pinned results on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 01 found a waveform whose residual was large, and the size gave it away. This lab finds motions whose residual is small and which are wrong anyway. The residual says how nearly the answer satisfies the equation. How far the answer is from the true motion depends on a second thing: how the system itself treats a small defect. Near a stable equilibrium a defect dies away. Near an unstable one, a saddle of the system's own energy landscape, it grows exponentially, and a residual of `0.00003` becomes an error of more than a radian. The landscape that matters here is the pendulum's, and the failure sits at its saddle.

Students see this with **one program** of three lines, for a damped pendulum released from rest, and one number in it that changes: the release angle.

### The same solve, closer and closer to straight up

| Released at | Residual | Largest gap to the integrated motion | What sel says | sel's note adds |
|---:|---:|---:|---|---|
| 0.8 | 2e-11 | 7.6e-08 | converged, certified | |
| 2.4 | 1.5e-07 | 8.6e-06 | converged, certified | |
| 3.0 | 1.5e-06 | 3.2e-05 | converged, certified | |
| 3.1 | 7e-06 | 0.0035 | converged, certified | equation NOT satisfied |
| 3.13 | 1.4e-05 | 0.027 | converged, certified | equation NOT satisfied |
| 3.14 | 2.8e-05 | 1.2 | converged, certified | equation NOT satisfied |

Straight up is `pi`, 3.14159. From 3.0 to 3.14 the residual grows 19 times and the gap 37,500 times. Every row is converged and certified.

### Teaching objective in one sentence

Students should leave able to say why a residual alone does not bound an error, to locate where a system amplifies defects, and to read the part of sel's report that says whether the equation was satisfied.

---

## 2. The source

Included in [`handouts/pendulum.sel`](handouts/pendulum.sel). It is `pendulum.sel` from sel's gallery, unchanged.

```math
\mathrm{swing}=\arg\min_{\mathit{th}}\ \int_0^{20}\big(\mathit{th}''(t)+c\,\mathit{th}'(t)+\sin\mathit{th}(t)\big)^2\,dt\quad\text{s.t.}\quad\mathit{th}(0)=\mathrm{th0},\ \ \mathit{th}'(0)=0
```

```sel
c   = 0.25
th0 = 2.4

swing = @[th: R -> R] int[t: 0..20] (th''(t) + c th'(t) + sin(th(t)))^2
          st  th(0) = th0,  th'(0) = 0
swing via lsq disc th: cheb(48)
```

```math
\text{swing}=\arg\min_{\theta}\ \int_0^{20}\big(\theta''(t)+c\,\theta'(t)+\sin\theta(t)\big)^2\,dt\qquad\text{subject to}\quad\theta(0)=\theta_0,\ \ \theta'(0)=0
```

Things to know before class:

- **`th` is the pendulum's angle as a function of time,** measured from hanging straight down. `th = pi` is balanced straight up.
- **The equation of motion is `th'' + c th' + sin(th) = 0`:** gravity pulls it down, friction `c` slows it.
- **The objective is that equation's residual,** squared and integrated over 20 time units. The true motion makes it zero.
- **The two `st` lines are the release:** at angle `th0`, at rest.
- **`disc th: cheb(48)`** writes the motion as a polynomial with 48 coefficients. That is the whole of the solver's freedom.
- **The pendulum's own landscape is its height, `1 - cos(th)`:** a valley at 0 and a hilltop at `pi`. The hilltop is an equilibrium, and an unstable one.

---

## 3. Measured results

Produced by the driver in section 9. "The integrated motion" is the same equation stepped forward in numpy (fourth-order Runge-Kutta, 40,000 steps), which the driver checks against itself with twice the steps.

| Solve | Residual | Largest gap to the integration | Says | sel's note adds |
|---|---:|---:|---|---|
| release 0.8 | 2e-11 | 7.6e-08 | converged, certified | |
| release 2.4 | 1.5e-07 | 8.6e-06 | converged, certified | |
| release 3.0 | 1.5e-06 | 3.2e-05 | converged, certified | |
| release 3.1 | 7e-06 | 0.0035 | converged, certified | equation NOT satisfied |
| release 3.13 | 1.4e-05 | 0.027 | converged, certified | equation NOT satisfied |
| release 3.14 | 2.8e-05 | 1.2 | converged, certified | equation NOT satisfied |
| release 3.14, 64 terms | 1.5e-07 | 0.018 | converged, certified | |
| release 3.14, 96 terms | 4.8e-12 | 1.8e-06 | converged, certified | |
| release 0.8, 96 terms, integral as it was | below 1e-20 | above 0.1 | NOT converged | integral under-resolved |

The 64- and 96-term rows also raise the number of points used for the integral to 400 (`disc th: cheb(64) quad 400`). The last row raises the terms and leaves the integral alone (`disc th: cheb(96)`).

For the release at 3.14, the gap grows between `t = 3` and `t = 7` at a rate of 0.881 per unit time with 48 terms, 0.886 with 64, and 0.891 with 96.

What sel prints for the release at 3.14 ([`handouts/release_3.14.witness.txt`](handouts/release_3.14.witness.txt)):

```text
argmin swing: objective 2.75944e-05 via newton
  converged in 135 iterations, gradient norm 2.91e-12, constraint violation 3.78e-11
  th = <function variable th: Chebyshev degree 47 on [0, 20]>
  note: local search; convexity is not checked, so this may be a local optimum; equation residual over t: 0..20: RMS 0.0012 against terms of size 0.51 -- NOT satisfied (best fit only)
```

And for the last row ([`handouts/release_0.8_96_thin.witness.txt`](handouts/release_0.8_96_thin.witness.txt)):

```text
argmin swing: objective 3.08782e-24 via newton
  NOT converged in 6 iterations, gradient norm 6.50e-08, constraint violation 3.02e-14
  th = <function variable th: Chebyshev degree 95 on [0, 20]>
  note: local search; convexity is not checked, so this may be a local optimum; the integral is under-resolved: the objective is 3.08782e-24 with the current quadrature but 77328.5 with twice the points -- raise it with quad N in the strategy; equation residual over t: 0..20: RMS 3.9e-13 against terms of size 0.46 -- satisfied
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab04_pendulum.py lab04_out

The driver takes about 70 seconds. It checks all nine solves against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `pendulum.sel`, the nine `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** each solve takes several seconds.

```text
sel> :load handouts/pendulum.sel
sel> swing
sel> th0 = 3.14
sel> swing
```

[`handouts/pendulum_runs.npz`](handouts/pendulum_runs.npz) holds what the figures draw: the time axis `t`, and for each solve the motion sel found (`solved_...`), the integrated motion (`true_...`) and the distance between them (`gap_...`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: the pendulum as a selection

Walk through `pendulum.sel`. Students identify the unknown (a function), the objective (a residual) and the release conditions. Recall lab 01: the right valley's floor is zero.

Sketch the pendulum's height against angle: a valley at 0, a hilltop at `pi`. Ask what happens to a pendulum released a hair short of the top. It hangs there for a long time and then falls.

### 15 to 30: a release at 3.0

Run `swing` with `th0 = 3.0`, or hand out its answer. Converged, certified, residual `1.5e-06`. Show the left panel of [`handouts/near_the_top.png`](handouts/near_the_top.png):

<img src="handouts/near_the_top.png" width="760" alt="Two panels of angle against time, each with the selection's answer and the integrated equation, dashed. Released at 3.0, the two curves coincide: the pendulum falls after about 2 time units, swings to -1.4 and settles in decaying oscillations. Released at 3.14, both curves stay near 3.14 for about 5 time units and then fall, but the selection's answer falls about 0.8 time units before the dashed curve and stays that far ahead for the rest of the motion">

The answer lies on the integrated motion. The largest gap is `3.2e-05` radians.

Ask the class what residual they would accept as "solved" for this problem. Write the number down.

### 30 to 45: closer to the top

Students predict what changes at `th0 = 3.14`: the residual, and the answer's accuracy.

Give the report: converged, certified, residual `2.8e-05`. Compare with whatever threshold the class wrote down. Most thresholds pass it.

Show the right panel. The answer has the right shape and falls from the top about 0.8 time units early. From then on it is a different motion: the largest gap is 1.2 radians.

Put up the table of section 1. Residual: 19 times larger than at 3.0. Gap: 37,500 times larger.

A sentence for students:

> The residual is how wrong the equation is. The error is how wrong the answer is. The system decides the exchange rate.

### 45 to 60: the exchange rate

Show [`handouts/more_terms.png`](handouts/more_terms.png):

<img src="handouts/more_terms.png" width="560" alt="The gap between the selection's answer and the integrated motion against time, on a log axis, for the release at 3.14 with 48, 64 and 96 terms. All three rise as straight parallel lines from time 1 to time 8, then level off into a series of arches. The 48-term line reaches 1, the 64-term line about 0.02, the 96-term line about 0.000002">

On a log axis the gap is a straight line while the pendulum is near the top: it grows exponentially. The three resolutions give three parallel lines. Give the measured slopes: 0.881, 0.886, 0.891 per unit time.

Ask where that number comes from. Near the top, write `th = pi + x`; then `sin(th)` is about `-x` and the equation is `x'' + c x' - x = 0`, whose growing solution is `exp(r t)` with `r = (-c + sqrt(c^2 + 4)) / 2`. With `c = 0.25` that is 0.883.

So the growth rate belongs to the pendulum. More terms lower the line; they do not change its slope. The solver supplies a small defect, and the saddle multiplies it by `exp(0.883 t)` for as long as the pendulum stays there. The closer the release to the top, the longer it stays: the true motion's first swing bottoms out at `t = 6.2` when released at 3.0 and at `t = 11.3` when released at 3.14.

### 60 to 75: what the report said, and a trap

Go back to the reports. Every row of the table says converged, certified. Now read the notes. For 3.1, 3.13 and 3.14 the note ends "equation residual … NOT satisfied (best fit only)". For 0.8, 2.4 and 3.0 it ends "satisfied".

Ask what "converged, certified" meant here. The search found the best polynomial of 48 terms. The note says whether that best fit is a solution. Two different questions; sel answers both, in different places.

Then the 64-term row: its note says "satisfied", and its gap is 0.018. So the note's test is also a statement about the residual, and next to a saddle a satisfied equation can still be 0.018 radians off. With 96 terms the gap is `1.8e-06`.

Now the trap. A student who has learned "more terms" raises `cheb(48)` to `cheb(96)` and changes nothing else. Show [`handouts/zero_on_the_points.png`](handouts/zero_on_the_points.png):

<img src="handouts/zero_on_the_points.png" width="560" alt="Angle against time for a release at 0.8 with 96 terms and the integral unchanged. The dashed integrated motion is a smooth decaying oscillation. The selection's answer follows it loosely but with rapid wiggles superimposed, small near the start and growing to swings of about 0.4 radians near time 18 to 20">

Residual `3e-24`. The motion wiggles by up to 0.4 radians around the truth. Read the note: "the integral is under-resolved: the objective is 3.08782e-24 with the current quadrature but 77328.5 with twice the points". The integral was being estimated at a set of points; with 96 coefficients the polynomial has enough freedom to make the residual vanish at every one of those points and do as it likes between them. sel says `NOT converged` and tells you what to raise.

### 75 to 90: exit ticket

Students answer on paper:

1. Two solves have the same residual. One is of a pendulum hanging near the bottom, the other of one balanced near the top. Which answer do you trust more, and why?
2. What would you compute to predict how much a system amplifies a small defect?
3. A residual of `1e-24` comes back with `NOT converged`. What do you look for in the note?

Expected: the one near the bottom; defects die away there and grow near the top. The growth rate of small disturbances about the motion, here 0.883 per unit time at the top, times how long the motion stays there. Whether the integral is under-resolved, meaning the residual is zero only at the points it was sampled.

---

## 6. What students hand back

One page, using the table in section 3 and the three figures.

1. From the table, compute the ratio of gap to residual for each of the six release angles. Describe the trend.
2. Using the slope 0.883 and the time the pendulum spends near the top, estimate how much a defect present at `t = 1` has grown by `t = 8` for the release at 3.14. Compare with the 48-term line in `more_terms.png`.
3. For the release at 3.14 with 64 terms, sel's note says the equation is satisfied and the gap is 0.018 radians. Explain how both can be true.
4. Write the strategy line you would use for a release at 3.1415, and say what you would check in the report.

**Grading.** For question 1 the ratios are about 3,800 at 0.8, then 57 and 21 at 2.4 and 3.0, then 500, 1,900 and 43,000 at 3.1, 3.13 and 3.14; the instructive part is the rise from 3.0 onward. For question 2: `exp(0.883 x 7)` is about 480; in the data file the 48-term gap is `1.2e-03` at `t = 1` and 0.88 at `t = 8`, a factor of about 720. The estimate has the right order; I did not account for the rest. For question 4: more terms and more integration points together, for instance `cheb(96) quad 400` or higher, and then both lines of the note. I did not run 3.1415 with that strategy; with the program as given it reported NOT converged in an earlier exploratory run that the driver does not repeat. A student who quotes the residual as the accuracy of the motion has missed the lab.

---

## 7. Instructor notes

- **The gap-to-residual ratios mix units** (radians against a squared residual integrated over time). They are for seeing the trend within this lab, not a quantity to carry elsewhere.
- **The program says `via lsq` and the report says `via newton`.** That is how both sel versions print it for this program; I did not look into why.
- **The two sel versions agree on every pinned figure** and differ in the report line (for the release at 3.14, 233 iterations on the working checkout against 135 on main) and in the digits of the last row's residual, which is rounding error (`5e-25` against `3e-24`). The driver pins that row only as "below 1e-20" and "above 0.1". The handouts are main's.
- **"NOT satisfied" appears at 3.1,** where the gap is only 0.0035 radians, and not at 3.0. sel's test is on the residual's size against the equation's terms (RMS 0.00059 against 0.52 at 3.1; 0.00027 at 3.0); I did not look up the threshold.
- **The growth rate 0.883 is from linearising about the top** by hand. The measured slopes were taken between `t = 3` and `t = 7` from `pendulum_runs.npz`.
- **The integration is trusted because it is checked against itself:** the driver asserts that 80,000 steps and 40,000 agree to `1e-9` for the release at 3.14.
- **The release at 0.8 with 96 terms was chosen for the trap** because it is the easiest motion in the lab; the failure there has nothing to do with the saddle.

---

## 8. Checklist

- [ ] The driver runs and prints `all 9 solves match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `pendulum.sel`, the nine `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The class has written down an acceptable residual before the release at 3.14 is shown.

---

## 9. The driver

[`lab04_pendulum.py`](lab04_pendulum.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/pendulum.sel`. It writes one file per solve holding what sel printed, and `pendulum_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
