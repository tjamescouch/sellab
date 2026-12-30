# Circuits and control, lab 05: two perfect matches, and what the objective did not ask

## Valleys of equal depth are not equal answers

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in microwave engineering, electrical engineering or applied mathematics.
**Prerequisites:** [lab 00](../lab00-tunnel/README.md). Reflection coefficients and stub matching help; the session explains what it needs.
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts, and at `49f054a` (a working checkout), with the same pinned results on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 00's two valleys had different depths, and one could argue about which was the answer. Here the landscape has many valleys and every one of them reaches exactly zero. By the objective they are all perfect and all the same. They are not the same circuit. Some cannot be built at all, and the two that can differ by a factor of two in a property the objective never mentioned. When valleys tie, the choice between them is made by whatever is not in the program: the solver's start, or the engineer.

Students see this with **one program** that places a matching stub on a transmission line, started from 25 places.

### Twenty-five starts

| Outcome | Starts | Reflected power | What sel says |
|---|---:|---:|---|
| match at `d = 1.933`, `ls = 0.529` | 11 | 0 | converged, certified |
| match at `d = 2.796`, `ls = 2.612` | 12 | 0 | converged, certified |
| stopped on the ridge `ls = 1.571` | 2 | 0.422 | NOT converged: a saddle |

Lengths are reduced to between 0 and `pi`. Of the 23 exact matches, 9 came back with a negative length. Ten per cent above the design frequency, the first match reflects 0.420 of the wave's amplitude and the second 0.888.

### Teaching objective in one sentence

Students should leave able to recognise a landscape with tied valleys, to say which of the tied answers are physically the same and which are not, and to name the criterion the objective left out.

---

## 2. The source

Included in [`handouts/match.sel`](handouts/match.sel). It is `match.sel` from sel's gallery, with six lines added at the top that give the load and the start.

```math
\begin{aligned}
\mathrm{match}&=\arg\min_{d,\,\mathit{ls}\,\in\,\mathbb R}\ \frac{(1-y_r)^2+y_t^2}{(1+y_r)^2+y_t^2} \\
y_r&=\frac{1-\mathrm{gr2}^2-\mathrm{gi2}^2}{\mathrm{den}},\qquad y_i=\frac{-2\,\mathrm{gi2}}{\mathrm{den}},\qquad y_t=y_i-\frac{\cos\mathit{ls}}{\sin\mathit{ls}},\qquad \mathrm{den}=(1+\mathrm{gr2})^2+\mathrm{gi2}^2 \\
\mathrm{gr2}&=g_r\cos2d+g_i\sin2d,\qquad \mathrm{gi2}=g_i\cos2d-g_r\sin2d
\end{aligned}
```

```sel
zr = 0.4
zx = 0.9
d0 = 1.5
l0 = 1.5
gr = (zr^2 + zx^2 - 1) / ((zr + 1)^2 + zx^2)
gi = 2 * zx / ((zr + 1)^2 + zx^2)

match = @[d: R, ls: R]
  ((1 - yr)^2 + yt^2) / ((1 + yr)^2 + yt^2)
  where gr2 = gr * cos(2 * d) + gi * sin(2 * d),
        gi2 = gi * cos(2 * d) - gr * sin(2 * d),
        den = (1 + gr2)^2 + gi2^2,
        yr  = (1 - gr2^2 - gi2^2) / den,
        yi  = (0 - 2) * gi2 / den,
        yt  = yi - cos(ls) / sin(ls)
match via newton start d: d0 start ls: l0
```

```math
\begin{aligned}
\Gamma_d&=\Gamma_L\,e^{-2jd},\qquad y=\frac{1-\Gamma_d}{1+\Gamma_d}-j\cot\ell_s\\
\text{match}&=\arg\min_{d,\ \ell_s}\ \Big|\frac{1-y}{1+y}\Big|^2
\end{aligned}
```

Things to know before class:

