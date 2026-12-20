# aufbau

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/aufbau/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/aufbau/aufbau.png" width="440"> |

*solved `c1s`; the program's own `picture` definition drew it*  
*argmin c1s: objective -0.5 via eigen, converged, violation 1.6e-15*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin c4f: objective -0.0312498 via newton, converged, violation 3.4e-13

<img src="view-0.png" width="640">

```sel
:spectrum c1s
```

the lowest 12 of 72 levels: -0.5, then -0.125 (gap 0.375)

<img src="view-1.png" width="640">

```sel
:spectrum c2p
```

the lowest 12 of 72 levels: -0.125, then -0.0555556 (gap 0.0694)

<img src="view-2.png" width="640">

```math
E_{nl} = min_u int ( u'^2/2 + l(l+1) u^2 / (2 r^2) - Z(r) u^2 / r ) dr,
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The shells of hydrogen, and why 4s fills before 3d.
--
-- Each orbital nl is a selection over the radial function u = r R(r):
-- minimise the radial energy at angular momentum l, orthogonal to the
-- same-l states below.  For the bare Coulomb potential every l at the
-- same n lands on E = -1/(2 n^2) -- the famous accidental degeneracy.
-- Screen the nucleus (scr below: charge Zc seen up close, 1 from far
-- away) and the shells split by penetration: s dives, d barely moves,
-- and 4s drops BELOW 3d -- the aufbau inversion that shapes the
-- periodic table's fourth row.
--
-- math: E_{nl} = min_u int ( u'^2/2 + l(l+1) u^2 / (2 r^2) - Z(r) u^2 / r ) dr,
--       int u^2 = 1,  u perp same-l states below;  Coulomb: E = -1/(2n^2)
--
-- The envelope r^(l+1) (Rm - r) carries the exact r^(l+1) origin
-- behaviour and pins the far wall; each is divided by its own maximum
-- so it stays O(1) (an O(Rm^2) envelope strands the gradient at 1e-5
-- and the witness rightly refuses to certify).
--
-- Every rung is quadratic with a unit norm and orthogonality to the
-- states below -- exactly a generalized eigenproblem -- so each is
-- solved via eigen: the global discrete optimum, no starting sketch.
-- Except where the eigen witness refuses to certify: the r^3 and r^4
-- envelopes of c3d, c4f and z3d leave the norm form with numerically
-- null directions, which eigen must drop (the caveat names them).
-- On z3d the drop restricts the subspace enough to raise the energy
-- by 2e-4, so those three rungs stay on newton -- the caveat is the
-- boundary of trust, and run.py pins the z3d gap as a check.
Rm = 60.0
Zc = 8.0
sc = 1.0
scr(r) = 1.0 + (Zc - 1.0) * exp(-r / sc)

n0 = Rm^2.0 / 4.0
n1 = (2.0 * Rm / 3.0)^2.0 * (Rm / 3.0)
n2 = (3.0 * Rm / 4.0)^3.0 * (Rm / 4.0)
n3 = (4.0 * Rm / 5.0)^4.0 * (Rm / 5.0)
e0(r) = r * (Rm - r) / n0
e1(r) = r^2.0 * (Rm - r) / n1
e2(r) = r^3.0 * (Rm - r) / n2
e3(r) = r^4.0 * (Rm - r) / n3
r0(w) = \r. e0(r) * w(r)
r1(w) = \r. e1(r) * w(r)
r2(w) = \r. e2(r) * w(r)
r3(w) = \r. e3(r) * w(r)
d0(w) = \r. '[r] r0(w)(r)
d1(w) = \r. '[r] r1(w)(r)
d2(w) = \r. '[r] r2(w)(r)
d3(w) = \r. '[r] r3(w)(r)

-- u^2 / r^2 and u^2 / r with the envelope already squared: no 1/r anywhere
q0(r) = (Rm - r)^2.0 / n0^2.0
q1(r) = r^2.0 * (Rm - r)^2.0 / n1^2.0
q2(r) = r^4.0 * (Rm - r)^2.0 / n2^2.0
q3(r) = r^6.0 * (Rm - r)^2.0 / n3^2.0

-- the only starts left: the three iterative rungs below want a sketch
-- of where to begin; an eigensolve needs none
g3d(r) = exp(-r / 3.0)
g4f(r) = exp(-r / 4.0)
y3d(r) = exp(-0.7 * r)

-- ----------------------------------------------------- bare Coulomb
c1s = @[u1: R -> R] int[r: 0.0..Rm] (0.5 * d0(u1)(r)^2 - r * q0(r) * u1(r)^2)
  st int[r: 0.0..Rm] r0(u1)(r)^2 = 1
c1s via eigen disc u1: cheb(72) quad 130

c2s = @[u2: R -> R] int[r: 0.0..Rm] (0.5 * d0(u2)(r)^2 - r * q0(r) * u2(r)^2)
  st int[r: 0.0..Rm] r0(u2)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u2)(r) * r0(u1)(r) = 0
c2s via eigen disc u2: cheb(72) quad 130

c3s = @[u3: R -> R] int[r: 0.0..Rm] (0.5 * d0(u3)(r)^2 - r * q0(r) * u3(r)^2)
  st int[r: 0.0..Rm] r0(u3)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u3)(r) * r0(u1)(r) = 0,
     int[r: 0.0..Rm] r0(u3)(r) * r0(u2)(r) = 0
c3s via eigen disc u3: cheb(72) quad 130

c4s = @[u4: R -> R] int[r: 0.0..Rm] (0.5 * d0(u4)(r)^2 - r * q0(r) * u4(r)^2)
  st int[r: 0.0..Rm] r0(u4)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u1)(r) = 0,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u2)(r) = 0,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u3)(r) = 0
c4s via eigen disc u4: cheb(72) quad 130

c2p = @[p2: R -> R] int[r: 0.0..Rm] (0.5 * d1(p2)(r)^2 + q1(r) * p2(r)^2 - r * q1(r) * p2(r)^2)
  st int[r: 0.0..Rm] r1(p2)(r)^2 = 1
c2p via eigen disc p2: cheb(72) quad 130

c3p = @[p3: R -> R] int[r: 0.0..Rm] (0.5 * d1(p3)(r)^2 + q1(r) * p3(r)^2 - r * q1(r) * p3(r)^2)
  st int[r: 0.0..Rm] r1(p3)(r)^2 = 1,
     int[r: 0.0..Rm] r1(p3)(r) * r1(p2)(r) = 0
c3p via eigen disc p3: cheb(72) quad 130

c3d = @[dd3: R -> R] int[r: 0.0..Rm] (0.5 * d2(dd3)(r)^2 + 3.0 * q2(r) * dd3(r)^2 - r * q2(r) * dd3(r)^2)
  st int[r: 0.0..Rm] r2(dd3)(r)^2 = 1
c3d via newton disc dd3: cheb(72) quad 130 start dd3: g3d

c4f = @[f4: R -> R] int[r: 0.0..Rm] (0.5 * d3(f4)(r)^2 + 6.0 * q3(r) * f4(r)^2 - r * q3(r) * f4(r)^2)
  st int[r: 0.0..Rm] r3(f4)(r)^2 = 1
c4f via newton disc f4: cheb(72) quad 130 start f4: g4f

-- --------------------------------------------- the screened nucleus
z1s = @[v1: R -> R] int[r: 0.0..Rm] (0.5 * d0(v1)(r)^2 - scr(r) * r * q0(r) * v1(r)^2)
  st int[r: 0.0..Rm] r0(v1)(r)^2 = 1
z1s via eigen disc v1: cheb(88) quad 150

z2s = @[v2: R -> R] int[r: 0.0..Rm] (0.5 * d0(v2)(r)^2 - scr(r) * r * q0(r) * v2(r)^2)
  st int[r: 0.0..Rm] r0(v2)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v2)(r) * r0(v1)(r) = 0
z2s via eigen disc v2: cheb(88) quad 150

z3s = @[v3: R -> R] int[r: 0.0..Rm] (0.5 * d0(v3)(r)^2 - scr(r) * r * q0(r) * v3(r)^2)
  st int[r: 0.0..Rm] r0(v3)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v3)(r) * r0(v1)(r) = 0,
     int[r: 0.0..Rm] r0(v3)(r) * r0(v2)(r) = 0
z3s via eigen disc v3: cheb(88) quad 150

z4s = @[v4: R -> R] int[r: 0.0..Rm] (0.5 * d0(v4)(r)^2 - scr(r) * r * q0(r) * v4(r)^2)
  st int[r: 0.0..Rm] r0(v4)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v1)(r) = 0,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v2)(r) = 0,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v3)(r) = 0
z4s via eigen disc v4: cheb(88) quad 150

z2p = @[w2: R -> R] int[r: 0.0..Rm] (0.5 * d1(w2)(r)^2 + q1(r) * w2(r)^2 - scr(r) * r * q1(r) * w2(r)^2)
  st int[r: 0.0..Rm] r1(w2)(r)^2 = 1
z2p via eigen disc w2: cheb(88) quad 150

z3p = @[w3: R -> R] int[r: 0.0..Rm] (0.5 * d1(w3)(r)^2 + q1(r) * w3(r)^2 - scr(r) * r * q1(r) * w3(r)^2)
  st int[r: 0.0..Rm] r1(w3)(r)^2 = 1,
     int[r: 0.0..Rm] r1(w3)(r) * r1(w2)(r) = 0
z3p via eigen disc w3: cheb(88) quad 150

z3d = @[x3: R -> R] int[r: 0.0..Rm] (0.5 * d2(x3)(r)^2 + 3.0 * q2(r) * x3(r)^2 - scr(r) * r * q2(r) * x3(r)^2)
  st int[r: 0.0..Rm] r2(x3)(r)^2 = 1
z3d via newton disc x3: cheb(88) quad 150 start x3: y3d

-- the picture: the 1s radial probability density u(r)^2, not the
-- envelope-divided helper
-- xaxis: r  (Bohr radii)
picture[i: 0..240] = (e0(ri) * u1(ri))^2
  where ri = Rm * i / 240
picture_x[i: 0..240] = Rm * i / 240

-- plotting code follows
:dark
c3s
c3d
c4f
:panel radial density, bare nucleus ; r (Bohr radii) ; probability ; xlim=0..30
:add curve r0(u1)(r)^2 ; r=0..30 ; as 1s
:add curve r0(u2)(r)^2 ; r=0..30 ; as 2s
:add curve r0(u3)(r)^2 ; r=0..30 ; as 3s
:add curve r2(dd3)(r)^2 ; r=0..30 ; as 3d
dz(x, z) = (r2(dd3)(q) / q * (3 (z / q)^2 - 1))^2 where q = sqrt(x^2 + z^2) + 0.01
fz(x, z) = (r3(f4)(q) / q * (5 (z / q)^3 - 3 z / q))^2 where q = sqrt(x^2 + z^2) + 0.01
:panel 3d (m = 0) ; x (Bohr radii) ; z
:add image dz(x, z) ; x=-26..26, z=-26..26, n=241
:panel 4f (m = 0) ; x (Bohr radii) ; z
:add image fz(x, z) ; x=-26..26, z=-26..26, n=241
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=aufbau)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`c1s.u1`** -- c1s.u1  [solve c1s]: 601 points

<img src="artifact-0-c1s.u1.png" width="560">

**`c2s.u2`** -- c2s.u2  [solve c2s]: 601 points

<img src="artifact-1-c2s.u2.png" width="560">

**`c3s.u3`** -- c3s.u3  [solve c3s]: 601 points

<img src="artifact-2-c3s.u3.png" width="560">

**`c3d.dd3`** -- c3d.dd3  [solve c3d]: 601 points

<img src="artifact-3-c3d.dd3.png" width="560">

**`c4f.f4`** -- c4f.f4  [solve c4f]: 601 points

<img src="artifact-4-c4f.f4.png" width="560">

**`c2p.p2`** -- c2p.p2  [solve c2p]: 601 points

<img src="artifact-5-c2p.p2.png" width="560">

