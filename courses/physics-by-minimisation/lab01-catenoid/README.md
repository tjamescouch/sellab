# Physics by minimisation, lab 01: an area below the least possible

## When the problem has no answer in your basis, the numbers stop meaning anything

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.
**Prerequisites:** [lab 00](../lab00-schrodinger/README.md). Surfaces of revolution; `cosh`.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 00's basis was too small, and the answer was poor but honest: an energy that was too high. This lab's basis fails differently. A soap film between two rings exists only while the rings are close. Pull them further apart and the film pinches off, leaving a flat disk on each ring. That shape is not a smooth profile, and the program's family of functions cannot hold it. The optimiser tries anyway, and at one setting reports an area of 1.940 where nothing can have less than 6.283. The number is a product of the integration rule, which is part of the basis too. sel does not accept it, and says why.

Students see this with **one program**, seven ring separations and two integration rules.

### Seven separations

| Rings apart | Area, 64 points | Area, 256 points | Closed form | What sel says |
|---:|---:|---:|---:|---|
| 0.6 | 3.711 | 3.711 | 3.711 | converged, certified |
| 1.0 | 5.992 | 5.992 | 5.992 | converged, certified |
| 1.2 | 7.000 | 7.000 | 7.000 | converged, certified |
| 1.3 | 7.440 | 7.440 | 7.440 | converged, certified |
| 1.4 | 1.940 | 6.283 | no film exists | NOT converged; under-resolved |
| 1.6 | 4.693 | 6.283 | no film exists | NOT converged |
| 2.0 | 6.069 | 6.283 | no film exists | NOT converged |

Two flat disks have area 6.283. Three of the reported areas are below it. And two of the certified ones, 7.000 and 7.440, are above it: a certified film that is not the least-area surface.

### Teaching objective in one sentence

Students should leave able to recognise a problem whose answer lies outside the basis, to treat the integration rule as part of the basis, and to use a physical bound to reject a number.

---

## 2. The source

Included in [`handouts/catenoid.sel`](handouts/catenoid.sel). It is `catenoid.sel` from sel's gallery, unchanged.

```math
\mathrm{catenoid}=\arg\min_{v}\ \int_{-1}^{1}2\pi\,r(t)\sqrt{\Big(\frac H2\Big)^2+r'(t)^2}\;dt,\qquad r(t)=e^{-\log(1+e^{v(t)})\,(1-t^2)}
```

```sel
H = 1.0

catenoid = @[v: R -> R]
  int[t: -1.0..1.0] (2.0 * pi * r(t) * sqrt((H / 2.0)^2 + rp(t)^2))
  where r(t)  = exp(-log(1.0 + exp(v(t))) * (1.0 - t^2))
        rp(t) = '[t] r(t)

catenoid via lbfgs(600) >> newton disc v: cheb(28) quad 64
```

```math
\text{catenoid}=\arg\min_{v}\ \int_{-1}^{1}2\pi\,r(t)\sqrt{(H/2)^2+r'(t)^2}\;dt,\qquad r(t)=e^{-\ln(1+e^{v(t)})\,(1-t^2)}
```

Things to know before class:

- **Two rings of radius 1,** a distance `H` apart on a common axis. The film is a surface of revolution; `r(t)` is its radius, with `t` running from one ring (-1) to the other (1).
- **The objective is the film's area.**
- **`r` is built to be 1 on both rings and positive in between,** whatever `v` is. The boundary condition needs no constraint. It also means the radius can approach zero and never reach it.
- **`disc v: cheb(28)`** is the polynomial basis for `v`. **`quad 64`** is the integration rule: the integral is a weighted sum of the integrand at 64 points.
- **The closed form.** Where a film exists it is `r = c cosh(z/c)`, with `c` fixed by the rings. That equation has a solution only for `H` up to 1.3255.
- **Two flat disks,** one on each ring, have area `2 pi = 6.283` at any separation.

---

## 3. Measured results

Produced by the driver in section 9, which changes `H` and `quad` and nothing else. Where a film exists, the driver asserts the certified area matches the closed form to `1e-4`.

| Rings apart | Points | Area | Narrowest radius | Closed form | Says |
|---:|---:|---:|---:|---:|---|
| 0.6 | 64 | 3.711 | 0.952 | 3.711 | converged, certified |
| 0.6 | 256 | 3.711 | 0.952 | 3.711 | converged, certified |
| 1.0 | 64 | 5.992 | 0.848 | 5.992 | converged, certified |
| 1.0 | 256 | 5.992 | 0.848 | 5.992 | converged, certified |
| 1.2 | 64 | 7.000 | 0.745 | 7.000 | converged, certified |
| 1.2 | 256 | 7.000 | 0.745 | 7.000 | converged, certified |
| 1.3 | 64 | 7.440 | 0.642 | 7.440 | converged, certified |
| 1.3 | 256 | 7.440 | 0.642 | 7.440 | converged, certified |
| 1.4 | 64 | 1.940 | 0.000 | no film | NOT converged; integral under-resolved |
| 1.4 | 256 | 6.283 | 0.000 | no film | NOT converged; integral under-resolved |
| 1.6 | 64 | 4.693 | 0.000 | no film | NOT converged; integral under-resolved |
| 1.6 | 256 | 6.283 | 0.000 | no film | NOT converged |
| 2.0 | 64 | 6.069 | 0.000 | no film | NOT converged; integral under-resolved |
| 2.0 | 256 | 6.283 | 0.000 | no film | NOT converged |

