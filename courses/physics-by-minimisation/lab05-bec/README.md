# Physics by minimisation, lab 05: a lower energy from a smaller box

## Lower is better only when the problem stayed the same

**Length:** 90 minutes.
**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.
**Prerequisites:** [lab 00](../lab00-schrodinger/README.md) and [lab 03](../lab03-hydrogen/README.md). The idea of a condensate helps; the session explains what it needs.
**Tested against:** sel at commit `b264961` (its main branch); sellab 0.3.1 for the figures; Python 3.11.9, numpy 2.4.6. Every number in this lab was produced by the driver in section 9 on 2026-12-24.

---

## 1. The claim

Labs 00 and 02 gave a rule: a variational answer approaches from above, so of two answers the lower is the better. Lab 03's box obeyed it, because its wall pinned the wavefunction to zero, and squeezing can only cost energy. This lab's box has no such wall. The program integrates over a square and says nothing at its edge. Shrink the square and the energy goes down, because the part of the cloud that sat high up the sides of the trap is no longer counted. Every solve is certified. The lowest energy belongs to the worst answer. The rule holds only among answers to one problem, and changing the domain changed the problem.

Students see this with **one program** for a trapped condensate and four sizes of box.

### One cloud in four boxes

| Box half-width | Energy | Density at the wall, as a share of the peak | Virial balance | What sel says |
|---:|---:|---:|---:|---|
| 2.5 | 3.4541 | 0.52 | 0.053 | converged, certified |
| 3.5 | 3.5355 | 0.092 | -0.046 | converged, certified |
| 4.5 | 3.5642 | 0.00041 | -0.00076 | converged, certified |
| 6 | 3.5655 | 3.1e-07 | -0.0016 | converged, certified |

With a finer basis in the largest box the energy is 3.5644. The virial balance is zero for the true cloud.

### Teaching objective in one sentence

Students should leave able to say when two variational energies may be compared, to check a truncated domain by looking at its edge, and to use an identity the true answer satisfies as a test.

---

## 2. The source

Included in [`handouts/bec.sel`](handouts/bec.sel). It is `bec.sel` from sel's gallery with four changes: the rotation `omega` is set to zero, the start is a plain Gaussian, the basis is 16 terms each way where the gallery uses 34, and the box half-width is one number, `L`. The strategy is `lbfgs >> newton`.

```math
\begin{aligned}
\mathrm{bec}=\arg\min_{u,\,v}\ &\int_{-L}^{L}\!\int_{-L}^{L}\Big(\tfrac12\big(u_x^2+u_y^2+v_x^2+v_y^2\big)+\tfrac12(x^2+y^2)(u^2+v^2)+\tfrac12\,g\,(u^2+v^2)^2 \\
&\qquad\qquad-\omega\big(u\,(x\,v_y-y\,v_x)-v\,(x\,u_y-y\,u_x)\big)\Big)\,dx\,dy \\
\text{s.t.}\quad&\int_{-L}^{L}\!\int_{-L}^{L}(u^2+v^2)\,dx\,dy=1
\end{aligned}
```

```sel
omega = 0.0
g = 80.0
L = 6.0

bec = @[u: (R, R) -> R, v: (R, R) -> R]
  int[x: -L..L, y: -L..L] (
    0.5 * (dx(u)(x, y)^2 + dy(u)(x, y)^2 + dx(v)(x, y)^2 + dy(v)(x, y)^2)
    + 0.5 * (x^2 + y^2) * (u(x, y)^2 + v(x, y)^2)
    + 0.5 * g * (u(x, y)^2 + v(x, y)^2)^2
    - omega * (u(x, y) * (x * dy(v)(x, y) - y * dx(v)(x, y))
               - v(x, y) * (x * dy(u)(x, y) - y * dx(u)(x, y)))
  )
  st int[x: -L..L, y: -L..L] (u(x, y)^2 + v(x, y)^2) = 1

su(x, y) = exp(-(x^2 + y^2) / 4)
sv(x, y) = 0 x

bec via lbfgs >> newton disc u: cheb(16, 16), v: cheb(16, 16) quad 30
  start u: su, v: sv
```

