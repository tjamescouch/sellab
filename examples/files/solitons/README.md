# solitons

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/solitons/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/solitons/solitons.png" width="440"> |

*default chose `kink`: phi is the kink.*  
*argmin kink: objective 0.942809 via lbfgs(200) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 solves: all converged

<img src="view-0.png" width="640">

```math
\begin{aligned}
\mathrm{vortex}:\quad\min_{g,\,h}\ &2\pi\int_0^{X_v}\Big(\tfrac{a'^2}{2r^2}+\tfrac12f'^2+\tfrac{f^2(1-a)^2}{2r^2}+\tfrac18(f^2-1)^2\Big)\,r\,dr,\qquad X_v=14 \\
&f=\tfrac{r}{X_v}+r\,(X_v-r)\,g(r),\qquad a=\big(\tfrac{r}{X_v}\big)^2+r^2\,(X_v-r)\,h(r)
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
Xk = 10.0
kink = @[v: R -> R] 2 * int[x: 0.0..Xk] (0.5 dphi(x)^2 + 0.25 (phi(x)^2 - 1)^2)
  where phi(x) = x / Xk + x (Xk - x) v(x),
        dphi(x) = ('[x] phi(x))
kink via lbfgs(200) >> newton disc v: cheb(48) quad 128

Xv = 14.0
vortex = @[g: R -> R, h: R -> R] 2 pi * int[r: 0.0..Xv] (0.5 da(r)^2 / r + 0.5 r df(r)^2 + 0.5 f(r)^2 (1 - a(r))^2 / r + 0.125 r (f(r)^2 - 1)^2)
  where f(r) = r / Xv + r (Xv - r) g(r),
        a(r) = (r / Xv)^2 + r^2 (Xv - r) h(r),
        df(r) = ('[r] f(r)),
        da(r) = ('[r] a(r))
vortex via lbfgs(400) >> newton disc g: cheb(48), h: cheb(48) quad 160

Xm = 14.0
monopole = @[p: R -> R, k: R -> R] 4 pi * ((int[x: 0.0..Xm] (dK(x)^2 + (K(x)^2 - 1)^2 / (2 x^2) + 0.5 x^2 dH(x)^2 + K(x)^2 H(x)^2)) + 0.5 Xm (1 - H(Xm))^2 + 1 / (2 Xm))
  where H(x) = x p(x),
        K(x) = (1 - (x / Xm)^2) (1 + x^2 k(x)),
        dH(x) = ('[x] H(x)),
        dK(x) = ('[x] K(x))
monopole via lbfgs(400) >> newton disc p: cheb(40), k: cheb(40) quad 128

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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=solitons)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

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

