# solitons

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/solitons/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/solitons/solitons.png" width="440"> |

*default chose `kink` -- 'phi' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin kink: objective 0.942809 via lbfgs(200) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 solves: all converged

<img src="view-0.png" width="640">

```math
E = min_fields int (gradient energy + potential energy) dx, with the
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Four solitons of classical field theory, each the least-energy field in
-- its topological sector. Three have exact energies (Bogomolny bounds).
--
-- math: E = min_fields int (gradient energy + potential energy) dx, with the
--       boundary values that fix the topology built into the ansatz
--
-- Each field is (a fixed part with the right boundary values) + (an envelope
-- that vanishes there) * (the unknown), so no constraint is needed.

-- 1. phi^4 kink: the wall between the vacua -1 and +1. It is odd, so half
-- the line is enough. Exact: phi = tanh(x / sqrt(2)), E = 2 sqrt(2) / 3.
Xk = 10.0
kink = @[v: R -> R] 2 * int[x: 0.0..Xk] (0.5 dphi(x)^2 + 0.25 (phi(x)^2 - 1)^2)
  where phi(x) = x / Xk + x (Xk - x) v(x),
        dphi(x) = ('[x] phi(x))
kink via lbfgs(200) >> newton disc v: cheb(48) quad 128

-- 2. Abelian Higgs (Nielsen-Olesen) vortex, winding 1, critical coupling:
-- Higgs profile f, gauge profile a. Exact: E = pi per unit length.
Xv = 14.0
vortex = @[g: R -> R, h: R -> R] 2 pi * int[r: 0.0..Xv] (0.5 da(r)^2 / r + 0.5 r df(r)^2 + 0.5 f(r)^2 (1 - a(r))^2 / r + 0.125 r (f(r)^2 - 1)^2)
  where f(r) = r / Xv + r (Xv - r) g(r),
        a(r) = (r / Xv)^2 + r^2 (Xv - r) h(r),
        df(r) = ('[r] f(r)),
        da(r) = ('[r] a(r))
vortex via lbfgs(400) >> newton disc g: cheb(48), h: cheb(48) quad 160

-- 3. 't Hooft-Polyakov monopole, BPS limit: Higgs H, gauge K. The massless
-- Higgs has a 1/x tail; the two terms after the integral are its energy and
-- the magnetic energy beyond Xm. Exact: E = 4 pi.
Xm = 14.0
monopole = @[p: R -> R, k: R -> R] 4 pi * ((int[x: 0.0..Xm] (dK(x)^2 + (K(x)^2 - 1)^2 / (2 x^2) + 0.5 x^2 dH(x)^2 + K(x)^2 H(x)^2)) + 0.5 Xm (1 - H(Xm))^2 + 1 / (2 Xm))
  where H(x) = x p(x),
        K(x) = (1 - (x / Xm)^2) (1 + x^2 k(x)),
        dH(x) = ('[x] H(x)),
        dK(x) = ('[x] K(x))
monopole via lbfgs(400) >> newton disc p: cheb(40), k: cheb(40) quad 128

-- 4. Massless hedgehog Skyrmion, baryon number 1, in units of its bound
-- 12 pi^2. The last term is the energy of the 1/r^2 tail beyond Xs. No
-- closed form: reference.py solves its Euler-Lagrange equation instead.
Xs = 20.0
skyrmion = @[q: R -> R] (1 / (3 pi)) * ((int[r: 0.0..Xs] (r^2 dF(r)^2 + 2 sin(F(r))^2 (1 + dF(r)^2) + sin(F(r))^4 / r^2)) + 2 Xs F(Xs)^2)
  where F(r) = pi / (1 + r^2) + r q(r),
        dF(r) = ('[r] F(r))
skyrmion via lbfgs(400) >> newton disc q: cheb(60) quad 200

-- plotting code follows
:panel kink ; x ; field
kink
:add curve select(x < 0, 0 - 1, 1) * phi(abs(x)) ; x=-6..6
:panel Higgs vortex ; distance from the core
vortex
:add curve f(r) ; r=0..8 ; as Higgs field f
:add curve da(r) / r ; r=0.02..8 ; as magnetic field B
:panel BPS monopole ; distance from the centre
monopole
:add curve H(x) ; x=0..14 ; as Higgs field H
:add curve K(x) ; x=0..14 ; as gauge field K
:panel Skyrmion ; distance from the centre ; profile F
skyrmion
:add curve F(r) ; r=0..8
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=solitons)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`kink.v`** -- kink.v  [solve kink]: 601 points

<img src="artifact-0-kink.v.png" width="560">

**`vortex.g`** -- vortex.g  [solve vortex]: 601 points

<img src="artifact-1-vortex.g.png" width="560">

**`vortex.h`** -- vortex.h  [solve vortex]: 601 points

<img src="artifact-2-vortex.h.png" width="560">

**`monopole.p`** -- monopole.p  [solve monopole]: 601 points

<img src="artifact-3-monopole.p.png" width="560">

**`monopole.k`** -- monopole.k  [solve monopole]: 601 points

<img src="artifact-4-monopole.k.png" width="560">

**`skyrmion.q`** -- skyrmion.q  [solve skyrmion]: 601 points

<img src="artifact-5-skyrmion.q.png" width="560">

