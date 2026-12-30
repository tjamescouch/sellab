# Inverse problems and imaging, lab 03: zero residual, four answers

## Three numbers do not make a spectrum

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in imaging, graphics, colour science or applied mathematics.
**Prerequisites:** [lab 01](../lab01-xray/README.md). Integrals as weighted sums.
**Tested against:** sel at commit `b264961` (its main branch), which wrote the handouts, and at `49f054a` (a working checkout), with the same pinned numbers on both; sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Lab 01 had 23 readings for 110 unknowns and a leftover inside the noise. This lab takes that to its limit: three numbers for a whole function, and no noise. Every answer fits the data exactly. The leftover is zero and can tell you nothing, and the entire answer beyond those three numbers is supplied by the preference written in the objective. The way to see what was supplied is to ask the answer a question the data never asked.

Students see this with **one program** that turns a colour into a reflectance spectrum, and one line of it that changes: what "simplest" means.

### Four answers that agree on everything they were asked

| Preference | Constraints met to | Spectrum runs from | to | Third number under a spiky light |
|---|---:|---:|---:|---:|
| least total slope, as given | 8e-10 | 0.107 | 0.853 | 0.0406 |
| least total size | 8e-10 | 0.002 | 0.948 | 0.0392 |
| least total bending | 6e-12 | 0.049 | 1.001 | 0.0409 |
| nearest to one half everywhere | 2e-10 | -0.002 | 0.870 | 0.0337 |

All four are converged and certified. Under the light the colour was measured in, all four give `(0.18, 0.11, 0.04)`. At the red end of the spectrum, two of them differ by 0.85 on a scale from 0 to 1.

### Teaching objective in one sentence

Students should leave able to recognise when an answer's detail comes from the objective and not the data, and to probe it with a question outside the data.

---

## 2. The source

Included in [`handouts/upsample.sel`](handouts/upsample.sel). It is `upsample.sel` from sel's gallery, unchanged. There is no data file: the data are the three numbers at its top.

```math
\begin{aligned}
\mathrm{upsample}=\arg\min_{R}\ &\int_0^1 R'(t)^2\,dt \\
\text{s.t.}\quad&\int_0^1\mathrm{cmf}_x(t)\,R(t)\,dt=X_t,\quad\int_0^1\mathrm{cmf}_y(t)\,R(t)\,dt=Y_t,\quad\int_0^1\mathrm{cmf}_z(t)\,R(t)\,dt=Z_t, \\
&R(t)\ge0,\quad R(t)\le1
\end{aligned}
```

```sel
Xt = 0.18
Yt = 0.11
Zt = 0.04

cmf_x(t) = 1.05 * exp(-((t - 0.68) / 0.13)^2) + 0.35 * exp(-((t - 0.16) / 0.08)^2)
cmf_y(t) = 1.00 * exp(-((t - 0.50) / 0.14)^2)
cmf_z(t) = 1.70 * exp(-((t - 0.18) / 0.10)^2)

upsample = @[R: R -> R]
  int[t: 0..1] R'(t)^2
  st int[t: 0..1] cmf_x(t) * R(t) = Xt,
     int[t: 0..1] cmf_y(t) * R(t) = Yt,
     int[t: 0..1] cmf_z(t) * R(t) = Zt,
     R(t) >= 0,
     R(t) <= 1

upsample via newton disc R: cheb(24) quad 40
```

```math
\text{upsample}=\arg\min_{R}\ \int_0^1 R'(t)^2\,dt\quad\text{subject to}\quad
\int_0^1 \bar x(t)\,R(t)\,dt=X,\ \ \int_0^1 \bar y(t)\,R(t)\,dt=Y,\ \ \int_0^1 \bar z(t)\,R(t)\,dt=Z,\qquad 0\le R(t)\le 1
```

Things to know before class:

- **The unknown `R` is a function:** the fraction of light a surface reflects at each wavelength, with wavelength scaled to run from 0 to 1. `@[R: R -> R]` declares it.
- **A colour is three numbers.** Each is the reflectance weighted by one of three bumps (`cmf_x`, `cmf_y`, `cmf_z`) and added up. `Xt`, `Yt`, `Zt` are the colour to be matched.
- **The three `st` lines are equalities,** not a fit. There is no noise in this program and nothing to trade off.
- **`R(t) >= 0` and `R(t) <= 1`** say that a surface cannot reflect less than nothing or more than everything.
- **The objective, `int R'(t)^2`, is a preference.** Many spectra give this colour; this line picks the one with the least total slope.
- **`disc R: cheb(24) quad 40`** says how the function is represented: a polynomial with 24 coefficients, with the bounds enforced at a set of points.

---

## 3. Measured results

