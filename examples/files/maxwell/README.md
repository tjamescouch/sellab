# maxwell

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/maxwell/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/maxwell/maxwell.png" width="440"> |

*solved `em`; the program's own `picture` definition drew it*  
*argmin em: objective 6.77287e-06 via newton, converged, equation RMS 3.7e-03 (NOT satisfied)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin em: objective 6.77287e-06 via newton, converged, equation RMS 3.7e-03 (NOT satisfied)

<img src="view-0.png" width="640">

```math
\begin{aligned}
\min_{E,\,B}\ &\int_0^{T}\int_{[0,1]^2}\Big[\big(\nabla \cdot E-\rho\big)^2+\big(\partial_tE-\nabla \times B+j\big)^2+\big(\partial_tB+\nabla \times E\big)^2\Big]\,dA\,dt \\
&E=B=0\ \text{at }t=0,\qquad E_x=0\ \text{at }y=0,1,\qquad E_y=0\ \text{at }x=0,1
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
om   = 2 pi 2.0
sg   = 0.1
Tend = 0.5
eta  = [[-1, 0, 0], [0, 1, 0], [0, 0, 1]]
eps  = [[[0, 0, 0], [0, 0, 1], [0, -1, 0]],
        [[0, 0, -1], [0, 0, 0], [1, 0, 0]],
        [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]]

G(x, y)  = exp(-((x - 0.5)^2 + (y - 0.5)^2) / (2 sg^2))
s(t)     = sin(om t)
Sq(t)    = (1 - cos(om t)) / om
rho(t, x, y) = 0 - Sq(t) ('[x] G(x, y))
jx(t, x, y)  = s(t) G(x, y)

em = @[p: (R, R, R) -> R, q: (R, R, R) -> R, r: (R, R, R) -> R]
  int[t: 0..Tend, x: 0..1, y: 0..1]
    ((gauss(t, x, y) - rho(t, x, y))^2 + (ampx(t, x, y) - jx(t, x, y))^2
     + (ampy(t, x, y))^2 + (faraday(t, x, y))^2)
  where
    f1(t, x, y) = t y (1 - y) p(t, x, y)
    f2(t, x, y) = t x (1 - x) q(t, x, y)
    f3(t, x, y) = t r(t, x, y)
    gauss(t, x, y)   = ('[x] f1(t, x, y)) + ('[y] f2(t, x, y))
    ampx(t, x, y)    = 0 - ('[t] f1(t, x, y)) - ('[y] f3(t, x, y))
    ampy(t, x, y)    = 0 - ('[t] f2(t, x, y)) + ('[x] f3(t, x, y))
    faraday(t, x, y) = ('[t] f3(t, x, y)) - ('[x] f2(t, x, y)) + ('[y] f1(t, x, y))
    F(t, x, y) = [[0, f1(t, x, y), f2(t, x, y)],
                  [0 - f1(t, x, y), 0, f3(t, x, y)],
                  [0 - f2(t, x, y), 0 - f3(t, x, y), 0]]
    Fup(t, x, y)[m, n] = eta[m, mu] eta[n, nu] F(t, x, y)[mu, nu]
    Ftil(t, x, y)[m] = 0.5 eps[m, mu, nu] F(t, x, y)[mu, nu]
em via newton disc p: cheb(12, 16, 16) disc q: cheb(12, 16, 16) disc r: cheb(12, 16, 16) quad 22

picture[i: 0..60, j: 0..60] = 0 - Tend r(Tend, i / 60, j / 60)

-- plotting code follows
:dark
:panel the light cone, found and not imposed ; y ; t
em
:add image t y (1 - y) p(t, 0.5, y) ; y=0..1, t=0..0.5 ; aspect=auto
:add path [0.5 + t, t] ; t=0..0.5 ; color=white, dashed
:add path [0.5 - t, t] ; t=0..0.5 ; color=white, dashed
:panel t = 1/2: magnetic field, electric field over it ; x ; y
:add image 0 - Tend r(Tend, x, y) ; x=0..1, y=0..1
:add arrows [Tend y (1 - y) p(Tend, x, y), Tend x (1 - x) q(Tend, x, y)] ; x=0..1, y=0..1
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=maxwell)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`em.p`** -- em.p  [solve em]: MPR, 49x49x49

<img src="artifact-0-em.p.png" width="560">

**`em.q`** -- em.q  [solve em]: MPR, 49x49x49

<img src="artifact-1-em.q.png" width="560">

**`em.r`** -- em.r  [solve em]: MPR, 49x49x49

<img src="artifact-2-em.r.png" width="560">