```math
\text{bec}=\arg\min_{\psi=u+iv}\ \int_{-L}^{L}\!\!\int_{-L}^{L}\Big(\tfrac12|\nabla\psi|^2+\tfrac12(x^2+y^2)\,|\psi|^2+\tfrac{g}{2}|\psi|^4-\Omega\,\mathrm{Re}\,\psi^{*}L_z\psi\Big)\,dx\,dy\quad\text{subject to}\quad\int\!\!\int|\psi|^2=1
```

Things to know before class:

- **A cloud of cold atoms** all in one quantum state, described by a wavefunction with real part `u` and imaginary part `v`. `u^2 + v^2` is the density.
- **Three energies.** Kinetic, `0.5 |grad psi|^2`. The trap, a bowl: `0.5 (x^2 + y^2)` times the density. Repulsion between atoms: `0.5 g` times the density squared, with `g = 80`.
- **The `omega` term** is rotation. It is zero in this lab, and then `v` stays zero. It is kept so the program is recognisably the gallery's.
- **The constraint** fixes the number of atoms.
- **`L` is the half-width of the square** the integrals cover. Nothing forces the wavefunction to vanish at the edge; compare lab 03, where an envelope did.
- **How big is the cloud?** Neglect the kinetic energy and it is a disc of radius `(4 g / pi)^(1/4) = 3.18`, with a soft edge beyond.

---

## 3. Measured results

Produced by the driver in section 9, which changes `L` and nothing else, and recomputes the three parts of each energy itself.

| Box half-width | Energy | Kinetic | Trap | Repulsion | Wall density / peak | Virial balance | Says |
|---:|---:|---:|---:|---:|---:|---:|---|
| 2.5 | 3.4541 | 0.0299 | 1.6349 | 1.7893 | 0.52 | 0.053 | converged, certified |
| 3.5 | 3.5355 | 0.1297 | 1.8498 | 1.5561 | 0.092 | -0.046 | converged, certified |
| 4.5 | 3.5642 | 0.1710 | 1.7834 | 1.6097 | 0.00041 | -0.00076 | converged, certified |
| 6 | 3.5655 | 0.1702 | 1.7855 | 1.6098 | 3.1e-07 | -0.0016 | converged, certified |

The virial balance is `(kinetic - trap + repulsion) / energy`.

**The largest box with a finer basis** (20 terms each way, 36 quadrature points): energy 3.5644, wall density over peak `2.1e-09`, virial balance `-8.3e-05`, converged, certified.

What sel prints for the smallest box ([`handouts/box2.5.witness.txt`](handouts/box2.5.witness.txt)):

```text
argmin bec: objective 3.45414 via lbfgs >> newton
  converged in 3 iterations, gradient norm 1.76e-12, constraint violation 8.33e-13
  u = <function variable u: Chebyshev 16x16 on [-2.5, 2.5] x [-2.5, 2.5]>
  v = <function variable v: Chebyshev 16x16 on [-2.5, 2.5] x [-2.5, 2.5]>
  note: local search; convexity is not checked, so this may be a local optimum
```

---

## 4. Setup

**Instructor machine**

    pip install sellab
    python3 lab05_bec.py lab05_out

The driver takes about 3 minutes and about 4.5 GB of memory at its peak. It checks all five solves against pinned values. If it fails, update this document before teaching.

**Students** need only the handouts: `bec.sel`, the four `*.witness.txt` files, and the figures in [`handouts/`](handouts/).

**Laptop variant (`sellab`):** each solve takes about 20 seconds.

```text
sel> :load handouts/bec.sel
sel> bec
sel> L = 2.5
sel> bec
```

The live session shows the energy and the status. The wall density and the virial balance come from the driver.