Produced by the driver in section 9. The driver changes only the objective line. It recomputes every integral in numpy on 601 points; "lights" multiply the reflectance before the three weightings are applied.

| Preference | Objective line | Spectrum from | to | Says |
|---|---|---:|---:|---|
| least total slope, as given | `int[t: 0..1] R'(t)^2` | 0.107 | 0.853 | converged |
| least total size | `int[t: 0..1] R(t)^2` | 0.002 | 0.948 | converged |
| least total bending | `int[t: 0..1] R''(t)^2` | 0.049 | 1.001 | converged |
| nearest to one half | `int[t: 0..1] (R(t) - 0.5)^2` | -0.002 | 0.870 | converged |

The three numbers each surface would give, by light. The flat light is the one the colour was specified in.

| Preference | Flat | Warm | Cool | Spiky |
|---|---|---|---|---|
| least slope | (0.18, 0.11, 0.04) | (0.2181, 0.1145, 0.0253) | (0.1419, 0.1055, 0.0547) | (0.1806, 0.1102, 0.0406) |
| least size | (0.18, 0.11, 0.04) | (0.2121, 0.1171, 0.0241) | (0.1479, 0.1029, 0.0559) | (0.1819, 0.1091, 0.0392) |
| least bending | (0.18, 0.11, 0.04) | (0.2187, 0.1143, 0.0256) | (0.1413, 0.1057, 0.0544) | (0.1806, 0.1102, 0.0409) |
| nearest one half | (0.18, 0.11, 0.04) | (0.2167, 0.1140, 0.0242) | (0.1433, 0.1060, 0.0558) | (0.1807, 0.1098, 0.0337) |

The largest difference between two of the four spectra at one wavelength is 0.851 (least slope against least size, at the red end, `t = 1`). Under the spiky light the third number ranges from 0.0337 to 0.0409, a spread of 21% of its smallest value. Under the warm light the first number ranges from 0.2121 to 0.2187.

What sel prints for the program as given ([`handouts/slope.witness.txt`](handouts/slope.witness.txt)):