What sel prints for rings 1.2 apart, and for 1.4 apart with each rule ([`handouts/H1.2_quad64.witness.txt`](handouts/H1.2_quad64.witness.txt), [`H1.4_quad64`](handouts/H1.4_quad64.witness.txt), [`H1.4_quad256`](handouts/H1.4_quad256.witness.txt)):

```text
argmin catenoid: objective 6.99964 via lbfgs(600) >> newton
  converged in 1 iterations, gradient norm 1.42e-14
  v = <function variable v: Chebyshev degree 27 on [-1, 1]>
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

```text
argmin catenoid: objective 1.94039 via lbfgs(600) >> newton
  NOT converged in 23 iterations, gradient norm 7.09e-02
  v = <function variable v: Chebyshev degree 27 on [-1, 1]>
  note: local search; convexity is not checked, so this may be a local optimum; the integral is under-resolved: the objective is 1.94039 with the current quadrature but not even finite with twice the points -- the iterate has structure between the quadrature nodes; raise quad N in the strategy
```

```text
argmin catenoid: objective 6.28326 via lbfgs(600) >> newton
  NOT converged in 1 iterations, gradient norm 1.32e-06
  v = <function variable v: Chebyshev degree 27 on [-1, 1]>
  note: local search; convexity is not checked, so this may be a local optimum; the integral is under-resolved: the objective is 6.28326 with the current quadrature but not even finite with twice the points -- the iterate has structure between the quadrature nodes; raise quad N in the strategy
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab01_catenoid.py lab01_out

The driver takes about 30 seconds. It checks all 14 solves against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `catenoid.sel`, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** the separation can be changed live; each solve takes about a second.

```text
sel> :load handouts/catenoid.sel
sel> catenoid
sel> H = 1.4
sel> catenoid
```

To change the integration rule, students edit `quad 64` in a copy of the file.

[`handouts/catenoid_runs.npz`](handouts/catenoid_runs.npz) holds what the figures draw: the reported areas at each separation for each rule, the closed-form curve, and the film's radius along its axis for every solve (`r_<H>_<points>` against `z_<H>`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a film between two rings

Dip two rings in soap solution and the film between them necks in. Draw it. Students read the program: what is the unknown, what is minimised, and how is the film held to the rings?

Run `catenoid` with the rings 1.0 apart. Area 5.992, converged, certified; the closed form is 5.992. Run 0.6: 3.711, and 3.711.

### 15 to 30: a certified film that is not the smallest

Run 1.2. Converged, certified, area 7.000, and it matches the closed form.

Ask students to compute the area of two flat disks, one across each ring: `2 pi = 6.283`. That is less than 7.000.

> sel certified a film of area 7.000. A surface spanning the same two rings has area 6.283. Is the certificate wrong?

Read the note: "a strict local minimum ... global optimality is still not checked". The film is a minimum among nearby smooth films, and a real soap film would sit there. The two disks are not a nearby smooth film. They are not any `r(t)` the program can write: the radius would have to be zero between the rings, and `r` is built to be positive.

From the table: at 1.0 the film has less area than the disks (5.992), at 1.2 more. Somewhere between, the two exchange. The program's family holds one of the two candidates.

### 30 to 50: no film at all

Students predict the area at 1.4, from the trend 5.992, 7.000, 7.440.

Run it. `NOT converged`, area 1.940. Show [`handouts/area_against_separation.png`](handouts/area_against_separation.png):

<img src="handouts/area_against_separation.png" width="560" alt="Reported area against ring separation from 0.6 to 2.0. Up to 1.3 both integration rules follow the dashed closed-form curve, rising from 3.7 to 7.4 and crossing the dashed horizontal line at 6.283, two flat disks, near 1.05. Beyond 1.3 the 256-point values sit on the two-disk line. The 64-point values drop to 1.94 at 1.4, then 4.69 at 1.6 and 6.07 at 2.0, all below the line">

Ask:

> Can a surface spanning these rings have area 1.94?

It cannot. Past `H = 1.3255` the equation for the film has no solution, and the least area available is the two disks. A number below 6.283 is not a small error. It is impossible.

