# vortex

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/vortex/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/vortex/vortex.png" width="440"> |

*solved `viscous`; the program's own `picture` definition drew it*  
*argmin viscous: objective 3.90993e-23 via newton, converged, equation RMS 6.3e-12*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```math
\begin{aligned}
\min_{v}\ &\int_{0.02}^{1}\Big(\tfrac{\gamma}{2}\,r\,\Gamma'(r)+\nu\big(\Gamma''(r)-\tfrac{\Gamma'(r)}{r}\big)\Big)^2dr\qquad\text{(Burgers--Rott: strain against diffusion)} \\
&\Gamma(r)=r^2+r(1-r)\,v(r),\quad\text{so}\quad\Gamma(0)=0,\ \Gamma(1)=1
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
gam     = 2.0
nu_low  = 0.25
nu_mid  = 0.06
nu_high = 0.02

res(v, nu) = int[r: 0.02..1.0] (0.5 * gam * r * gp(r) + nu * (gpp(r) - gp(r) / r))^2
  where g(r)   = r^2 + r * (1.0 - r) * v(r)
        gp(r)  = '[r] g(r)
        gpp(r) = '[r] gp(r)

viscous   = @[v: R -> R] res(v, nu_low)
balanced  = @[v: R -> R] res(v, nu_mid)
stretched = @[v: R -> R] res(v, nu_high)

viscous   via newton disc v: cheb(16) quad 32
balanced  via newton disc v: cheb(16) quad 32
stretched via newton disc v: cheb(16) quad 32

-- xaxis: r
picture[i: 0..200] = ri + (1 - ri) v(ri)
  where ri = 0.02 + 0.98 i / 200
picture_x[i: 0..200] = 0.02 + 0.98 i / 200

-- plotting code follows
:dark
swirl(v, r) = r + (1 - r) v(r)
:panel speed of the swirl ; r ; u_theta
viscous
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.25
balanced
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.06
stretched
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.02
whirl(v, x, y) = [0 - gam x / 2 - y swirl(v, q) / q, 0 - gam y / 2 + x swirl(v, q) / q] where q = min(max(sqrt(x^2 + y^2), 0.02), 1.0)
viscous
:panel nu = 0.25, seen from above ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
balanced
:panel nu = 0.06 ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
stretched
:panel nu = 0.02, a tight fast core ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=vortex)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`viscous.v`** -- viscous.v  [solve viscous]: 601 points

<img src="artifact-0-viscous.v.png" width="560">

**`balanced.v`** -- balanced.v  [solve balanced]: 601 points

<img src="artifact-1-balanced.v.png" width="560">

**`stretched.v`** -- stretched.v  [solve stretched]: 601 points

<img src="artifact-2-stretched.v.png" width="560">

