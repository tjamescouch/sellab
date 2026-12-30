# Physics by minimisation, lab 02: a basis too small is a rod too stiff

## A coarse basis can change what the physics does, and not only how accurately

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.
**Prerequisites:** [lab 00](../lab00-schrodinger/README.md). Euler buckling helps; the session explains what it needs.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

In lab 00 a small basis gave a worse number. Here it gives a different event. A compressed rod stays straight until Euler's critical load, 9.87 in this program's units, and then buckles. With a two-term basis the rod stays straight until load 12. Between those loads the coarse solve reports a straight rod, converged and certified, with nothing in the report to question, because a straight rod is represented perfectly by any basis. A basis that cannot bend the right way makes the structure stiffer than it is, and the error shows up as a threshold in the wrong place.

Students see this with **one program** for a buckling rod, five bases, and loads either side of the threshold.

### Where each basis first buckles

| Terms | First buckles between | At load 10.5 | At load 11.5 | What sel says at 10.5 and 11.5 |
|---:|---|---|---|---|
| 2 | 12.00 and 12.01 | straight | straight | converged, certified |
| 3 | 12.00 and 12.01 | straight | straight | converged, certified |
| 4 | 9.87 and 9.88 | bent 0.695 rad | bent 1.084 rad | converged; series not resolved |
| 6 | 9.87 and 9.88 | bent 0.699 rad | bent 1.088 rad | converged, certified |
| 20 | 9.87 and 9.88 | bent 0.699 rad | bent 1.088 rad | converged, certified |

Euler's load is `pi^2 = 9.8696`. The wrong answers are the certified ones.

### Teaching objective in one sentence

Students should leave able to explain why restricting a basis stiffens a structure, to recognise that a trivial solution passes every resolution check, and to test a threshold by refining the basis.

---

## 2. The source

Included in [`handouts/elastica.sel`](handouts/elastica.sel). It is `elastica.sel` from sel's gallery, without the lines that draw its picture.

```math
\mathrm{elastica}=\arg\min_{\mathit{th}}\ \int_0^1\Big(\tfrac12\,\mathit{th}'(s)^2+\mathit{lam}\,\cos\mathit{th}(s)\Big)\,ds\quad\text{s.t.}\quad\int_0^1\sin\mathit{th}(s)\,ds=0
```

```sel
lam = 10.5

elastica = @[th: R -> R]
  int[s: 0.0..1.0] (0.5 * thp(s)^2 + lam * cos(th(s)))
  st int[s: 0.0..1.0] sin(th(s)) = 0.0
  where thp(s) = '[s] th(s)

elastica via newton disc th: cheb(20) quad 48
```

```math
\text{elastica}=\arg\min_{\theta}\ \int_0^1\Big(\tfrac12\,\theta'(s)^2+\lambda\cos\theta(s)\Big)ds\quad\text{subject to}\quad\int_0^1\sin\theta(s)\,ds=0
```

Things to know before class:

- **A thin rod of length 1,** hinged at both ends, pushed end to end by a load `lam`.
- **The unknown `th(s)` is the angle** the rod makes with the line of the load, at distance `s` along it. A straight rod has `th = 0` everywhere.
- **The objective is the energy:** bending, `0.5 th'^2`, plus `lam cos(th)`. As the rod bends its ends come together, `cos(th)` falls, and the load does work.
- **The constraint keeps both ends on the line of the load.**
- **A straight rod has energy exactly `lam`.** Anything lower has bent.
- **`disc th: cheb(20)`** is the basis: the angle is a polynomial with 20 coefficients. With `cheb(2)` the angle is a straight line in `s`.
- **Euler's critical load is `pi^2 = 9.8696`.** The exact bent shape is known in terms of elliptic functions; the driver checks the 20-term answers against it.

---

## 3. Measured results

Produced by the driver in section 9, which changes `lam` and `cheb(20)` and nothing else. The driver flips a rod that buckled the other way; the two are the same.

| Terms | Load | Energy | Straight rod's energy | Largest angle | Says |
|---:|---:|---:|---:|---:|---|
| 2 | 9.0 | 9.0000 | 9.0000 | 0.000 | converged, certified |
| 2 | 10.5 | 10.5000 | 10.5000 | 0.000 | converged, certified |
| 2 | 11.5 | 11.5000 | 11.5000 | 0.000 | converged, certified |
| 2 | 12.5 | 12.4832 | 12.5000 | 0.637 | converged |
| 3 | 9.0 | 9.0000 | 9.0000 | 0.000 | converged, certified |
| 3 | 10.5 | 10.5000 | 10.5000 | 0.000 | converged, certified |
| 3 | 11.5 | 11.5000 | 11.5000 | 0.000 | converged, certified |
| 3 | 12.5 | 12.4832 | 12.5000 | 0.637 | converged, certified |
| 4 | 9.0 | 9.0000 | 9.0000 | 0.000 | converged, certified |
| 4 | 10.5 | 10.4626 | 10.5000 | 0.695 | converged |
| 4 | 11.5 | 11.2643 | 11.5000 | 1.084 | converged |
| 4 | 12.5 | 11.9240 | 12.5000 | 1.336 | converged |
| 6 | 9.0 | 9.0000 | 9.0000 | 0.000 | converged, certified |
| 6 | 10.5 | 10.4616 | 10.5000 | 0.699 | converged, certified |
| 6 | 11.5 | 11.2602 | 11.5000 | 1.088 | converged, certified |
| 6 | 12.5 | 11.9145 | 12.5000 | 1.340 | converged, certified |
| 20 | 9.0 | 9.0000 | 9.0000 | 0.000 | converged, certified |
| 20 | 10.5 | 10.4616 | 10.5000 | 0.699 | converged, certified |
| 20 | 11.5 | 11.2601 | 11.5000 | 1.088 | converged, certified |
| 20 | 12.5 | 11.9143 | 12.5000 | 1.340 | converged, certified |

