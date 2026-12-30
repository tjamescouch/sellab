# Physics by minimisation, lab 04: the area converged; the film did not

## Different quantities converge at different rates, and one of them may never

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.
**Prerequisites:** [lab 00](../lab00-schrodinger/README.md). Partial derivatives; the idea of mean curvature helps.
**Tested against:** sel at commit `b264961` (its main branch); sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. On an older checkout, `49f054a`, the largest solve does not converge and the driver fails (section 7). Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

A soap film minimises its area, and the surface that does so satisfies an equation: its mean curvature is zero everywhere. The program states the first and never the second. So the second is a free check on the answer, one that needs no reference solution and no finer basis. On a gentle wire frame the check passes: area, height and curvature all settle as the basis grows. On the taller frame that sel's gallery uses, the area settles to five figures and is certified, while the film's slope at the wire grows with every increase in the basis and has not stopped at 24 terms. The integral of a function can converge when the function itself, near one edge, does not.

Students see this with **one program** for a film on a wavy wire, three wire heights and five bases.

### The same frame at three heights

| Wire height | Terms each way | Area | Area still to change | Slope at the wire | Largest mean curvature |
|---:|---:|---:|---:|---:|---:|
| 0.1 | 14 | 1.015000 | 4.2e-12 | 0.695 | 0.0047 |
| 0.1 | 24 | 1.015000 | | 0.695 | 6e-05 |
| 0.2 | 14 | 1.053637 | 2.7e-08 | 1.91 | 0.18 |
| 0.2 | 24 | 1.053637 | | 1.92 | 0.012 |
| 0.4 | 14 | 1.162373 | 3.5e-05 | 8.64 | 2.5 |
| 0.4 | 24 | 1.162338 | | 11.7 | 1.7 |

All six solves are converged and certified. "Area still to change" is the difference from the 24-term area.

### Teaching objective in one sentence

Students should leave able to check an answer against the equation its minimiser must satisfy, to say which quantities a variational method gets right first, and to recognise a quantity that is not converging.

---

## 2. The source

Included in [`handouts/soapfilm.sel`](handouts/soapfilm.sel). It is `soapfilm.sel` from sel's gallery, unchanged.

```math
\begin{aligned}
\mathrm{area}&=\arg\min_{v}\ \int_0^1\!\!\int_0^1\sqrt{1+u_x(x,y)^2+u_y(x,y)^2}\;dx\,dy \\
u(x,y)&=g(x,y)+x(1-x)\,y(1-y)\,v(x,y),\qquad g(x,y)=a\sin(2\pi x)\,(1-y)
\end{aligned}
```

```sel
a = 0.4
g(x, y) = a sin(2 pi x) (1 - y)

area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
area via lbfgs(100) >> newton disc v: cheb(14, 12)
```

```math
\text{area}=\arg\min_{v}\ \int_0^1\!\!\int_0^1\sqrt{1+u_x^2+u_y^2}\;dx\,dy,\qquad u=g+x(1-x)\,y(1-y)\,v,\qquad g=a\sin(2\pi x)\,(1-y)
```

The equation a least-area surface satisfies, which the program does not contain:

```math
H=\frac{(1+u_y^2)\,u_{xx}-2\,u_xu_y\,u_{xy}+(1+u_x^2)\,u_{yy}}{2\,(1+u_x^2+u_y^2)^{3/2}}=0
```

Things to know before class:

- **`u(x, y)` is the film's height** over the unit square. The objective is its area.
- **The frame is `g` on the boundary:** a sine wave of height `a` along the edge `y = 0`, and flat along the other three edges.
- **`x (1 - x) y (1 - y)` vanishes on all four edges,** so `u = g` there whatever `v` is. The boundary condition is built in.
- **`disc v: cheb(14, 12)`** is a polynomial with 14 terms in `x` and 12 in `y`. The driver uses the same number each way.
- **`H` is the mean curvature.** For a film with no pressure across it, `H = 0`. This is the Euler-Lagrange equation of the area.
- **"Slope at the wire"** is the largest size of `u_y` along the wavy edge: how steeply the film leaves the wire.

---

## 3. Measured results

