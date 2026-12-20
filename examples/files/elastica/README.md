# elastica

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/elastica/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/elastica/elastica.png" width="440"> |

*default chose `elastica` -- 'thp' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin elastica: objective 10.4616 via newton, converged, violation 5.6e-17*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

5 solves: all converged

<img src="view-0.png" width="640">

```sel
:landscape elastica
```

a lower point is in view: -16.6964 at 3.031, -2.652, against 14.0099

<img src="view-1.png" width="640">

```sel
:spectrum elastica
```

19 curvatures from 1.456 to 6787; all positive; condition number 4.66e+03

<img src="view-2.png" width="640">

```math
\min_{\theta}\ \int_0^1\Big(\tfrac12\,\theta'(s)^2 + \lambda\cos\theta(s)\Big)\,ds\qquad \text{s.t.}\ \int_0^1 \sin\theta(s)\,ds = 0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Euler's elastica: a thin rod of unit length, compressed end to end by a
-- load lam. th(s) is the rod's angle; the energy is bending plus the work
-- of the load, and the constraint pins the two ends to one height.
--
-- The straight rod th = 0 satisfies the constraint and the first-order
-- conditions at EVERY load, but above the critical load lam_c = pi^2 it is
-- a constrained saddle: the rod buckles. The solver's tangent-space
-- curvature check sees that from a cold start and walks down to the
-- buckled branch -- no seed needed. Below pi^2 the straight rod really is
-- the minimum, and it stays.

-- math: \min_{\theta}\ \int_0^1\Big(\tfrac12\,\theta'(s)^2 + \lambda\cos\theta(s)\Big)\,ds\qquad \text{s.t.}\ \int_0^1 \sin\theta(s)\,ds = 0

lam = 10.5

elastica = @[th: R -> R]
  int[s: 0.0..1.0] (0.5 * thp(s)^2 + lam * cos(th(s)))
  st int[s: 0.0..1.0] sin(th(s)) = 0.0
  where thp(s) = '[s] th(s)

elastica via newton disc th: cheb(20) quad 48

-- plotting code follows
elastica
rod(s) = [int[q: 0..1] s cos(th(s q)), int[q: 0..1] s sin(th(s q)) * sign(th(0.0))]
:panel the rod, bending as the load grows ; x ; y ; equal
:add path rod(s) ; s=0..1, n=121 ; as load 10.5
lam = 13.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 13
lam = 16.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 16
lam = 20.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 20
:panel how far it bends ; load ; steepest angle (degrees)
lam = 10.5
elastica
:add follow elastica lam=10.5..20 (10) plot abs(th(0.0)) * 180 / pi
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=elastica)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`elastica.th`** -- elastica.th  [solve elastica]: 601 points

<img src="artifact-0-elastica.th.png" width="560">

