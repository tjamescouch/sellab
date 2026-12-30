# nurbs

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/nurbs/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nurbs/nurbs.png" width="440"> |

*solved `nurbs`; the program's own `picture` definition drew it*  
*argmin nurbs: objective 0.000353275 via lbfgs(600) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin nurbs: objective 0.000353275 via lbfgs(600) >> newton, converged

<img src="view-0.png" width="640">

```math
S(u,v) = \frac{\sum_{i,j} N_{i,3}(u)\,N_{j,3}(v)\,W_{i,j}\,P_{i,j}}{\sum_{i,j} N_{i,3}(u)\,N_{j,3}(v)\,W_{i,j}},\qquad \min_{P,\,\ell}\ \frac{1}{M^2}\sum_{k,l}\|S(u_k,v_l)-T(u_k,v_l)\|^2 + 10^{-4}\sum_{i,j}\ell_{i,j}^2,\quad W_{i,j}=e^{\ell_{i,j}}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
U = [0.0, 0.0, 0.0, 0.0, 0.22, 0.50, 0.78, 1.0, 1.0, 1.0, 1.0]
V = [0.0, 0.0, 0.0, 0.0, 0.28, 0.68, 1.0, 1.0, 1.0, 1.0]

rat(num, den) = select(den > 1e-12, num / (den + 1e-30), 0.0)
N0(K, i, t) = select(((t >= K[i]) * (t < K[i + 1]) + (t >= 1.0) * (K[i] < 1.0) * (K[i + 1] >= 1.0)) > 0, 1.0, 0.0)
N1(K, i, t) = rat(t - K[i], K[i + 1] - K[i]) * N0(K, i, t) + rat(K[i + 2] - t, K[i + 2] - K[i + 1]) * N0(K, i + 1, t)
N2(K, i, t) = rat(t - K[i], K[i + 2] - K[i]) * N1(K, i, t) + rat(K[i + 3] - t, K[i + 3] - K[i + 1]) * N1(K, i + 1, t)
N3(K, i, t) = rat(t - K[i], K[i + 3] - K[i]) * N2(K, i, t) + rat(K[i + 4] - t, K[i + 4] - K[i + 1]) * N2(K, i + 1, t)

M = 20
qs[k: 0..M-1] = k / (M - 1)
BU[k: 0..M-1, i: 0..6] = N3(U, i, qs[k])
BV[l: 0..M-1, j: 0..5] = N3(V, j, qs[l])

th(u, v) = (u - 0.5) * 1.92 * pi + 0.42 * v
rad(u, v) = 0.16 + 1.18 * v^1.42 * (1.0 + 0.34 * cos(2.0 * pi * (u - 0.5))) + 0.18 * v^3 * (1.0 + cos(2.0 * pi * (u - 0.5))) + 0.30 * exp(-((u - 0.5)^2 / 0.03 + (v - 0.92)^2 / 0.025))
tx(u, v) = rad(u, v) * cos(th(u, v))
ty(u, v) = rad(u, v) * sin(th(u, v))
tz(u, v) = -1.10 + 2.15 * v + 0.58 * v^2 * cos(pi * (2.0 * u - 1.0)) - 0.36 * v^3.2 * (1.0 + 0.85 * cos(2.0 * pi * (u - 0.5))) + 0.22 * exp(-((u - 0.5)^2 / 0.03 + (v - 0.92)^2 / 0.025))

TX[k: 0..M-1, l: 0..M-1] = tx(qs[k], qs[l])
TY[k: 0..M-1, l: 0..M-1] = ty(qs[k], qs[l])
TZ[k: 0..M-1, l: 0..M-1] = tz(qs[k], qs[l])

u0[i: 0..6] = i / 6.0
v0[j: 0..5] = j / 5.0
P0[i: 0..6, j: 0..5, c: 0..2] = select(c = 0, tx(u0[i], v0[j]), select(c = 1, ty(u0[i], v0[j]), tz(u0[i], v0[j])))

fit_loss(P, W) = (+[k: 0..M-1, l: 0..M-1] ((Sx[k, l] - TX[k, l])^2 + (Sy[k, l] - TY[k, l])^2 + (Sz[k, l] - TZ[k, l])^2)) / (M * M)
  where D[k: 0..M-1, l: 0..M-1] = +[i: 0..6, j: 0..5] BU[k, i] * BV[l, j] * W[i, j]
        Sx[k: 0..M-1, l: 0..M-1] = (+[i: 0..6, j: 0..5] BU[k, i] * BV[l, j] * W[i, j] * P[i, j, 0]) / D[k, l]
        Sy[k: 0..M-1, l: 0..M-1] = (+[i: 0..6, j: 0..5] BU[k, i] * BV[l, j] * W[i, j] * P[i, j, 1]) / D[k, l]
        Sz[k: 0..M-1, l: 0..M-1] = (+[i: 0..6, j: 0..5] BU[k, i] * BV[l, j] * W[i, j] * P[i, j, 2]) / D[k, l]

nurbs = @[P: [7, 6, 3], lw: [7, 6]] fit_loss(P, exp(lw)) + 1e-4 * sum(lw^2)
nurbs via lbfgs(600) >> newton start P: P0

W1[i: 0..6, j: 0..5] = 1.0
bspline = @[Pb: [7, 6, 3]] fit_loss(Pb, W1)
bspline via lbfgs(400) >> newton start Pb: P0

W[i: 0..6, j: 0..5] = exp(lw[i, j])
den(u, v) = +[i: 0..6, j: 0..5] N3(U, i, u) * N3(V, j, v) * W[i, j]
sx(u, v) = (+[i: 0..6, j: 0..5] N3(U, i, u) * N3(V, j, v) * W[i, j] * P[i, j, 0]) / den(u, v)
sy(u, v) = (+[i: 0..6, j: 0..5] N3(U, i, u) * N3(V, j, v) * W[i, j] * P[i, j, 1]) / den(u, v)
sz(u, v) = (+[i: 0..6, j: 0..5] N3(U, i, u) * N3(V, j, v) * W[i, j] * P[i, j, 2]) / den(u, v)

G = 48
gs[k: 0..G-1] = k / (G - 1)
picture[a: 0..G-1, b: 0..G-1] = sz(gs[a], gs[b])

-- plotting code follows
:dark
nurbs
netV[j: 0..5, i: 0..6, c: 0..2] = P[i, j, c]
:panel bicubic rational NURBS fit ; ; ; bare, equal, view=26/-56, zoom=1.30
:add surface [sx(u, v), sy(u, v), sz(u, v)] ; u=0..1, v=0..1, n=105 ; cmap=magma
:panel solved control net & rational weights W ; ; ; bare, equal, view=26/-56, zoom=1.30
:add surface [sx(u, v), sy(u, v), sz(u, v)] ; u=0..1, v=0..1, n=65 ; cmap=inferno
:add path P ; color=#a8dadc, width=0.85, dashed
:add path netV ; color=#a8dadc, width=0.85, dashed
:add points P colored W ; size=42, cmap=cool
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=nurbs)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`nurbs.P`** -- nurbs.P  [solve nurbs]: MPR, 7x6x3

<img src="artifact-0-nurbs.P.png" width="560">

**`nurbs.lw`** -- nurbs.lw  [solve nurbs]: 7x6

<img src="artifact-1-nurbs.lw.png" width="560">

