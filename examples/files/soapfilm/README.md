# soapfilm

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/soapfilm/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/soapfilm/soapfilm.png" width="440"> |

*default chose `area` -- 'u' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin area: objective 1.16242 via lbfgs(100) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

```sel
:contour u(x, y) ; x=0..1, y=0..1 arrows
```

u(x, y): from -0.4 at (0.75, 0) to 0.4 at (0.25, 0)

<img src="view-0.png" width="640">

```sel
:landscape area
```

nothing lower than the answer in this window

<img src="view-1.png" width="640">

```math
\min_{v}\ \int_0^1\int_0^1 \sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A soap film: the surface of least area whose boundary is pinned to a wavy
-- wire frame. This is the minimal-surface equation -- a nonlinear PDE -- and
-- the whole problem is the three lines at the bottom of this file.
--
-- The unknown v: (R, R) -> R is a Chebyshev surface. The boundary condition
-- u = g on the edges of the square needs no constraints: the bubble factor
-- x (1 - x) y (1 - y) vanishes exactly on the boundary, so u = g there by
-- construction, whatever v does.

-- math: \min_{v}\ \int_0^1\int_0^1 \sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)

a = 0.4
g(x, y) = a sin(2 pi x) (1 - y)          -- the wire: wavy bottom edge, flat top

area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
area via lbfgs(100) >> newton disc v: cheb(14, 12)
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=soapfilm)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`area.v`** -- area.v  [solve area]: 161x161

<img src="artifact-0-area.v.png" width="560">

