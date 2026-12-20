# stokes

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/stokes/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/stokes/stokes.png" width="440"> |

*default chose `stokes` -- 'u1' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin stokes: objective -0.00413757 via newton, converged, violation 8.6e-14*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin stokes: objective -0.00413757 via newton, converged, violation 8.6e-14

<img src="view-0.png" width="640">

```sel
:spectrum stokes
```

169 curvatures from 1.681e-06 to 1.077; all positive; condition number 6.41e+05

<img src="view-1.png" width="640">

```math
\min_{u}\ \int_0^1\int_0^1\Big(\tfrac12\,\lVert\nabla u\rVert^2 - f\cdot u\Big)\,dx\,dy\quad\text{s.t.}\quad \nabla\cdot u = 0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Stokes flow: minimise the viscous dissipation of a velocity field under
-- the incompressibility constraint div(u) = 0, written as a constraint on a
-- vector-valued function unknown.
--
-- The problem is manufactured from an exact streamfunction
--
--     psi* = xi(x)^2 xi(y)^2 sin(2 pi x),    xi(t) = t (1 - t),
--
-- whose two lobes drive two counter-rotating vortices. u* = (psi*_y, -psi*_x)
-- is divergence-free and clamps on the boundary, and the body force
-- f = -lap u* is computed IN the program by differentiating psi* -- nothing
-- is derived by hand, and run.py checks the solved field against the same
-- closed form in numpy.

-- math: \min_{u}\ \int_0^1\int_0^1\Big(\tfrac12\,\lVert\nabla u\rVert^2 - f\cdot u\Big)\,dx\,dy\quad\text{s.t.}\quad \nabla\cdot u = 0

xi(t) = t (1 - t)
psi(x, y) = xi(x)^2 xi(y)^2 sin(2 pi x)
us1 = dy(psi)
us2(x, y) = 0 - dx(psi)(x, y)
f1(x, y) = 0 - lap(us1)(x, y)
f2(x, y) = 0 - lap(us2)(x, y)

stokes = @[v: (R, R) -> R[2]]
  int[x: 0..1, y: 0..1]
    (0.5 (('[x] u1(x, y))^2 + ('[y] u1(x, y))^2 + ('[x] u2(x, y))^2 + ('[y] u2(x, y))^2)
     - f1(x, y) u1(x, y) - f2(x, y) u2(x, y))
  st div(u)(x, y) = 0
  where
    u1(x, y) = xi(x) xi(y) v(x, y)[0]
    u2(x, y) = xi(x) xi(y) v(x, y)[1]
    u(x, y) = [u1(x, y), u2(x, y)]
stokes via newton disc v: cheb(14, 12)

-- plotting code follows
stokes
:panel two counter-rotating vortices, coloured by speed ; x ; y
:add stream u(x, y) ; x=0..1, y=0..1 ; density=1.6
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=stokes)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`stokes.v`** -- stokes.v  [solve stokes]: MPR, 161x161x2

<img src="artifact-0-stokes.v.png" width="560">