- **A load of impedance `0.4 + 0.9j`** (in units of the line's own impedance) sits at the end of a transmission line. It reflects 0.650 of the amplitude sent to it, 0.422 of the power.
- **`gr` and `gi` are that reflection,** its real and imaginary parts, computed from the load.
- **`d` is how far from the load a stub is attached; `ls` is the stub's length.** The stub is a short-circuited side branch.
- **Both are electrical lengths in radians.** A length of `pi` is half a wavelength.
- **The objective is the reflected power** seen by the generator: zero is a perfect match. The program writes it out in real arithmetic; the mathematics above is the same thing in complex numbers.
- **Everything is at one frequency.** The program knows nothing about any other.

---

## 3. Measured results

Produced by the driver in section 9. It checks its own complex-number formula for the reflection against sel's objective at every answer.

| Start (d, ls) | d as returned | ls as returned | Reduced to 0..pi | Reflected power | Says |
|---|---:|---:|---|---:|---|
| (0.3, 0.3) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.3, 0.9) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.3, 1.5) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.3, 2.1) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.3, 2.7) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.9, 0.3) | -1.209 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (0.9, 0.9) | -0.345 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (0.9, 1.5) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (0.9, 2.1) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (0.9, 2.7) | 7.077 | -1.571 | (0.794, 1.571) | 0.422 | NOT converged |
| (1.5, 0.3) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (1.5, 0.9) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (1.5, 1.5), as given | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (1.5, 2.1) | 2.796 | -0.529 | (2.796, 2.612) | 0 | converged, certified |
| (1.5, 2.7) | -0.345 | -0.529 | (2.796, 2.612) | 0 | converged, certified |
| (2.1, 0.3) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (2.1, 0.9) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (2.1, 1.5) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (2.1, 2.1) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (2.1, 2.7) | 1.933 | 0.529 | (1.933, 0.529) | 0 | converged, certified |
| (2.7, 0.3) | 2.796 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (2.7, 0.9) | 2.796 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (2.7, 1.5) | 2.365 | 1.571 | (2.365, 1.571) | 0.422 | NOT converged |
| (2.7, 2.1) | 2.796 | 2.612 | (2.796, 2.612) | 0 | converged, certified |
| (2.7, 2.7) | 2.796 | 2.612 | (2.796, 2.612) | 0 | converged, certified |

"0" means below `1e-12`; the values sel reports are between `1e-20` and `1e-30`.

**The two matches away from the design frequency.** Fraction of the amplitude reflected; with no stub it is 0.650 at every frequency.

| Match | at 0.9 of the design frequency | at 1.1 | Band with less than 0.2 reflected |
|---|---:|---:|---|
| `d = 1.933`, `ls = 0.529` | 0.485 | 0.420 | 0.962 to 1.040 |
| `d = 2.796`, `ls = 2.612` | 0.567 | 0.888 | 0.980 to 1.018 |

Above 1.06 times the design frequency the second match reflects more than the load would with no stub.

What sel prints for the start as given, for a start that returns a negative length, and for one that stops on the ridge ([`handouts/start_1.5_1.5.witness.txt`](handouts/start_1.5_1.5.witness.txt), [`start_0.3_0.3`](handouts/start_0.3_0.3.witness.txt), [`start_0.9_2.7`](handouts/start_0.9_2.7.witness.txt)):

```text
argmin match: objective 3.20475e-30 via newton
  converged in 8 iterations, gradient norm 4.42e-15
  d = 1.93286
  ls = 0.529098
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

```text
argmin match: objective 6.45384e-20 via newton
  converged in 8 iterations, gradient norm 6.29e-10
  d = -0.3454
  ls = 2.6125
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

