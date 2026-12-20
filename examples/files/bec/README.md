# bec

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/bec/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bec/bec.png" width="440"> |

*solved `bec`; the program's own `picture` definition drew it*  
*argmin bec: objective 2.58654 via lbfgs >> lbfgs >> lbfgs, converged, violation 4.1e-10*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin bec: objective 2.58654 via lbfgs >> lbfgs >> lbfgs, converged, violation 4.1e-10

<img src="view-0.png" width="640">

```sel
:contour u(x, y)^2 + v(x, y)^2 ; x=-5..5, y=-5..5 arrows [u(x, y) * ('[x] v(x, y)) - v(x, y) * ('[x] u(x, y)), u(x, y) * ('[y] v(x, y)) - v(x, y) * ('[y] u(x, y))]
```

u(x, y)^2 + v(x, y)^2: from 4.7713e-12 at (5, -4.83) to 0.035837 at (0.917, -0.5)

<img src="view-1.png" width="640">

```math
\min_{\psi=u+iv}\ \int_{[-6,6]^2}\Big(\tfrac12|\nabla\psi|^2+\tfrac12 r^2|\psi|^2+\tfrac{g}{2}|\psi|^4-\Omega\,\mathrm{Re}\,\psi^{*}L_z\psi\Big)\,dA\quad\text{s.t.}\quad\int|\psi|^2=1,\qquad L_z=-i(x\,\partial_y-y\,\partial_x)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A rotating Bose-Einstein condensate: the Abrikosov vortex lattice.
--
-- Minimise the Gross-Pitaevskii energy in the rotating frame over a complex
-- order parameter psi = u + i v -- kinetic energy, harmonic trap, repulsive
-- self-interaction, and the rotation term -omega psi* Lz psi -- subject to
-- unit L2 norm. Nothing in the objective names a vortex, but the count is
-- the seed's: the program's own start (below) imprints eight quantised
-- windings, and the minimiser relaxes them into the lattice (F46, F73).
--
-- The box must hold the whole cloud: at omega = 0.88 the Thomas-Fermi
-- radius is ~4.6, so the domain is [-6, 6]^2 and run.py checks the
-- density at the walls is ~0 -- a smaller box squeezes the lattice into
-- a square artifact (this example once shipped that way).

-- math: \min_{\psi=u+iv}\ \int_{[-6,6]^2}\Big(\tfrac12|\nabla\psi|^2+\tfrac12 r^2|\psi|^2+\tfrac{g}{2}|\psi|^4-\Omega\,\mathrm{Re}\,\psi^{*}L_z\psi\Big)\,dA\quad\text{s.t.}\quad\int|\psi|^2=1,\qquad L_z=-i(x\,\partial_y-y\,\partial_x)

omega = 0.88
g = 80.0

bec = @[u: (R, R) -> R, v: (R, R) -> R]
  int[x: -6..6, y: -6..6] (
    0.5 * (dx(u)(x, y)^2 + dy(u)(x, y)^2 + dx(v)(x, y)^2 + dy(v)(x, y)^2)
    + 0.5 * (x^2 + y^2) * (u(x, y)^2 + v(x, y)^2)
    + 0.5 * g * (u(x, y)^2 + v(x, y)^2)^2
    - omega * (u(x, y) * (x * dy(v)(x, y) - y * dx(v)(x, y))
               - v(x, y) * (x * dy(u)(x, y) - y * dx(u)(x, y)))
  )
  st int[x: -6..6, y: -6..6] (u(x, y)^2 + v(x, y)^2) = 1

-- the seed, in sel: one winding at the centre and a ring of seven at
-- radius 2.3. Over the 7th roots of unity the ring product telescopes,
-- prod_k (z - 2.3 w^k) = z^7 - 2.3^7, so the whole eight-winding seed
-- is z (z^7 - 2.3^7) = z^8 - 2.3^7 z under a Gaussian envelope --
-- plain polynomial arithmetic, no arctan needed (F73)
re2(x, y) = x^2 - y^2
im2(x, y) = 2 x y
re4(x, y) = re2(x, y)^2 - im2(x, y)^2
im4(x, y) = 2 re2(x, y) im2(x, y)
re8(x, y) = re4(x, y)^2 - im4(x, y)^2
im8(x, y) = 2 re4(x, y) im4(x, y)
env(x, y) = 0.001 exp(-(x^2 + y^2) / 4)
su(x, y) = env(x, y) (re8(x, y) - 2.3^7 x)
sv(x, y) = env(x, y) (im8(x, y) - 2.3^7 y)

bec via lbfgs >> lbfgs >> lbfgs disc u: cheb(34, 34), v: cheb(34, 34) quad 50
  start u: su, v: sv

-- the picture: the condensate density, vortex cores and all
picture[i: 0..120, j: 0..120] = u(xi, yj)^2 + v(xi, yj)^2
  where xi = -6 + 12 i / 120, yj = -6 + 12 j / 120

-- plotting code follows
:dark
bec
dens(x, y) = u(x, y)^2 + v(x, y)^2
:panel density: each vortex punches to zero ; ; ; bare, view=40/-60, zoom=1.15
:add surface dens(x, y) ; x=-5..5, y=-5..5, n=121 ; cmap=inferno
:panel the current, eight vortices turning ; x ; y
:add image dens(x, y) ; x=-5..5, y=-5..5, n=201 ; cmap=inferno
:add stream [u(x, y) ('[x] v(x, y)) - v(x, y) ('[x] u(x, y)), u(x, y) ('[y] v(x, y)) - v(x, y) ('[y] u(x, y))] ; x=-5..5, y=-5..5 ; plain, color=#8fd3ff
:panel the phase: a full turn around every core ; x ; y
:add image atan2(v(x, y), u(x, y)) ; x=-5..5, y=-5..5, n=301 ; cmap=twilight
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=bec)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`bec.u`** -- bec.u  [solve bec]: 161x161

<img src="artifact-0-bec.u.png" width="560">

**`bec.v`** -- bec.v  [solve bec]: 161x161

<img src="artifact-1-bec.v.png" width="560">