[`handouts/bec_runs.npz`](handouts/bec_runs.npz) holds what the figures draw: the density over each box on a 121 by 121 grid (`density_<L>`), and along the line through the centre (`cut_<L>` against `x_<L>`). The figures read only this file.

---

## 5. The 90 minutes

### 0 to 15: a cloud in a bowl

Students read the program and name the three energies. Ask what each one wants: the trap wants the cloud small and central, the repulsion wants it spread out, the kinetic term wants it smooth. The cloud is the compromise.

Run `bec`. Energy 3.5655, converged, certified.

Ask how big the cloud is. Neglecting kinetic energy, a disc of radius 3.18. The box is 6 either way.

### 15 to 30: a smaller box

The box looks wasteful. Students set `L = 2.5` and predict the energy: up or down? Have them commit. Lab 03 says up.

Run it. 3.4541, converged, certified. Lower.

> The rule from lab 00 is that a lower variational energy is a better answer. Is 3.4541 a better answer than 3.5655?

Put up the table of section 1. Energies 3.4541, 3.5355, 3.5642, 3.5655: rising as the box grows.

### 30 to 45: what the box did

Show [`handouts/through_the_middle.png`](handouts/through_the_middle.png):

<img src="handouts/through_the_middle.png" width="560" alt="Density along a line through the cloud's centre. In the boxes of half-width 4.5 and 6 the curves coincide: a dome 0.063 high falling to zero near x = 4. In the box of 3.5 the curve follows them and then stops at the wall at a density of 0.006, levelling off there. In the box of 2.5 the dome is slightly taller, 0.064, and stops at the wall at a density of 0.034, more than half the peak">

In the box of 2.5 the cloud does not end. It is cut off at more than half its peak density. The atoms that should be further out have been packed into the box, and the integral stops at the wall.

Now the parts, from the table of section 3. Going from the box of 6 to 2.5: the trap energy falls from 1.7855 to 1.6349, because nothing sits high up the bowl any more. Kinetic falls from 0.1702 to 0.0299: the cloud's soft edge, where the wavefunction bends, is gone. Repulsion rises from 1.6098 to 1.7893: the atoms are more crowded. The net is down.

Ask why lab 03 went the other way. There the wavefunction was forced to zero at the wall, so the atom had to curl up inside it, and that costs kinetic energy. Here nothing is forced. The wavefunction arrives at the wall with whatever value suits it.

A sentence for students:

> "Lower is better" compares answers to the same question. A different box is a different question.

### 45 to 60: a check at the edge

How would one know, without the larger boxes? Look at the wall. [`handouts/four_boxes.png`](handouts/four_boxes.png) shows the density in each box, each drawn to its own edges:

<img src="handouts/four_boxes.png" width="640" alt="Four square maps of the cloud's density, each filling its own box. Half-width 2.5: bright almost everywhere, grey at the edges and corners. 3.5: a bright disc reaching nearly to the edges. 4.5: a disc with a dark margin. 6: a smaller disc in a wide dark surround">

The wall-to-peak column of the table: 0.52, 0.092, 0.00041, `3.1e-07`. Students propose a threshold. sel's gallery asks for below `1e-3` for this example, and its notes say why: an earlier version used a box of 3.5, which cut the cloud and, with rotation on, squeezed its vortices into a square.

The check costs nothing and needs no second solve.

### 60 to 80: a check from physics

A second check, in the spirit of lab 04. Stretch the true cloud by a factor: kinetic and repulsion energies scale one way, the trap energy the other. At the minimum, a small stretch changes nothing, and that gives, in two dimensions:

    kinetic - trap + repulsion = 0

Have students verify the scaling: under `psi(x) -> s psi(s x)`, kinetic and repulsion pick up `s^2` and the trap `1/s^2`.

The last column of the table is this sum over the energy. Box of 2.5: 0.053. Box of 3.5: -0.046. Box of 4.5: -0.00076.