**The rod turned end for end** (20 terms):

| Load | Start | Energy | Largest angle | Says |
|---:|---|---:|---:|---|
| 5 | as written | 5.0000 | 0.000 | converged, certified |
| 5 | angle 3 everywhere | -5.0000 | 3.142 | converged, certified |
| 40 | as written | -40.0000 | 3.142 | converged, certified |

What sel prints for two terms at load 10.5 and at load 12.5 ([`handouts/load10.5_terms2.witness.txt`](handouts/load10.5_terms2.witness.txt), [`load12.5_terms2`](handouts/load12.5_terms2.witness.txt)):

```text
argmin elastica: objective 10.5 via newton
  converged in 2 iterations, gradient norm 0.00e+00
  th = <function variable th: Chebyshev degree 1 on [0, 1]>
  note: local search; convexity is not checked, so this may be a local optimum
```

```text
argmin elastica: objective 12.4832 via newton
  converged in 24 iterations, gradient norm 9.18e-09, constraint violation 2.78e-17
  th = <function variable th: Chebyshev degree 1 on [0, 1]>
  note: local search; convexity is not checked, so this may be a local optimum; the Chebyshev series for 'th' is not resolved (its trailing coefficients are not small) -- raise disc th: cheb(...) and quad N
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab02_elastica.py lab02_out

The driver takes about 4 minutes; most of that is the bisection for each basis's threshold. It checks all 28 results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `elastica.sel`, the five `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** the load can be changed live; each solve takes a second or two.

```text
sel> :load handouts/elastica.sel
sel> elastica
sel> lam = 9.0
sel> elastica
```

To change the basis, students edit `cheb(20)` in a copy of the file.

[`handouts/elastica_runs.npz`](handouts/elastica_runs.npz) holds what the figures draw: the largest angle at eleven loads from 9 to 14 for 2 and for 20 terms (`amp_2`, `amp_20` against `sweep`), the exact curve, and three rod shapes. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a rod under load

Push on the ends of a plastic ruler. It stays straight, then bows. Students read the program and say what `th` is, what a straight rod's energy is, and why bending could lower it.

Run `elastica` at load 9: energy 9.0000, straight. At 10.5: energy 10.4616, less than 10.5, largest angle 0.699 rad. It has buckled. Euler's load is `pi^2 = 9.87`.

### 15 to 35: two terms

Students copy the file and change `cheb(20)` to `cheb(2)`. Predict the result at load 10.5.

Energy 10.5000. Straight. `converged in 2 iterations, gradient norm 0.00e+00`, certified. Try 11.5: straight, certified.

Ask:

> Twenty terms say the rod has buckled by 0.7 radians. Two terms say it is straight, and the report has no warning. Which do you believe, and what in the two-term report could have told you?

Nothing in it could. The straight rod is `th = 0`, which a two-term polynomial represents exactly. sel checks whether the answer is resolved by looking at its trailing coefficients, and here they are all zero. The answer is perfectly resolved. It is the alternatives that are not.

Put up the table of section 1. Two and three terms first buckle at load 12.00; four or more at 9.87.

### 35 to 50: why 12

Have students do the calculation; it takes five minutes. With two terms the angle is a straight line, `th = a (1 - 2s)`, which satisfies the end constraint. For small `a`:

- bending energy: `0.5 (2a)^2 = 2 a^2`;
- load term: `lam (1 - a^2/6)`, since the average of `(1 - 2s)^2` is 1/3.

The energy is `lam + a^2 (2 - lam/6)`. Bending lowers it only when `lam > 12`.

The true buckled shape near the threshold is a cosine, `cos(pi s)`, and it needs load 9.87. The straight-line shape is a worse way to bend: it costs more bending energy for the same shortening. A rod allowed only that shape holds out longer.

A sentence for students:

> Taking functions away from a minimisation can only raise the minimum. For a structure, that means a restricted model is always at least as stiff as the real thing.

This is the same fact as lab 00's "energies approach from above", with a consequence an engineer would care about: the coarse model overestimates the load the rod can carry, by 22%.

### 50 to 65: past the threshold

Show [`handouts/pitchfork.png`](handouts/pitchfork.png):

<img src="handouts/pitchfork.png" width="560" alt="Largest angle against load from 9 to 14. The exact curve, dashed, leaves zero at 9.87 and rises steeply then more gently to 1.61 rad at load 14. The 20-term values lie on it, sampled every 0.5 in load. The 2-term values are zero up to load 12, then rise to 0.64 at 12.5 and 1.23 at 14, well below the others">

