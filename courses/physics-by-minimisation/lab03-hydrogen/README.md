# Physics by minimisation, lab 03: the box is part of the basis

## Too small a box squeezes the atom; too large a box starves it

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, chemistry or applied mathematics.
**Prerequisites:** [lab 00](../lab00-schrodinger/README.md). The hydrogen atom's energy levels.
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. An older checkout, `49f054a`, gives the same energies and withholds four certificates (section 7). Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

An atom's wavefunction extends to infinity. A computation puts it in a box and pins it to zero at the wall. Where the wall goes is a choice, and it belongs to the basis as much as the number of terms does. Put the wall too close and the atom is squeezed: every energy rises, and a state that should be bound can come out with positive energy. Put it too far and the same number of terms is spread over a region that is mostly empty, and the part near the nucleus is no longer resolved. Each state has its own good range, and the report is certified across almost all of the bad ones.

Students see this with **one program** for hydrogen's two lowest states, 24 terms, and the wall moved from 4 to 240 Bohr radii.

### One atom in nine boxes

Exact energies: -0.5 and -0.125 Hartree.

| Box edge | Ground state (1s) | Its error | First excited (2s) | Its error |
|---:|---:|---:|---:|---:|
| 4 | -0.483265 | 1.7e-02 | 0.420236 | 5.5e-01 |
| 6 | -0.499277 | 7.2e-04 | 0.012725 | 1.4e-01 |
| 8 | -0.499975 | 2.5e-05 | -0.084739 | 4.0e-02 |
| 12 | -0.500000 | 2.0e-08 | -0.121416 | 3.6e-03 |
| 20 | -0.500000 | below 1e-10 | -0.124987 | 1.3e-05 |
| 30 | -0.500000 | below 1e-10 | -0.125000 | 3.5e-09 |
| 60 | -0.500000 | 2.3e-07 | -0.125000 | below 1e-10 |
| 120 | -0.498508 | 1.5e-03 | -0.124996 | 4.1e-06 |
| 240 | -0.441478 | 5.9e-02 | -0.120290 | 4.7e-03 |

All 18 solves converged. All but the two in the last row are certified. The ground state is best in boxes of 20 to 30; the excited state in a box of 60.

### Teaching objective in one sentence

Students should leave able to treat the domain as a basis choice, to say why a box can be wrong in both directions, and to choose it for the state they need.

---

## 2. The source

Included in [`handouts/hydrogen.sel`](handouts/hydrogen.sel). It is the two radial solves of `hydrogen.sel` from sel's gallery, rewritten so that the box edge `Rm` is one number (the gallery writes `Rm = 30` into several constants), and with 24 terms where the gallery uses 56.

```math
\begin{aligned}
\mathrm{h1s}&=\arg\min_{w_1}\ \int_0^{R_m}\Big(\tfrac12\,\mathrm{drad}(w_1)(r)^2-\frac{r\,(R_m-r)^2}{\mathrm{half}^4}\,w_1(r)^2\Big)\,dr\quad\text{s.t.}\quad\int_0^{R_m}\mathrm{rad}(w_1)(r)^2\,dr=1 \\
\mathrm{h2s}&=\arg\min_{w_2}\ \int_0^{R_m}\Big(\tfrac12\,\mathrm{drad}(w_2)(r)^2-\frac{r\,(R_m-r)^2}{\mathrm{half}^4}\,w_2(r)^2\Big)\,dr \\
&\qquad\text{s.t.}\quad\int_0^{R_m}\mathrm{rad}(w_2)(r)^2\,dr=1,\qquad\int_0^{R_m}\mathrm{rad}(w_2)(r)\,\mathrm{rad}(w_1)(r)\,dr=0 \\
\mathrm{rad}(w)(r)&=\frac{r\,(R_m-r)}{\mathrm{half}^2}\,w(r),\qquad \mathrm{drad}(w)=\mathrm{rad}(w)',\qquad \mathrm{half}=\frac{R_m}2
\end{aligned}
```