Then the box of 6: -0.0016. Twice as bad as 4.5, though its wall density is a thousand times smaller. Ask why. Lab 03: the same 16 terms are spread over a larger box. The energy says the same: 3.5655 in the box of 6, against 3.5644 with 20 terms. The box of 4.5 gave 3.5642.

So in this table the best row with 16 terms is the box of 4.5, and the virial balance found it. The energy alone could not: it rises all the way down the column, for two different reasons.

### 80 to 90: exit ticket

Students answer on paper:

1. The box of 2.5 gives the lowest energy and is certified. Why is it not the best answer?
2. Why did shrinking the box raise the energy in lab 03 and lower it here?
3. Give two checks that would have caught the box of 3.5 without solving in a larger box.

Expected: because it is the minimum of a different integral, one that leaves out the part of the plane where the cloud's edge should be. Because lab 03's wavefunction was pinned to zero at the wall and this one is free there. The wall density, 9% of the peak; and the virial balance, 4.6% from zero.

---

## 6. What students hand back

One page, using the tables in sections 1 and 3 and both figures.

1. For each box, say whether the energy is trustworthy, citing the wall density.
2. Explain, using the three parts of the energy, why the box of 2.5 has the lowest total.
3. Derive the virial balance from the scaling argument. Evaluate it for the box of 4.5 from the table and confirm the last column.
4. The box of 6 has the cleanest wall and a worse virial balance than the box of 4.5. Explain, and say what you would change.

**Grading.** For question 1: 2.5 and 3.5 are not; 4.5 and 6 pass the wall check. For question 3: `0.1710 - 1.7834 + 1.6097 = -0.0027`, over 3.5642 gives -0.00076. For question 4: resolution, as in lab 03; more terms, and the finer solve confirms it (3.5644, balance `-8.3e-05`). A student who ranks the four answers by energy has missed the lab.

---

## 7. Instructor notes

- **This is the gallery example with rotation off.** With rotation on, the gallery's program takes about three minutes with 34 terms each way and needs a prepared start to place its vortices. I did not run it for this lab. The gallery's notes record the squeezed-vortex artefact in a box of 3.5; I have not reproduced that.
- **`lbfgs >> newton`.** The gallery's `lbfgs >> lbfgs >> lbfgs` did not converge on this non-rotating problem in the three boxes I tried; adding a Newton stage did. With 24 terms the same strategy took over five minutes, which is why the finer check uses 20.
- **Memory.** The driver's five solves peaked at 4.5 GB in one process. A single solve at 16 terms used about 1.6 GB.
- **The driver's own energy** (80-point Gauss-Legendre, derivatives from the polynomial coefficients) is asserted to match sel's objective to `1e-5`, and its norm to `1e-6`.
- **The virial identity** is for the unbounded plane and this trap. It is exact for the true minimiser; I derived it by the scaling argument in the session and have not checked it against a reference.
- **The radius 3.18** is the Thomas-Fermi estimate. The figure shows the density reaching zero nearer 4; the soft edge is the kinetic term's doing.
- **The energies 3.5642 (box 4.5, 16 terms) and 3.5644 (box 6, 20 terms)** are close and not in variational order, since they are different boxes. I would quote the energy as 3.564.
- **I ran this driver on sel main only.** The older checkout used for comparison in earlier labs was not tried here.

---

## 8. Checklist

- [ ] The driver runs and prints `all 4 boxes and the finer basis match the pinned values`.
- [ ] Lab figures replay cleanly: `python courses/replay.py --check`.
- [ ] Handouts printed or shared: `bec.sel`, the four `*.witness.txt` files, and the figures in `handouts/`.
- [ ] Students have committed to "up" or "down" before the box of 2.5 is run.

---

## 9. The driver

[`lab05_bec.py`](lab05_bec.py). It needs only sel (which comes with sellab) and numpy, and reads `handouts/bec.sel`. It writes four files holding what sel printed, and `bec_runs.npz`, into the folder it is given, along with a `summary.md` holding the table of section 3.
