# Physics by minimisation, lab 00: every basis gives a certified answer

## The solver finds the best function you allowed, and says so truthfully

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.
**Prerequisites:** [Selections and Solvers, lab 00](../../selections-and-solvers/lab00-wells/README.md). The time-independent Schrödinger equation and the harmonic oscillator's ground state.
**Tested against:** sel at commit `b264961` (its main branch) and at `49f054a` (a working checkout), with identical output on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

When the unknown is a function, the program must say how the function is written down: here, as a polynomial with a stated number of terms. The solver then finds the best function of that kind. Its report is about that search. `converged` and `certified` mean the best 6-term polynomial was found; they say nothing about whether 6 terms are enough. The basis is a second approximation, outside the solver's view, and it has to be checked separately. The check is cheap: change the basis and see what moves.

Students see this with **one program** for a quantum ground state, and one number in it that changes: the number of terms.

### The same solve with more and more terms

The harmonic well. The exact ground-state energy is 1/2.

| Terms | Energy | Energy error | Largest wavefunction error | What sel says |
|---:|---:|---:|---:|---|
| 6 | 1.136242 | 0.64 | 0.24 | converged, certified |
| 8 | 0.760633 | 0.26 | 0.18 | converged, certified |
| 12 | 0.535974 | 0.036 | 0.066 | converged, certified |
| 16 | 0.502749 | 0.0027 | 0.015 | converged, certified |
| 24 | 0.500002 | 2.1e-06 | 0.00025 | converged, certified |
| 32 | 0.500000 | 2.5e-10 | 1.5e-06 | converged, certified |
| 48 | 0.500000 | below 1e-12 | 1.2e-08 | converged, certified |

Seven certified answers. The first has more than twice the right energy. Every energy is above 1/2. And at 24 terms the energy is right to six figures while the wavefunction is right to four.

### Teaching objective in one sentence

Students should leave able to separate the solver's claim from the basis's adequacy, to use the fact that a variational energy approaches from above, and to judge convergence from successive basis sizes when no exact answer exists.

---

## 2. The source

Included in [`handouts/schrodinger.sel`](handouts/schrodinger.sel). It is `schrodinger.sel` from sel's gallery, unchanged. The parts this lab uses:

```math
\begin{aligned}
\mathrm{h0}&=\arg\min_{u_0}\ \int_{-6}^{6}\Big(\tfrac12\,u_0'(x)^2+V_h(x)\,u_0(x)^2\Big)\,dx\quad\text{s.t.}\quad\int_{-6}^{6}u_0(x)^2\,dx=1,\qquad V_h(x)=\tfrac12x^2 \\
\mathrm{w0}&=\arg\min_{v_0}\ \int_{-6}^{6}\Big(\tfrac12\,v_0'(x)^2+V_w(x)\,v_0(x)^2\Big)\,dx\quad\text{s.t.}\quad\int_{-6}^{6}v_0(x)^2\,dx=1,\qquad V_w(x)=\tfrac18(x^2-4)^2
\end{aligned}
```

```sel
Vh(x) = 0.5 x^2
Vw(x) = (x^2 - 4)^2 / 8
dpsi(u) = \x. '[x] u(x)

gs(x)   = exp(-x^2 / 2)
sx(x)   = x gs(x)
sxx(x)  = (2 x^2 - 1) gs(x)
sw0(x)  = gs(x - 2) + gs(x + 2)
sw1(x)  = gs(x - 2) - gs(x + 2)

h0 = @[u0: R -> R]
  int[x: -6..6] (0.5 dpsi(u0)(x)^2 + Vh(x) u0(x)^2)
  st int[x: -6..6] u0(x)^2 = 1
h0 via newton disc u0: cheb(48) start u0: gs

w0 = @[v0: R -> R]
  int[x: -6..6] (0.5 dpsi(v0)(x)^2 + Vw(x) v0(x)^2)
  st int[x: -6..6] v0(x)^2 = 1
w0 via newton disc v0: cheb(48) start v0: sw0
```

```math
\begin{aligned}
\text{h0}&=\arg\min_{u}\ \int_{-6}^{6}\Big(\tfrac12\,u'(x)^2+\tfrac12x^2\,u(x)^2\Big)dx\quad\text{subject to}\quad\int_{-6}^{6}u(x)^2\,dx=1\\
\text{w0}&=\arg\min_{v}\ \int_{-6}^{6}\Big(\tfrac12\,v'(x)^2+\tfrac{(x^2-4)^2}{8}\,v(x)^2\Big)dx\quad\text{subject to}\quad\int_{-6}^{6}v(x)^2\,dx=1
\end{aligned}
```