The 20-term points sit on the exact curve. The two-term rod buckles late and bends less at every load after. The shapes, [`handouts/shapes.png`](handouts/shapes.png):

<img src="handouts/shapes.png" width="560" alt="The rod's centre line. At load 10.5 with 20 terms, a shallow arch 0.21 high whose ends are 0.88 apart. At load 12.5 with 20 terms, a tall arch 0.35 high, ends 0.59 apart. At load 12.5 with 2 terms, a low arch 0.15 high, ends 0.93 apart">

At load 12.5 the two-term rod's ends are 0.93 apart; the real rod's are 0.59 apart.

Now read the two-term report at 12.5: converged, **not** certified, and "the Chebyshev series for 'th' is not resolved (its trailing coefficients are not small) -- raise disc th: cheb(...)". Once the rod bends, the coarse basis shows. The four-term rows carry the same note. So the warning exists, and it fires on the bent rod. It cannot fire on the straight one.

### 65 to 80: what else the model allows

Back to 20 terms. Run load 40 as written. Energy -40.0000, largest angle 3.142, converged, certified.

Students work out what shape that is. The angle is `pi` everywhere: the rod is straight, pointing the other way. It has turned end for end, so the load now pulls it instead of pushing.

Is that a quirk of large loads? Start the load-5 solve from an angle of 3 (a `start th:` on the strategy line): energy -5.0000, certified. As written, load 5 gives the straight rod at 5.0000, also certified. Two certified answers ten apart, and the lower one is the turned rod.

So at every load, the lowest energy this program allows is a rod that has swapped its ends. The straight and buckled rods are local minima. Nothing in the program says which end is which.

Ask whether this is a failure of the basis. It is not; it is the model. Course 3's last lab met the same thing as negative stub lengths. The basis decides which functions can be written; the model decides which of them mean something.

### 80 to 90: exit ticket

Students answer on paper:

1. With two terms at load 11, sel reports a straight rod, certified. Why is there no resolution warning?
2. A coarse model says a column carries load 12. What can you say about the real column?
3. How would you check a threshold computed with one basis?

Expected: because the zero function is exactly representable, so its trailing coefficients are zero. That it carries no more than that, and may carry less. Refine the basis and see whether the threshold moves; here it moved from 12.00 to 9.87 between 3 and 4 terms and not after.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and both figures.

1. From the table of section 3, state for each basis whether it has buckled at load 11.5, and what sel reports.
2. Derive the two-term buckling load of 12. Say why it must be at least `pi^2`.
3. Which rows of the table carry a warning? What do they have in common, and which wrong rows carry none?
4. At load 40 the certified answer has energy -40. Describe the rod, and write the one line you would add to the program to exclude it.

**Grading.** For question 3: the two-term row at 12.5 and the three four-term buckled rows are not certified; all are bent rods in small bases. The six straight-rod rows at loads 10.5 and 11.5 with 2 and 3 terms are wrong and certified. For question 4: straight and reversed; a bound on the angle, such as `st th(s) <= 2` with its mirror, or any constraint that keeps the far end ahead of the near end. I did not run a constrained version; accept a reasoned line. A student who says the two-term answer is right below load 12 because it is certified has missed the lab.

---

## 7. Instructor notes

- **Three terms buckle at the same load as two.** The third polynomial is even about the rod's middle and the buckling shape is odd, so it does not help. Four terms add the cubic, which does. I infer this from the symmetry; the driver measures only the thresholds.
- **The thresholds are brackets from nine bisection steps** between loads 9 and 14, about 0.01 wide. "Buckled" means a largest angle above 0.001 rad.
- **The exact curve** is `sqrt(load) = 2 K(sin(angle/2))`, with `K` the complete elliptic integral, computed in the driver by the arithmetic-geometric mean. The driver asserts the 20-term amplitudes satisfy it to `1e-5`.
- **The 20-term line in the pitchfork figure** is drawn through points 0.5 apart in load, so it leaves zero at 9.5 on the page. The bisection puts the threshold between 9.87 and 9.88.
- **The three-term row at load 12.5 is certified** with the same answer as the uncertified two-term row. In three terms the last coefficient is zero by symmetry, so the series looks resolved. This is the lab's point in miniature.
- **Why the default start buckles at all.** The straight rod satisfies the first-order conditions at every load. sel's Newton method checks curvature and leaves it when it is a saddle; the gallery's notes describe this.
- **The turned rod at load 40 from the default start** is what the solver did; I did not find the load at which it first prefers that to the buckled rod. At loads up to 20 it returned the buckled one.

---

## 8. Checklist

- [ ] The driver runs and prints `all 20 solves, 5 brackets and 3 turned-rod results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `elastica.sel`, the five `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted the two-term result at load 10.5 before it is run.

---

## 9. The driver

[`lab02_elastica.py`](lab02_elastica.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/elastica.sel`. It writes five files holding what sel printed, and `elastica_runs.npz`, into the folder it is given, along with a `summary.md` holding the tables.