Produced by the driver in section 9, which changes `a` and the basis and nothing else. The driver differentiates each answer exactly, from its polynomial coefficients. Mean curvature is measured on a 201 by 201 grid; "in the middle" means `0.2` to `0.8` each way.

| Wire | Terms | Area | Area differs from 24 terms by | Height differs by | Largest mean curvature | In the middle | Slope at the wire | Says |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 0.1 | 6 | 1.015000 | 5.4e-07 | 0.00013 | 0.24 | 0.014 | 0.682 | converged |
| 0.1 | 10 | 1.015000 | 1.4e-09 | 5e-06 | 0.038 | 0.0016 | 0.694 | converged, certified |
| 0.1 | 14 | 1.015000 | 4.2e-12 | 2.2e-07 | 0.0047 | 0.00014 | 0.695 | converged, certified |
| 0.1 | 18 | 1.015000 | 1.5e-14 | 1.2e-08 | 0.0005 | 9.5e-06 | 0.695 | converged, certified |
| 0.1 | 24 | 1.015000 | | | 6e-05 | 1.7e-07 | 0.695 | converged, certified |
| 0.2 | 6 | 1.053671 | 3.4e-05 | 0.0024 | 0.95 | 0.11 | 1.66 | converged |
| 0.2 | 10 | 1.053638 | 8.5e-07 | 0.00029 | 0.44 | 0.035 | 1.86 | converged, certified |
| 0.2 | 14 | 1.053637 | 2.7e-08 | 4.1e-05 | 0.18 | 0.0091 | 1.91 | converged, certified |
| 0.2 | 18 | 1.053637 | 9.3e-10 | 5.8e-06 | 0.065 | 0.0022 | 1.92 | converged, certified |
| 0.2 | 24 | 1.053637 | | | 0.012 | 0.00027 | 1.92 | converged, certified |
| 0.4 | 6 | 1.163625 | 1.3e-03 | 0.041 | 2.5 | 0.52 | 4.64 | converged |
| 0.4 | 10 | 1.162519 | 1.8e-04 | 0.02 | 2.7 | 0.31 | 6.85 | converged |
| 0.4 | 14 | 1.162373 | 3.5e-05 | 0.0096 | 2.5 | 0.19 | 8.64 | converged, certified |
| 0.4 | 18 | 1.162346 | 7.8e-06 | 0.004 | 2.1 | 0.12 | 10.1 | converged, certified |
| 0.4 | 24 | 1.162338 | | | 1.7 | 0.057 | 11.7 | converged, certified |

What sel prints for wire 0.4 with 14 terms each way ([`handouts/wire0.4_terms14.witness.txt`](handouts/wire0.4_terms14.witness.txt)):

