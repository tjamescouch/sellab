# catenoid

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/catenoid/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/catenoid/catenoid.png" width="440"> |

*default chose `catenoid` -- 'r' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin catenoid: objective 5.9918 via lbfgs(600) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 solves: all converged

<img src="view-0.png" width="640">

```math
\min_{v}\ \int_{-1}^{1} 2\pi\,r\,\sqrt{(H/2)^2 + r'^2}\,dt,\qquad r = e^{-\mathrm{softplus}(v)\,(1-t^2)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The soap film between two parallel unit rings a distance H apart: the
-- surface of revolution of least area. r(t) is the radius profile over
-- t in [-1, 1] (so z = t H/2), written as exp(-softplus(v) (1 - t^2)):
-- strictly positive everywhere, and exactly 1 on both rings, whatever v
-- does -- the boundary conditions cost nothing.
--
-- Below the existence limit H_c ~ 1.3255 the minimum is the catenoid,
-- r = c cosh(z / c), and the area matches the closed form. A cold start
-- converges up to about H = 1.30; the last sliver before H_c needs
-- continuation, each solve seeded from the one before, which is how
-- run.py's sweep reaches 1.31 (review F70). Past H_c no smooth film
-- exists: the true optimum is the Goldschmidt two-disk
-- solution, the optimizer squeezes boundary layers between the
-- quadrature nodes, and the witness says so -- not converged, with the
-- under-resolved-integral note naming the quadrature.

-- math: \min_{v}\ \int_{-1}^{1} 2\pi\,r\,\sqrt{(H/2)^2 + r'^2}\,dt,\qquad r = e^{-\mathrm{softplus}(v)\,(1-t^2)}

H = 1.0

catenoid = @[v: R -> R]
  int[t: -1.0..1.0] (2.0 * pi * r(t) * sqrt((H / 2.0)^2 + rp(t)^2))
  where r(t)  = exp(-log(1.0 + exp(v(t))) * (1.0 - t^2))
        rp(t) = '[t] r(t)

catenoid via lbfgs(600) >> newton disc v: cheb(28) quad 64

-- plotting code follows
:panel the film necks as the rings part ; r ; z ; equal
H = 0.6
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#2a6f97, as H = 0.6
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#2a6f97
H = 1.0
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#d1603d, as H = 1
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#d1603d
H = 1.25
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#2a9d8f, as H = 1.25
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#2a9d8f
H = 0.5
:panel area, up to the last separation that holds a film ; ring separation H ; area
:add follow catenoid H=0.5..1.3 (9)
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=catenoid)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`catenoid.v`** -- catenoid.v  [solve catenoid]: 601 points

<img src="artifact-0-catenoid.v.png" width="560">