The file also holds `h1`, `h2` (excited states of the harmonic well) and `w1` (the double well's second state, the same as `w0` with one more constraint: `int v1(x) v0(x) = 0`).

Things to know before class:

- **The unknown `u0` is a wavefunction.** `@[u0: R -> R]` declares a function.
- **The objective is its energy:** kinetic, `0.5 u'^2`, plus potential, `V u^2`, integrated.
- **The constraint fixes its norm** to 1. The value of the objective at the answer is then the energy.
- **`Vh` is the harmonic well, `Vw` a double well** with minima at `x = -2` and `x = 2`.
- **`disc u0: cheb(48)` is the basis:** a polynomial with 48 coefficients on the interval -6 to 6. This is the number the lab changes.
- **`start u0: gs`** starts the search from a Gaussian.
- **For the harmonic well the exact answer is known:** energy 1/2 and wavefunction `pi^(-1/4) exp(-x^2/2)`.

---

## 3. Measured results

Produced by the driver in section 9. The driver changes `cheb(48)` to `cheb(n)` and nothing else. "Largest wavefunction error" is the largest difference from the exact Gaussian over 1201 points.

The harmonic well is the table of section 1.

**The double well,** where no closed form is available. The two lowest energies, their difference, and how much the difference changed from the row above.

| Terms | Lowest energy | Next | Difference | Change in the difference |
|---:|---:|---:|---:|---:|
| 16 | 0.92336 | 0.98210 | 0.05874 | |
| 24 | 0.90072 | 0.94887 | 0.04814 | -1.1e-02 |
| 32 | 0.90041 | 0.94826 | 0.04785 | -2.9e-04 |
| 48 | 0.90041 | 0.94825 | 0.04785 | -9.8e-07 |
| 64 | 0.90041 | 0.94825 | 0.04785 | 5.2e-12 |

At 16 terms each energy is within 3.6% of its 64-term value and their difference is 23% off.

What sel prints for the harmonic well with 6 terms ([`handouts/h0_6.witness.txt`](handouts/h0_6.witness.txt)):

```text
argmin h0: objective 1.13624 via newton
  converged in 9 iterations, gradient norm 7.71e-10, constraint violation 4.06e-12
  u0 = <function variable u0: Chebyshev degree 5 on [-6, 6]>
  note: local search; convexity is not checked, so this may be a local optimum
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab00_schrodinger.py lab00_out

The driver takes about 40 seconds. It checks all twelve results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `schrodinger.sel`, the three `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** the basis is part of the strategy line, so students edit the file. Have them copy `schrodinger.sel`, change `cheb(48)` on the `h0 via` line, and run:

```text
sel> :load handouts/schrodinger.sel
sel> h0
```

Each solve takes about two seconds.

[`handouts/schrodinger_runs.npz`](handouts/schrodinger_runs.npz) holds what the figures draw: the positions `x`, the exact wavefunction, the computed one at each basis size (`state_6` to `state_48`), the two error curves, and the double well's energies. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a function as the unknown

Walk through `h0`. Students identify the unknown, the energy and the norm. Then the strategy line: ask what `cheb(48)` is for. A computer cannot hold a function; it holds 48 numbers, and the function is built from them.

Run `h0`. Energy 0.500000, converged, certified. It agrees with the textbook.

### 15 to 30: six terms

Students predict what happens with `cheb(6)`: will the solve fail? Will sel complain?

It does neither. `converged in 9 iterations`, certified, energy 1.136. Show [`handouts/three_states.png`](handouts/three_states.png):

<img src="handouts/three_states.png" width="560" alt="The ground-state wavefunction against position from three basis sizes and the exact Gaussian, dashed. With 6 terms it is a broad low hump, 0.52 high, that dips below zero near plus and minus 5 and turns up at the ends. With 12 terms it is narrower, 0.69 high, with small ripples in the tails. With 24 terms it lies on the exact curve, a Gaussian 0.75 high">

Ask:

> sel says converged and certified. The energy is more than double the right one. Is the report wrong?

It is not. Read it: `u0 = <function variable u0: Chebyshev degree 5 on [-6, 6]>`. Among polynomials of degree 5 with unit norm, this one has the least energy, and the solver found it. The report says which set of functions it searched. It was not asked whether that set contains anything close to the truth.

A sentence for students:

> The solver answers "what is the best function of this kind". Whether this kind is good enough is your question.

### 30 to 45: from above

Put up the table of section 1. Students mark what is common to the energy column. Every entry is at or above 0.5, and each is lower than the one before.

Ask why. A smaller basis is a smaller set of functions. The minimum over a smaller set cannot be lower than the minimum over a larger one, and none can be lower than the true ground state. So a variational energy is an upper bound, and more terms can only bring it down.

This is worth having: an energy that goes up when the basis grows means something has gone wrong.

### 45 to 60: the energy flatters the wavefunction

Left panel of [`handouts/two_errors.png`](handouts/two_errors.png):

<img src="handouts/two_errors.png" width="760" alt="Left: on a log axis, the error in the energy and the largest error in the wavefunction against the number of terms from 6 to 48. Both fall; the energy error falls about twice as steeply, from 0.6 to below 1e-12, while the wavefunction error falls from 0.24 to 1e-8. Right: the difference between the double well's two lowest energies against the number of terms, falling from 0.0587 at 16 terms to 0.0481 at 24 and flat at 0.0479 from 32 on">

Both errors fall, and the energy's falls about twice as fast on this axis. At 24 terms the energy is wrong by `2.1e-06` and the wavefunction by `2.5e-04`. At 32, `2.5e-10` and `1.5e-06`.

Ask why. At the minimum, the energy is flat to first order in any change of the function. An error of size `e` in the wavefunction costs an energy of order `e` squared.

So what is the practical consequence? Anything computed from the wavefunction other than the energy (a probability, a position average, a transition rate) is only as good as the wavefunction. An energy that agrees with the literature to six figures does not license six figures elsewhere.

### 60 to 80: checking without the answer

Now the double well. Nothing to compare with. Students say how they would decide whether 16 terms are enough.

Put up the second table of section 3. Read down each column and stop where it stops changing. The lowest energy changes in the second place from 16 to 24, in the fourth from 24 to 32, and not at all to five places after that.

Then the difference of the two energies, right panel of `two_errors.png`. At 16 terms it is 0.0587; converged, it is 0.0479. Each energy at 16 terms is within 3.6% of its final value; their difference is 23% off.

Ask why a difference is harder than either number. The two errors are of similar size and do not cancel, and they are being compared with a quantity twenty times smaller than the energies. The splitting is what an experiment would measure here: it sets how fast the particle tunnels between the wells.

The rule the class should write down: decide what quantity you need, then increase the basis until that quantity stops changing. The last column of the table is that check.

### 80 to 90: exit ticket

Students answer on paper:

1. A solve with a function unknown reports converged, certified. What has been established, and what has not?
2. You increase the basis and a variational energy rises. What do you conclude?
3. You need the tunnelling splitting to 1%. Which row of the double-well table would you accept, and why?

Expected: the best function in the stated basis was found; that the basis is adequate has not. That something is wrong, since a larger set cannot have a higher minimum. 32 terms: the difference changed by `2.9e-04` in reaching it, 0.6% of 0.0479, and by a thousandth of that in the next step.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and both figures.

1. For the 6-term solve, state what sel's report claims, and whether the claim is true.
2. From the table of section 1, estimate how the energy error depends on the wavefunction error. Use the rows for 16, 24 and 32 terms.
3. Without using the exact value 1/2, say at which basis size you would have accepted the harmonic energy to four figures, and how you decided.
4. For the double well, give the splitting with an uncertainty, and say where the uncertainty comes from.

**Grading.** For question 2: the energy error is roughly the square of the wavefunction error times a factor that grows from about 12 to about 110 over those rows; accept "roughly quadratic". For question 3: 24 terms, since the change from 16 to 24 is 0.0027 and the next change is `2e-06`. For question 4: 0.04785, good to about `1e-06` on the evidence of the 32-to-48 change. A student who reports the 16-term splitting because the solve was certified has missed the lab.

---

## 7. Instructor notes

- **The interval -6 to 6 is also part of the basis.** The wavefunction is forced to live there. For these wells the true state is negligible at the ends; this lab does not vary the interval. Lab 04 of this course is where that matters.
- **The 48-term energy error is rounding** (the driver measured `-4e-15`) and is drawn at `1e-16` in the figure, which makes the last segment of that curve steeper than it should be read.
- **"Roughly the square"** is the textbook result for a variational minimum. The measured ratio of energy error to squared wavefunction error is 10.8, 8.2, 8.2, 11.7, 32.4 and 112.2 for 6 to 32 terms, so it is not a clean constant here; the largest pointwise error is not the norm the theorem is stated in.
- **The upper-bound property is asserted by the driver** for every harmonic solve, with a tolerance of `1e-12` for rounding.
- **The double well's "converged" values are the 64-term ones.** They are not checked against an independent method in this driver; sel's gallery compares them with a finite-difference eigensolver.
- **The sign of a wavefunction is arbitrary.** The driver flips each to be positive at the centre before comparing.
- **Every solve says "convexity is not checked".** The energy with a norm constraint is not a convex problem; the start from a Gaussian is what selects the ground state. I did not try other starts.

---

## 8. Checklist

- [ ] The driver runs and prints `all 7 harmonic and 5 double-well results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `schrodinger.sel`, the three `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted what sel will say with 6 terms before it is run.

---

## 9. The driver

[`lab00_schrodinger.py`](lab00_schrodinger.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/schrodinger.sel`. It writes three files holding what sel printed, and `schrodinger_runs.npz`, into the folder it is given, along with a `summary.md` holding the tables.