```text
argmin match: objective 0.422383 via newton
  NOT converged in 5 iterations, gradient norm 1.36e-13
  d = 7.07692
  ls = -1.5708
  note: the gradient vanishes but this is a saddle point, not a minimum: the Hessian has a negative curvature direction -- try seeds 0..9 or an explicit start (start x: v0 on the strategy line)
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab05_match.py lab05_out

The driver takes about 10 seconds. It checks the 25 solves and the two matches against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `match.sel`, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** this lab is best done live. Every solve is instant.

```text
sel> :load handouts/match.sel
sel> match
sel> :landscape match ; 0..6.28, 0..3.14
sel> d0 = 0.3
sel> match
```

[`handouts/match_runs.npz`](handouts/match_runs.npz) holds the reflection of each match against frequency (`freq`, `match_0`, `match_1`, `unmatched`). The landscape figure is drawn from the program itself; the other reads only this file.

---

## 5. The 90 minutes

### 0 to 15: the problem

Draw the line, the load and the stub. Explain the two lengths. Students read `match.sel` and say what the objective is, and what its smallest possible value is.

Run `match`. Converged, certified, reflected power `3e-30`: `d = 1.933`, `ls = 0.529`. A perfect match.

Ask whether there is anything left to check.

### 15 to 35: other starts

Students each pick a start, run it, and write their `d`, `ls` and reflected power on the board; or put up the table of section 3.

Twenty-three of 25 report zero reflected power, converged and certified. Their answers are not all the same. Collect them:

- `(1.933, 0.529)`, and `(-1.209, 0.529)`;
- `(2.796, 2.612)`, `(-0.345, 2.612)`, `(2.796, -0.529)`, `(-0.345, -0.529)`.

Ask:

> Six different certified answers with the same objective. How many different circuits is that?

Draw the landscape:

<img src="handouts/many_valleys.png" width="640" alt="A contour map of reflected power over d from 0 to 6.28 and ls from 0 to 3.14. Four pale valleys reaching zero: two low on the map near ls 0.53, at d 1.93 and 5.07, and two high near ls 2.61, at d 2.80 and 5.94. A uniform mid-blue band runs across the whole map at ls 1.57. The answer is marked in the valley at d 1.93, ls 0.53">

The pattern repeats every `pi` in `d`, and (off the picture) every `pi` in `ls`. Adding half a wavelength to either length changes nothing at this frequency. So the six answers reduce to two: `(1.933, 0.529)` and `(2.796, 2.612)`. Within each period there are two valleys, and both touch zero.

### 35 to 50: answers that cannot be built

Nine of the 23 matches came back with a negative length. Ask what a stub of length -0.529 is.

It is not anything. The objective is periodic, so it has a valley at `ls = -0.529` exactly like the one at `2.612`, and Newton's method went to the nearer one. The program has no line saying lengths are positive.

Ask how to get a buildable answer. Two routes: add `pi` afterwards, which is what the table's fourth column does; or say so in the program, as lab 02 did with the force limit. Have students write the constraint line. I did not run it.

A sentence for students:

> The solver returned a correct minimum of the function you wrote. The function you wrote admits circuits you cannot make.

### 50 to 70: the two that can be built

Now the two real answers. Same objective value: zero. Ask whether there is any reason to prefer one.

Students propose criteria: shorter stub, shorter line. The first match uses less of both.

Then the question the program never asked: what happens when the frequency drifts? Explain that an electrical length is proportional to frequency, so at 1.1 times the design frequency every length is 1.1 times as long. Show [`handouts/off_frequency.png`](handouts/off_frequency.png):

<img src="handouts/off_frequency.png" width="560" alt="Fraction of amplitude reflected against frequency from 0.8 to 1.2 of the design frequency. Both matches touch zero at 1.0. The first rises gently on both sides, to 0.42 at 1.1 and 0.64 at 1.2. The second rises steeply above 1.0, to 0.89 at 1.1 and 1.0 at 1.2. A dashed horizontal line at 0.65 marks no stub at all; the second match crosses above it at 1.06">

At the design frequency both are perfect. Ten per cent above it the first reflects 0.420 of the amplitude and the second 0.888. Above 1.06 the second is worse than having no stub. The band over which less than 0.2 is reflected is 0.962 to 1.040 for the first and 0.980 to 1.018 for the second: about twice as wide.

Ask where in the program this difference could have been seen. Nowhere. The objective was the reflection at one frequency, and at that frequency the two are identical.

### 70 to 80: the two that failed

Two starts stopped with reflected power 0.422 and `NOT converged`. Students find the number: it is the load's own reflected power with no stub.

Look at where they stopped: `ls = 1.571`, a quarter wavelength. A short-circuited quarter-wave stub looks like an open circuit; it does nothing. Along that line the reflection is 0.422 whatever `d` is, which is the flat band across the middle of the landscape. sel's note: "the gradient vanishes but this is a saddle point, not a minimum".

Compare with lab 01, where a zero gradient came with a wrong waveform. Here the report names the kind of point and suggests a different start.

### 80 to 90: exit ticket

Students answer on paper:

1. Two answers have the same objective value and are both certified. List three ways they might still differ.
2. Why did nine certified matches have a negative length?
3. Name something you care about in a design of your own that its objective does not mention.

Expected: they may be the same circuit written differently; one may not be buildable; they may differ in a property the objective does not measure. Because the objective is periodic and nothing in the program requires lengths to be positive. The third is the student's own.

---

## 6. What students hand back

One page, using the tables in section 3 and both figures.

1. Reduce the 23 matches to distinct circuits and say how many starts reached each.
2. Recommend one of the two matches for a transmitter whose frequency may drift by 5%, citing the table.
3. Rewrite the selection so that it cannot return a negative length. State what you expect it to return from the start (0.3, 0.3).
4. Rewrite the objective, in words or in sel, so that the two matches would no longer tie.

**Grading.** For question 1: two circuits, from 11 and 12 starts. For question 2: the first; its band below 0.2 reaches 3.8% below and 4.0% above the design frequency, against 2.0% and 1.8% for the second. Neither covers a full 5%, and a good answer says so. For question 3, a constraint such as `st d >= 0, ls >= 0` or bounds on the unknowns; any consistent prediction is acceptable, since I did not run it. For question 4, look for the reflection summed or maximised over a band of frequencies, which is what the gallery example's fourth part does. A student who says the two matches are equivalent because both objectives are zero has missed the lab.

---

## 7. Instructor notes

- **The frequency sweep is the driver's, in numpy.** It scales both electrical lengths by the frequency ratio and holds the load fixed. A real load's impedance also changes with frequency; that is not modelled.
- **The reduced lengths are used for the sweep.** A match built with an extra half wavelength of line is the same circuit at the design frequency and a different one away from it, since every length scales with frequency. The driver does not sweep those.
- **The counts 11 and 12 belong to this grid of starts.** They say nothing about the sizes of the valleys in general.
- **The ridge at a quarter wavelength** is exact: `cot(pi/2) = 0`, so the stub's term vanishes.
- **The witness files differ between the two sel versions** only in the trailing digits of objectives near `1e-25` (one of the four handouts, `start_1.5_2.7`). The handouts are main's.
- **The landscape view's caption says "2% of it breaks a constraint or is undefined".** That is the strip at `ls = 0`, where the stub has no length and `cot` is infinite.
- **Single-stub matching having two solutions per period** is standard transmission-line theory; the gallery checks these two against the Smith chart's closed form. This driver checks only that its complex-number formula agrees with sel's objective.

---

## 8. Checklist

- [ ] The driver runs and prints `all 25 solves and 2 matches agree with the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `match.sel`, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have proposed their own reasons to prefer one match before `off_frequency.png` is shown.

---

## 9. The driver

[`lab05_match.py`](lab05_match.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/match.sel`. It writes the program, four files holding what sel printed, and `match_runs.npz` into the folder it is given, along with a `summary.md` holding the first table of section 3.