```text
argmin area: objective 1.16237 via lbfgs(100) >> newton
  converged in 5 iterations, gradient norm 9.05e-10
  v = <function variable v: Chebyshev 14x14 on [0, 1] x [0, 1]>
  note: a strict local minimum: the Hessian at the solution is positive definite; global optimality is still not checked
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab04_soapfilm.py lab04_out

The driver takes about a minute. It checks all 15 films against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `soapfilm.sel`, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** the wire height can be changed live; each solve takes a few seconds.

```text
sel> :load handouts/soapfilm.sel
sel> area
sel> a = 0.2
sel> area
```

The live session shows the area and the status. The slope and the curvature come from the driver.

[`handouts/soapfilm_runs.npz`](handouts/soapfilm_runs.npz) holds what the figures draw: for each wire, the slope, the largest curvature, and the area and height differences against the number of terms; the film's height near the wire along `x = 0.75` for each solve; and maps of the film and of its mean curvature on the tall wire. The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a film on a frame

A wire frame dipped in soap solution. Three edges are straight; one is bent into a wave. Students read the program: the unknown, the area, and how the film is held to the frame without a constraint.

Run `area`. Area 1.16242, converged, certified. This is sel's gallery example as it ships, with 14 terms in `x` and 12 in `y`; the tables use 14 each way, where the area is 1.16237.

Ask: how would you know whether 1.16237 is right, and whether the surface is?

### 15 to 30: the equation nobody wrote down

Lab 00's answer was to grow the basis. Offer a second answer. A surface of least area has zero mean curvature at every point. Write `H` on the board. The program never mentions it; it only minimises. So take the answer, differentiate it, and see whether `H` is zero.

Start on a gentle wire, height 0.1. From the table of section 3, with 14 terms: the largest mean curvature anywhere is 0.0047 and in the middle `1.4e-04`. With 24 terms: `6e-05` and `1.7e-07`. The equation is satisfied better and better.

A sentence for students:

> A minimiser satisfies an equation. You did not use the equation to find the answer, so it is an independent check on it.

### 30 to 45: three quantities, three rates

Left panel of [`handouts/two_wires.png`](handouts/two_wires.png):

<img src="handouts/two_wires.png" width="760" alt="Two panels on log axes against terms each way. Left, wire height 0.2: the area's difference from 24 terms falls from 3e-5 to 1e-9; the height's difference falls from 2e-3 to 6e-6; the largest mean curvature falls from 0.95 to 0.012. Right, wire height 0.4: the area's difference falls from 1e-3 to 8e-6; the height's difference from 0.04 to 0.004; the largest mean curvature stays between 1.7 and 2.7">

On the wire of height 0.2, all three fall, at three rates. With 14 terms the area is settled to `2.7e-08`, the height to `4.1e-05`, and the mean curvature is still 0.18 at its worst.

Students explain the order. Lab 00: at a minimum the objective is flat, so an error of size `e` in the function costs an area of order `e` squared. The area is the best-converged number there is. The curvature involves second derivatives, and differentiating amplifies whatever error the function has. So: area first, height second, curvature last.

Which of the three should you trust to tell you the surface is right? The one that converges last.

### 45 to 65: the tall wire

Right panel of the same figure, wire height 0.4. The area falls as before: `3.5e-05` from its 24-term value at 14 terms. The largest mean curvature does not fall: 2.5, 2.7, 2.5, 2.1, 1.7.

Where? Show [`handouts/where.png`](handouts/where.png):

<img src="handouts/where.png" width="760" alt="Three square maps for the wire of height 0.4. Left: the film's height with 14 terms, a blue dip and a red hump along the bottom edge fading to flat by mid-height. Middle: the size of its mean curvature with 14 terms, horizontal bands across the square, brightest along the bottom edge. Right: the same with 24 terms, much darker in the interior, more and finer bands, still bright in a thin line along the bottom edge">

With more terms the interior darkens: in the middle the curvature goes from 0.19 to 0.057. Along the wavy wire it stays bright.

Now the slope at the wire, [`handouts/slope_at_the_wire.png`](handouts/slope_at_the_wire.png):

<img src="handouts/slope_at_the_wire.png" width="560" alt="The film's steepest slope at the wavy wire against terms each way. For wire height 0.1 it is flat at 0.7. For 0.2 it rises from 1.66 to 1.92 and is flat from 14 terms on. For 0.4 it rises steadily from 4.6 at 6 terms to 11.7 at 24 terms without levelling off">

On the two lower wires the slope settles: 0.695, and 1.92. On the tall wire it is 4.64, 6.85, 8.64, 10.1, 11.7. Ask students what number it is converging to. On this evidence, none.

And a close view of the film leaving the wire, [`handouts/at_the_wire.png`](handouts/at_the_wire.png):

<img src="handouts/at_the_wire.png" width="760" alt="The film's height against distance from the wavy wire, out to 0.1, at x = 0.75. Left, wire height 0.2: the curves for 6, 14 and 24 terms nearly coincide, rising smoothly from -0.2 to -0.09. Right, wire height 0.4: all start at -0.4; the 6-term curve rises gently, the 14-term curve more steeply, the 24-term curve more steeply still in the first 0.02, and from 0.03 outward the 14 and 24-term curves coincide">

Away from the wire, 14 and 24 terms agree. In the first two hundredths they do not: each larger basis leaves the wire more steeply.

Ask:

> The 14-term solve is certified and its area is good to five figures. Is it an answer?

For the area, yes. For the shape of the film at the wire, no, and no basis in this table is. The certificate says the search within the basis succeeded. It has no view on whether polynomials can represent what this film does at its edge.

### 65 to 80: what to report

Students write, for the tall wire, what they would be willing to state. A good answer:

- the area is 1.16234, with the last digit uncertain, on the evidence that it moved by `7.8e-06` from 18 to 24 terms;
- the film's height more than 0.03 from the wire agrees between 14 and 24 terms, on the one line `at_the_wire.png` shows; nearer the wire the height still moves, by up to 0.004 between 18 and 24 terms;
- the slope at the wire is at least 11.7 and not determined.

Then ask what made the difference between 0.2 and 0.4. The class can only say what was measured: on the lower wires the slope settles and on the tall one it grows. One reading is that the true film on the tall wire leaves it vertically, which a height written as a polynomial cannot do. That is a hypothesis; section 7 says what I do and do not know.

### 80 to 90: exit ticket

Students answer on paper:

1. Why is the mean curvature a check on the answer when the program never mentions it?
2. On the wire of height 0.2 with 14 terms, the area is settled to `2.7e-08` and the curvature is 0.18. Why so different?
3. On the wire of height 0.4, which reported quantities would you use, and which not?

Expected: because any minimiser of the area must satisfy it, and it was not used to find the answer. Because the area is second-order in the error and the curvature is a second derivative of it. The area, and the height away from the wire; not the slope or anything else at the wire.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and the four figures.

1. For the wire of height 0.2, state how many terms are needed for the area to settle to `1e-6`, the height to `1e-4`, and the largest mean curvature to 0.1.
2. For the wire of height 0.4, tabulate the slope at the wire against the number of terms and say whether it is converging.
3. From `where.png`, say where the film satisfies its equation worst, and what changed between 14 and 24 terms.
4. sel's gallery ships this example with a wire of height 0.4 and 14 by 12 terms. Write two sentences that could accompany it, saying what the answer is good for.

**Grading.** For question 1: 10 terms, 14 terms, and 18 terms. For question 2: 4.64, 6.85, 8.64, 10.1, 11.7; successive differences 2.2, 1.8, 1.5, 1.6 over steps of 4, 4, 4 and 6 terms, slowing but not settled. Accept "not on this evidence". For question 3: along the wavy wire; the interior improved by a factor of about three and the wire did not. A student who cites the certificate as evidence for the film's shape at the wire has missed the lab.

---

## 7. Instructor notes

- **Why the tall wire behaves differently is not established here.** The measurements are: slope settling at 0.695 and 1.92 on the lower wires, and growing through 11.7 on the tall one; the largest height differences between bases at 0.005 to 0.01 from the wavy wire. They are consistent with a least-area film that meets the tall wire vertically, so that its slope there is unbounded. There is classical theory about when the least-area graph over a domain has bounded slope at the boundary, and a flat edge carrying curved data is the delicate case; I have not worked through it for this frame and I have not found the wire height at which the behaviour changes. Present it as an open question.
- **It is not the integration rule.** I reran the tall wire with 40 and 80 quadrature points at 14 terms and with 80 at 24: the areas agree to `1e-08` and the heights to `1e-05`. That check is not in the driver.
- **The driver's derivatives are exact** for the polynomial sel returned. It asserts that its polynomial equals sel's at every grid point to `1e-10`, that its own 80-point integral of the area equals sel's objective to `1e-6`, and that its mean curvature agrees with finite differences of the heights to 0.1 at 14 terms. It also asserts the curvature formula gives less than `1e-4` on Scherk's surface, which is minimal.
- **On the older checkout (`49f054a`) the driver fails.** The 24-term solve on the tall wire is reported NOT converged there, and its film differs enough to move three pinned values. On sel main it converges in 8 iterations. The handouts and every number here are main's.
- **The bands in the curvature maps** run across the square and their number grows with the basis. That is how the residual of a polynomial approximation usually looks; I have not analysed it further.
- **"Area differs from 24 terms"** uses the 24-term area as the reference. On the tall wire that reference is itself still moving, by something under `7.8e-06`.
- **sel's gallery checks this example** against a finite-difference minimisation on a 48 by 48 grid and reports agreement in area to `1e-4`, with the pointwise gap concentrated in the grid strip next to the wavy edge. That is the same place.

---

## 8. Checklist

- [ ] The driver runs and prints `all 15 films match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `soapfilm.sel`, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have said how they would check the surface before the mean curvature is introduced.

---

## 9. The driver

[`lab04_soapfilm.py`](lab04_soapfilm.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/soapfilm.sel`. It writes four files holding what sel printed, and `soapfilm_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