```sel
Rm = 30.0
half = Rm / 2.0
env(r) = r * (Rm - r) / half^2
rad(w)  = \r. env(r) * w(r)
drad(w) = \r. '[r] rad(w)(r)
sk1(r) = exp(-r)
sk2(r) = (1.0 - r / 2.0) * exp(-r / 2.0)

h1s = @[w1: R -> R] int[r: 0.0..Rm] (0.5 * drad(w1)(r)^2 - (r * (Rm - r)^2 / half^4) * w1(r)^2)
  st int[r: 0.0..Rm] rad(w1)(r)^2 = 1
h1s via newton disc w1: cheb(24) quad 96 start w1: sk1

h2s = @[w2: R -> R] int[r: 0.0..Rm] (0.5 * drad(w2)(r)^2 - (r * (Rm - r)^2 / half^4) * w2(r)^2)
  st int[r: 0.0..Rm] rad(w2)(r)^2 = 1,
     int[r: 0.0..Rm] rad(w2)(r) * rad(w1)(r) = 0
h2s via newton disc w2: cheb(24) quad 96 start w2: sk2
```

```math
\begin{aligned}
\text{h1s}&=\arg\min_{u}\ \int_0^{R_m}\Big(\tfrac12\,u'(r)^2-\frac{u(r)^2}{r}\Big)dr\quad\text{subject to}\quad\int_0^{R_m}u^2\,dr=1,\qquad u(r)=\frac{r\,(R_m-r)}{(R_m/2)^2}\,w(r)\\
\text{h2s}&=\text{the same, with}\quad\int_0^{R_m}u_{2s}\,u_{1s}\,dr=0
\end{aligned}
```

Things to know before class:

- **Units:** distances in Bohr radii, energies in Hartree. One Hartree is 27.211 eV; the ground state's -0.5 is the familiar -13.6 eV.
- **`u(r)` is `r` times the radial wavefunction.** Its energy is kinetic, `0.5 u'^2`, plus the nucleus's attraction, `-u^2/r`.
- **The unknown is `w`,** and `u = env(r) w(r)`. The envelope `env` is zero at `r = 0` and at `r = Rm`, so `u` is pinned to zero at the nucleus and at the wall whatever `w` is.
- **The potential term is written with the `1/r` cancelled** against the envelope's `r`, so nothing is divided by zero.
- **`Rm` is the wall.** This is the number the lab changes.
- **`h2s` is the lowest state orthogonal to `h1s`.**
- **Exact answers:** energies -1/2 and -1/8; `u = 2 r exp(-r)` and `u = r (2 - r) exp(-r/2) / (2 sqrt 2)`.

---

## 3. Measured results

Produced by the driver in section 9, which changes `Rm` and `cheb(24)` and nothing else.

| Box | Terms | 1s energy | Error | 2s energy | Error | 1s says | 2s says |
|---:|---:|---:|---:|---:|---:|---|---|
| 4 | 24 | -0.483265 | 1.7e-02 | 0.420236 | 5.5e-01 | converged, certified | converged, certified |
| 6 | 24 | -0.499277 | 7.2e-04 | 0.012725 | 1.4e-01 | converged, certified | converged, certified |
| 8 | 24 | -0.499975 | 2.5e-05 | -0.084739 | 4.0e-02 | converged, certified | converged, certified |
| 12 | 24 | -0.500000 | 2.0e-08 | -0.121416 | 3.6e-03 | converged, certified | converged, certified |
| 20 | 24 | -0.500000 | -1.5e-11 | -0.124987 | 1.3e-05 | converged, certified | converged, certified |
| 30 | 24 | -0.500000 | 2.0e-11 | -0.125000 | 3.5e-09 | converged, certified | converged, certified |
| 60 | 24 | -0.500000 | 2.3e-07 | -0.125000 | 1.6e-12 | converged, certified | converged, certified |
| 120 | 24 | -0.498508 | 1.5e-03 | -0.124996 | 4.1e-06 | converged, certified | converged, certified |
| 240 | 24 | -0.441478 | 5.9e-02 | -0.120290 | 4.7e-03 | converged | converged |
| 120 | 56 | -0.500000 | 2.2e-14 | -0.125000 | -1.4e-14 | converged, certified | converged, certified |
| 240 | 56 | -0.500000 | 8.1e-10 | -0.125000 | 3.9e-14 | converged, certified | converged, certified |

What sel prints for the smallest and the largest box ([`handouts/box4_terms24.witness.txt`](handouts/box4_terms24.witness.txt), [`box240_terms24`](handouts/box240_terms24.witness.txt)):