Show what the optimiser built, [`handouts/profiles.png`](handouts/profiles.png):

<img src="handouts/profiles.png" width="560" alt="The film's radius along its axis. For rings 1.0 and 1.3 apart, smooth curves sagging from 1 at the rings to 0.85 and 0.64 at the middle. For rings 1.4 apart, with either integration rule, the radius drops from 1 to zero within a hair's breadth of each ring and is zero everywhere between">

The radius falls from 1 to nearly zero within a sliver at each ring and stays there. It is the optimiser's attempt at two disks, made from a function that must be smooth and positive.

### 50 to 65: where 1.94 came from

Students explain how that shape can be scored at 1.94.

The area integral is a sum over 64 points. The two near-vertical walls are where almost all the area is, and they are thinner than the spacing of the points. The sum mostly misses them. The optimiser is minimising the sum, so it is rewarded for hiding area between the points.

Now read the note: "the integral is under-resolved: the objective is 1.94039 with the current quadrature but not even finite with twice the points -- the iterate has structure between the quadrature nodes". sel re-evaluated the answer with a finer rule, got something different, and refused to call it converged.

A sentence for students:

> The optimiser minimises what you compute, which is a sum at 64 points. If the sum can be made small without the integral being small, it will be.

### 65 to 80: a finer rule

With 256 points the same three separations all report 6.283: the two disks. Is that the answer?

It is the right number. Look at what sel says: still `NOT converged`, and at 1.4 still under-resolved. The shape is the same sliver-and-floor; the true minimiser is still not in the family, and the search is approaching something it cannot reach.

So what does the table establish? That past 1.3 this program has no answer, and the report says so at every setting. The 6.283 is believable because it equals a bound known from outside the computation, not because the solve reported it.

Ask what a student without the closed form would have had. The status line, the note, and the area of two disks, which needs no calculus.

### 80 to 90: exit ticket

Students answer on paper:

1. Rings 1.2 apart give a certified area of 7.000, more than two disks. What does the certificate claim?
2. Why can the 64-point rule report an area below 6.283?
3. Name a bound, in a problem of your own, that an answer must respect whatever the solver says.

Expected: that it is a minimum among nearby functions in the family; the note says global optimality is not checked. Because the area sits in walls thinner than the spacing of the points, so the sum misses it. The third is the student's own: an energy above a known ground state, a probability between 0 and 1, a length that is positive.

---

## 6. What students hand back

One page, using the table in section 3 and both figures.

1. From the table, between which two separations does the film stop being the least-area surface? Between which does it stop existing? What changed in sel's report at each?
2. For rings 1.4 apart with 64 points, state the reported area, the bound it breaks, and the sentence in sel's output that tells you not to use it.
3. The 256-point rule gives 6.283 past 1.3. Give one reason to believe the number and one reason not to treat the solve as an answer.
4. The program cannot represent two disks. Point to the line that makes this so.

**Grading.** For question 1: between 1.0 and 1.2, and nothing changed in the status, only the area crossing 6.283; between 1.3 and 1.4, where the status became NOT converged. A full answer notices that the first transition is invisible in the report. For question 3: it equals the two-disk area; the solve is NOT converged and the minimiser is outside the family. For question 4: the `where r(t) = exp(...)` line. A student who reports 1.940 as the area at 1.4 has missed the lab.

---

## 7. Instructor notes

- **The two critical separations,** 1.0554 (where the film's area passes two disks) and 1.3255 (where the film ceases to exist), are standard results for this problem; sel's gallery computes both from the closed form. This driver does not locate them; it only brackets them between its seven separations.
- **Every solve here is a cold start** from the program as written. sel's gallery follows the film up to 1.31 by warm-starting each solve from the last; I did not need that for these separations.
- **At 1.6 and 2.0 with 256 points** the note does not say under-resolved, and the solve is still NOT converged, by its gradient. The reported areas there, 6.28323 and 6.28328, are a little above `2 pi`.
- **"Narrowest radius 0.000"** is the smallest value over 401 sample points, rounded. The radius is positive by construction.
- **The areas past 1.3 with 64 points** (1.940, 4.693, 6.069) are the same on both sel versions I ran. They are artefacts and I would not expect them to be stable across platforms; the driver pins them to three places and will say so if they move.
- **A real film** past the limit pops. The program has no dynamics; the closest it comes is failing to converge.
- **The polynomial basis for `v` is not varied in this lab.** Lab 00 did that.

---

## 8. Checklist

- [ ] The driver runs and prints `all 14 solves match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `catenoid.sel`, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted the area at 1.4 before it is run.

---

## 9. The driver

[`lab01_catenoid.py`](lab01_catenoid.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/catenoid.sel`. It writes four files holding what sel printed, and `catenoid_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
