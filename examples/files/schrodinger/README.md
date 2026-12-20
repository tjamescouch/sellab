# schrodinger

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/schrodinger/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schrodinger/schrodinger.png" width="440"> |

*default chose `h0` -- 'u0' is the only drawable value in the witness*  
*argmin h0: objective 0.5 via newton, converged, violation 5.6e-15*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin w1: objective 0.948253 via newton, converged, violation 2.7e-13

<img src="view-0.png" width="640">

```math
\min_{u_0}\ \int_{-6}^{6}\Big(\tfrac12\,u_0'(x)^2 + \tfrac12 x^2\,u_0(x)^2\Big)\,dx\quad\text{s.t.}\quad \int_{-6}^{6} u_0^2 = 1
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The time-independent Schrodinger equation, solved as what it is: a
-- selection. The ground state minimises the energy <psi| H |psi> over
-- normalised wavefunctions,
--
--     E[psi] = int ( 0.5 psi'(x)^2 + V(x) psi(x)^2 )   st   int psi^2 = 1,
--
-- and each excited state minimises the same energy orthogonally to the
-- states below it -- deflation is just one more constraint. The witness
-- objective IS the energy eigenvalue.
--
-- Two potentials: the harmonic oscillator (exact: E_n = n + 1/2, Hermite-
-- Gaussian states) and a double well, whose lowest pair splits only by
-- tunnelling through the barrier.

-- math: \min_{u_0}\ \int_{-6}^{6}\Big(\tfrac12\,u_0'(x)^2 + \tfrac12 x^2\,u_0(x)^2\Big)\,dx\quad\text{s.t.}\quad \int_{-6}^{6} u_0^2 = 1

Vh(x) = 0.5 x^2
Vw(x) = (x^2 - 4)^2 / 8
dpsi(u) = \x. '[x] u(x)

-- the zero function is a symmetric saddle of every problem below (the
-- energy and all constraints have zero gradient there), so each solve
-- starts from a crude sketch of its state, projected onto the basis
gs(x)   = exp(-x^2 / 2)
sx(x)   = x gs(x)
sxx(x)  = (2 x^2 - 1) gs(x)
sw0(x)  = gs(x - 2) + gs(x + 2)
sw1(x)  = gs(x - 2) - gs(x + 2)

-- the harmonic oscillator: ground state and two excited states
h0 = @[u0: R -> R]
  int[x: -6..6] (0.5 dpsi(u0)(x)^2 + Vh(x) u0(x)^2)
  st int[x: -6..6] u0(x)^2 = 1
h0 via newton disc u0: cheb(48) start u0: gs

h1 = @[u1: R -> R]
  int[x: -6..6] (0.5 dpsi(u1)(x)^2 + Vh(x) u1(x)^2)
  st int[x: -6..6] u1(x)^2 = 1,
     int[x: -6..6] u1(x) u0(x) = 0
h1 via newton disc u1: cheb(48) start u1: sx

h2 = @[u2: R -> R]
  int[x: -6..6] (0.5 dpsi(u2)(x)^2 + Vh(x) u2(x)^2)
  st int[x: -6..6] u2(x)^2 = 1,
     int[x: -6..6] u2(x) u0(x) = 0,
     int[x: -6..6] u2(x) u1(x) = 0
h2 via newton disc u2: cheb(48) start u2: sxx

-- the double well: the tunnelling pair
w0 = @[v0: R -> R]
  int[x: -6..6] (0.5 dpsi(v0)(x)^2 + Vw(x) v0(x)^2)
  st int[x: -6..6] v0(x)^2 = 1
w0 via newton disc v0: cheb(48) start v0: sw0

w1 = @[v1: R -> R]
  int[x: -6..6] (0.5 dpsi(v1)(x)^2 + Vw(x) v1(x)^2)
  st int[x: -6..6] v1(x)^2 = 1,
     int[x: -6..6] v1(x) v0(x) = 0
w1 via newton disc v1: cheb(48) start v1: sw1

-- plotting code follows
h2
w1
:panel harmonic well ; x ; energy ; ylim=0..4
:add fill Vh(x) ; x=-4.4..4.4 ; color=gray
:add curve 0.5 + 0.6 u0(x) ; x=-4.4..4.4 ; as E = 0.5
:add curve 1.5 + 0.6 u1(x) ; x=-4.4..4.4 ; as E = 1.5
:add curve 2.5 + 0.6 u2(x) ; x=-4.4..4.4 ; as E = 2.5
:panel double well: the pair split by tunnelling ; x ; energy ; ylim=0..3
:add fill Vw(x) ; x=-4.4..4.4 ; color=gray
:add curve 0.9 + 0.5 v0(x) ; x=-4.4..4.4 ; as symmetric
:add curve 0.95 + 0.5 v1(x) ; x=-4.4..4.4 ; as antisymmetric
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=schrodinger)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`h0.u0`** -- h0.u0  [solve h0]: 601 points

<img src="artifact-0-h0.u0.png" width="560">

**`h1.u1`** -- h1.u1  [solve h1]: 601 points

<img src="artifact-1-h1.u1.png" width="560">

**`h2.u2`** -- h2.u2  [solve h2]: 601 points

<img src="artifact-2-h2.u2.png" width="560">

**`w0.v0`** -- w0.v0  [solve w0]: 601 points

<img src="artifact-3-w0.v0.png" width="560">

**`w1.v1`** -- w1.v1  [solve w1]: 601 points

<img src="artifact-4-w1.v1.png" width="560">