```text
argmin upsample: objective 1.01537 via newton
  converged in 27 iterations, gradient norm 1.46e-09, constraint violation 7.87e-10
  R = <function variable R: Chebyshev degree 23 on [0, 1]>
  note: local search; convexity is not checked, so this may be a local optimum
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab03_color.py lab03_out

The driver takes about a minute. It checks all four results against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `upsample.sel` and its three variants, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** each solve takes about 2 seconds on the machine used here.

```text
sel> :load handouts/upsample.sel
sel> upsample
sel> :panel the spectrum ; wavelength ; reflectance
sel> :add curve R(t) ; t=0..1
sel> :figure
```

[`handouts/color_runs.npz`](handouts/color_runs.npz) holds what the figures draw: the wavelengths `t`, the four spectra (`spectrum_slope`, `spectrum_size`, `spectrum_bend`, `spectrum_half`), the three weightings and the four lights. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 10: read the source

Walk through `upsample.sel`. Students identify the unknown, the data (three numbers), the constraints and the objective. Ask how many numbers it takes to describe a function, and how many they have been given.

### 10 to 25: the answer as given

Run `upsample`, or hand out its answer. Converged; `constraint violation 7.87e-10`. Show the first curve of [`handouts/four_spectra.png`](handouts/four_spectra.png) alone, and the right panel.

Apply the course's test: draw the leftover. There is none. The three integrals are met to nine decimal places.

Ask:

> The fit is exact and the solver certified it. What do you know about this surface at wavelength 0.9?

The curve says 0.85. Let the class say whether they believe it, and why.

### 25 to 45: change what "simplest" means

Students predict: if the objective asked for the least total size in place of the least slope, would the spectrum change, and would the fit get worse?

Show all of `four_spectra.png`:

<img src="handouts/four_spectra.png" width="760" alt="Left: four reflectance curves against wavelength. Least slope and least bending rise smoothly from about 0.1 to 0.85 and 1.0. Least size has a small bump near 0.15, a tall peak of 0.95 near 0.67, and falls to zero at both ends. Nearest one half starts at 0.48, dips to zero near 0.2, peaks at 0.87 near 0.7 and settles at 0.5. Right: the three weighting curves, bumps centred near 0.18, 0.5 and 0.68, with a small secondary bump of the first near 0.16">

Four spectra. Each meets the three constraints to better than `1e-9`; none fits worse. At `t = 0.9` they read 0.85, 0.05, 0.95 and 0.52.

Then the right panel. The three weightings are bumps. Ask where the four spectra agree most closely, and where they are free to differ. At 0.9 the largest of the three weights is 0.06, against a peak of 1.05, and it is falling: almost nothing the data measured looks there.

A sentence for students:

> Where the data do not look, the answer is the objective talking.

### 45 to 65: a question the data never asked

The four surfaces are the same colour. Ask whether there is any way to tell them apart.

Change the light. Show [`handouts/other_lights.png`](handouts/other_lights.png):

<img src="handouts/other_lights.png" width="760" alt="Left: three lights against wavelength: warm, a straight line rising from 0.4 to 1.6; cool, falling from 1.6 to 0.4; spiky, oscillating between 0.2 and 1.8 six times. Right: the product of the third weighting, the spiky light and the reflectance against wavelength for two of the spectra, both confined to wavelengths below 0.4, with the least-slope curve higher than the nearest-one-half curve around 0.2">

Under a warm light, a cool light and a spiky one, the four surfaces give different colours. Put up the second table of section 3. Under the spiky light the third number is 0.0406 for one surface and 0.0337 for another.

These are metamers: surfaces that match under one light and not under another. Ask what a renderer, or a paint shop, has done when it stores three numbers and reconstructs a spectrum. It has chosen a metamer, and its choice shows under every light but the one it matched in.

Compare `least slope` and `least bending`: 0.0406 and 0.0409 under the spiky light, close under all three. Ask whether agreement between two preferences is evidence that the answer is right. It is evidence that both preferences are smooth.

### 65 to 80: the bounds

Two of the four spectra pass a bound: `nearest one half` reaches -0.002 and `least bending` reaches 1.001. (`least size` comes down to 0.002 and stays inside.)

Ask what a reflectance of 1.001 or -0.002 means. Then have students find the line in the source that enforces the bounds, and say where it enforces them. `disc R: cheb(24) quad 40` enforces them at a set of points; between those points the polynomial can stray. The report says `converged` and gives a constraint violation near `1e-10`, which is the violation at those points.

This is the course's claim once more, in the constraints: the report covers the points that were checked.

### 80 to 90: exit ticket

Students answer on paper:

1. An inverse problem's answer fits its data exactly. List two things that could still differ between it and the truth.
2. How would you find out which features of an answer came from the objective?
3. Give an example from your own field of "a light the data never saw".

Expected: anything in the part of the unknown the data do not weigh; and anything between the points at which constraints were enforced. Change the objective, or the penalty's strength, and see what moves; or ask the answer a question outside the data. The third is the student's own.

---

## 6. What students hand back

One page, using the tables in section 3 and both figures.

1. For the program as given, state what is known about the surface from the data alone, without the objective.
2. Using the right panel of `four_spectra.png`, explain why the four spectra differ most at the two ends.
3. Rank the three other lights by how well they tell the four surfaces apart, citing the table. Say what property of a light makes it a good test.
4. A colleague reports "the reconstructed spectrum was validated: its three integrals match the target to nine decimal places". Rewrite the sentence.

**Grading.** For question 1: three weighted averages of the reflectance, and that it lies between 0 and 1. For question 3, the spiky light separates the third number most (0.0337 to 0.0409); a good test light has structure where the weightings overlap the region in which the spectra differ. For question 4, something like "the spectrum is one of many that reproduce the target colour exactly; it was chosen for smoothness and has not been compared with a measured spectrum". A student who treats the nine decimal places as validation has missed the lab.

---

## 7. Instructor notes

- **The values quoted at `t = 0.9`** are computed from `color_runs.npz`, not by the driver.
- **The three other lights are the driver's inventions,** chosen to be simple: two straight lines and a sine. They are not standard illuminants.
- **"A spread of 21%"** is `(0.0409 - 0.0337) / 0.0337`. It is the largest relative spread in the table; most entries differ by a few per cent.
- **The bounds are overshot by 0.001 and 0.002** on a 601-point grid. I did not look for the largest overshoot between grid points, nor change the collocation to see whether it shrinks.
- **The two sel versions agree on every pinned number and differ in the report line:** the working checkout prints `converged in 125 iterations` for the program as given where main prints `converged in 27 iterations`. The handouts are main's.
- **The gallery checks the given answer against a closed form.** This lab does not repeat that check; it asserts only that each answer's three integrals, recomputed in numpy, are the targets to `1e-4`.
- **Wavelength is a scaled coordinate here** and the weightings are stand-ins with the right general shape, as in the gallery example. This is not a colorimetric calculation.

---

## 8. Checklist

- [ ] The driver runs and prints `all 4 results match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `upsample.sel` and its three variants, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] The class has committed to a view of the surface at wavelength 0.9 before the other three spectra are shown.

---

## 9. The driver

[`lab03_color.py`](lab03_color.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/upsample.sel`. It writes each variant's source, one file per solve holding what sel printed, and `color_runs.npz` into the folder it is given, along with a `summary.md` holding the second table of section 3.
