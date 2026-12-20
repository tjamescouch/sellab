# trefoil

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/trefoil/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/trefoil/trefoil.png" width="440"> |

*default chose `field` -- 'u' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin field: objective -2.49118e-06 via newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin field: objective -2.49118e-06 via newton, converged

<img src="view-0.png" width="640">

```math
\min_{u}\ \int_{[0,1]^3}\Big(\tfrac12|\nabla u|^2-\rho\,u\Big),\quad u|_{\partial}=0,\qquad\rho=\tfrac1M\sum_k e^{-\|x-c_k\|^2/2s^2}\ \ \text{(}c_k\text{ on a trefoil knot)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The electrostatic potential of a charged trefoil knot.
--
-- The charge density is a Gaussian tube along a trefoil curve (M sample
-- points cx, cy, cz with width s, from run.py), and the potential solves
-- -lap u = rho with u = 0 on the walls of the unit box -- stated, as
-- everywhere in SEL, as the energy minimisation
--
--     u = argmin int ( 0.5 |grad u|^2 - rho u ).
--
-- The unknown is a function of three variables; 12^3 = 1,728 Chebyshev
-- coefficients, so Newton runs matrix-free (CG on Hessian-vector products).

-- the charged trefoil, scaled into the unit box
-- math: \min_{u}\ \int_{[0,1]^3}\Big(\tfrac12|\nabla u|^2-\rho\,u\Big),\quad u|_{\partial}=0,\qquad\rho=\tfrac1M\sum_k e^{-\|x-c_k\|^2/2s^2}\ \ \text{(}c_k\text{ on a trefoil knot)}

M  = 120
s  = 0.08
tt[i: 0..M-1] = 2 pi i / M
cx[i: 0..M-1] = 0.5 + 0.13 (sin(tt[i]) + 2 sin(2 tt[i]))
cy[i: 0..M-1] = 0.5 + 0.13 (cos(tt[i]) - 2 cos(2 tt[i]))
cz[i: 0..M-1] = 0.5 + 0.22 (0 - sin(3 tt[i]))

rho(x, y, z) = +[k] exp(-((x - cx[k])^2 + (y - cy[k])^2 + (z - cz[k])^2) / (2 s^2)) / M

field = @[w: (R, R, R) -> R]
  int[x: 0..1, y: 0..1, z: 0..1]
    (0.5 (('[x] u(x, y, z))^2 + ('[y] u(x, y, z))^2 + ('[z] u(x, y, z))^2)
     - rho(x, y, z) u(x, y, z))
  where u(x, y, z) = x (1 - x) y (1 - y) z (1 - z) w(x, y, z)
field via newton disc w: cheb(12, 12, 12) quad 32

-- plotting code follows
field
:panel the charged knot over its potential ; ; ; bare, equal, view=42/-60, zoom=1.1
:add floor u(x, y, 0.5) ; x=0..1, y=0..1 ; cmap=magma
kn[i: 0..M, c: 0..2] = select(c = 0, cx[mod(i, M)], select(c = 1, cy[mod(i, M)], cz[mod(i, M)]))
:add path kn
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=trefoil)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`field.w`** -- field.w  [solve field]: MPR, 49x49x49

<img src="artifact-0-field.w.png" width="560">