```text
argmin h1s: objective -0.483265 via newton
  converged in 13 iterations, gradient norm 1.43e-10, constraint violation 4.31e-12
  w1 = <function variable w1: Chebyshev degree 23 on [0, 4]>
  note: local search; convexity is not checked, so this may be a local optimum

argmin h2s: objective 0.420236 via newton
  converged in 338 iterations, gradient norm 2.41e-08, constraint violation 5.59e-10
  w2 = <function variable w2: Chebyshev degree 23 on [0, 4]>
  note: local search; convexity is not checked, so this may be a local optimum
```

```text
argmin h1s: objective -0.441478 via newton
  converged in 26 iterations, gradient norm 1.35e-11, constraint violation 1.70e-12
  w1 = <function variable w1: Chebyshev degree 23 on [0, 240]>
  note: local search; convexity is not checked, so this may be a local optimum; the Chebyshev series for 'w1' is not resolved (its trailing coefficients are not small) -- raise disc w1: cheb(...) and quad N
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab03_hydrogen.py lab03_out

The driver takes about a minute. It checks the 22 energies, and that each solve converged, against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `hydrogen.sel`, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** the wall can be moved live. Each pair of solves takes a few seconds.

```text
sel> :load handouts/hydrogen.sel
sel> h1s
sel> h2s
sel> Rm = 6.0
sel> h1s
sel> h2s
```

[`handouts/hydrogen_runs.npz`](handouts/hydrogen_runs.npz) holds what the figures draw: the two energy errors against box size (`err_1s`, `err_2s` against `box`), the exact wavefunctions, and the computed ones in boxes of 6, 12 and 30. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: an atom in a box

Students read the program. Ask where the atom ends. It does not; the program ends it at `Rm = 30`, and `env` forces the wavefunction to zero there.

Run `h1s` and `h2s`: -0.500000 and -0.125000. The textbook values.

Ask whether 30 was a good choice, and how one would know.

### 15 to 35: the wall moves in

Students set `Rm = 6` and run both. The ground state: -0.499277, off by `7e-04`. The excited state: +0.012725.

Stop on the sign.

> A bound state has negative energy. This one is positive, converged and certified. What is holding the electron?

The wall is. Show [`handouts/squeezed.png`](handouts/squeezed.png):

<img src="handouts/squeezed.png" width="560" alt="The first excited state's radial wavefunction in three boxes and the exact one, dashed. The exact curve rises to 0.23 near 0.8 Bohr radii, crosses zero at 2, dips to -0.44 near 5 and decays to zero by about 20. In a box of 30 the computed curve lies on it. In a box of 12 it is close but forced to zero at 12. In a box of 6 it is compressed: a peak of 0.43, a trough of -0.63, and zero at 6">

The true state reaches out to 20 Bohr radii. In a box of 6 it is compressed to a third of that, its curvature goes up, and with it the kinetic energy. Set `Rm = 4`: the excited state is at +0.420236 and the ground state has risen to -0.483265, an ionisation energy of 13.15 eV where hydrogen's is 13.61.

Ask what sel reports for these. Converged, certified, no warning. It solved the problem as stated: a hydrogen atom inside a hard sphere of radius 4. That is a real problem with a real answer. It is not the one that was meant.

### 35 to 50: each state has its own box

Put up the table of section 1. Students find, for each state, the smallest box that gives the energy to `1e-4`.

Ground state: 8. Excited state: 20. At a box of 12 the ground state is right to `2e-08` and the excited state is off by `3.6e-03`.

So is 12 a good box? It depends on what is being computed. The spacing between the two levels, which sets the atom's strongest spectral line, would be 0.378584 where the true value is 0.375: one per cent off, from a calculation whose ground state is right to eight figures.

A sentence for students:

> There is no good box. There is a good box for the quantity you need, and it is set by the most extended state involved.

### 50 to 70: the wall moves out

If a small box is bad, make it huge. Students predict what happens at `Rm = 240`.

Ground state: -0.441478. Worse than the box of 4. Show [`handouts/two_errors.png`](handouts/two_errors.png):

<img src="handouts/two_errors.png" width="560" alt="Energy error on a log axis against box edge on a log axis from 4 to 240, for 24 terms. The ground state's error falls from 0.017 at 4 to below 1e-10 at 20 and 30, then rises again to 2e-7 at 60, 1.5e-3 at 120 and 0.059 at 240. The excited state's error falls from 0.55 at 4 to 3.5e-9 at 30 and below 1e-10 at 60, then rises to 4e-6 at 120 and 4.7e-3 at 240. Each curve is a valley; the excited state's valley lies further right">

Each curve is a valley. Ask why the right-hand side rises. The ground state lives within a few Bohr radii of the nucleus. Twenty-four polynomial terms spread over 240 Bohr radii have almost nothing to spend there. The box did not get worse; the resolution did.

Check it: the driver reran the two largest boxes with 56 terms. At 240 the ground-state error falls from `5.9e-02` to `8.1e-10`.

Now read what sel says at 240 with 24 terms: converged, not certified, "the Chebyshev series for 'w1' is not resolved". At 120, where the ground state is off by `1.5e-03`, it is certified with no warning.

So the two failures are reported differently. The under-resolved end draws a warning, when it is bad enough. The squeezed end never does, because nothing is unresolved: the squeezed atom is computed accurately.

### 70 to 80: choosing a box

Ask the class for a procedure. What they should arrive at:

1. Decide which states the quantity involves.
2. Grow the box until the quantity stops changing.
3. Grow the number of terms with it, and check the quantity again.

The two knobs are not independent. Doubling the box at fixed terms halves the resolution.

### 80 to 90: exit ticket

Students answer on paper:

1. In a box of 6 the excited state has positive energy and the solve is certified. What was solved?
2. Why does the ground state get worse when the box grows from 30 to 240?
3. You need the gap between the two levels to 0.1%. Which rows of the table would you accept?

Expected: hydrogen confined inside a hard sphere of radius 6, correctly. Because the same 24 terms cover eight times the length, and the region near the nucleus is under-resolved. Boxes of 20, 30 and 60 with 24 terms, and either large box with 56: the gap is 0.375 to within `1.3e-05` or better in each.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and both figures.

1. For each state, give the range of boxes in which 24 terms give the energy to `1e-6`.
2. For the box of 4, convert the ground-state energy to eV and compare with 13.61 eV. Say what physical system the number does describe.
3. Explain the shape of each curve in `two_errors.png`, and why the excited state's valley lies to the right.
4. Which wrong rows of the table carry a warning from sel, and which do not? Say why the difference is not an oversight.

**Grading.** For question 1: ground state, 12 to 60; excited state, 30 to 120 (the 120 row's `4.1e-06` is just outside; accept 30 to 60). For question 2: 13.15 eV; a hydrogen atom in a spherical cavity of radius 4 Bohr radii. For question 4: only the 240 row is warned; the small boxes are not, because the confined problem is solved accurately and nothing in the computation is unresolved. A student who calls the positive-energy state a solver error has missed the lab.

---

## 7. Instructor notes

- **Certificates differ between sel versions.** On sel main (`b264961`) every row but the last is certified. On an older checkout (`49f054a`, a branch that predates main) four rows are converged but not certified, with a note that "a feasible point next to this one has objective -0.49999998 against -0.49999998 here". The energies agree to the six places shown. The driver pins energies and convergence, not certificates, so it passes on both. The handouts are main's. In a live session on the older version, `h2s` in the box of 30 prints `converged but NOT certified -- a lower point nearby`; I saw this when testing the lines of section 4.
- **Two errors in the table are negative,** `-1.5e-11` and `-1.4e-14`. A confined state cannot lie below the free one; these are rounding. The driver asserts no energy is below the exact one by more than `1e-8`.
- **The figure floors errors at `1e-10`,** which flattens the bottoms of the valleys.
- **Confined hydrogen** is a studied problem (it models atoms under pressure). I have not compared these energies with published confined-hydrogen values; the claim here is only that the energies rise as the wall closes in and return to the free values as it recedes.
- **The 2s solve in the box of 4 took 338 iterations** against 13 for the 1s. I did not investigate.
- **The envelope is scaled** to be at most 1. sel's gallery notes that the unscaled envelope gives the same energies and a gradient that stalls.
- **The gallery uses 56 terms and a box of 30,** which the last two rows show is ample for both states.

---

## 8. Checklist

- [ ] The driver runs and prints `all 11 pairs of solves match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `hydrogen.sel`, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have predicted the ground-state energy in the box of 240 before it is shown.

---

## 9. The driver

[`lab03_hydrogen.py`](lab03_hydrogen.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/hydrogen.sel`. It writes four files holding what sel printed, and `hydrogen_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
