# denoise

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/denoise/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/denoise/denoise.png" width="440"> |

*default chose `tikhonov` -- 'u' is the only drawable value in the witness*  
*argmin tikhonov: objective 57.4271 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 solves: all converged

<img src="view-0.png" width="640">

```sel
:resid tikhonov
```

u - y: 2304 values, median 0.012, middle half -0.0477 to 0.074, RMS 0.185, 78 outliers

<img src="view-1.png" width="640">

```sel
:resid tv
```

u - y: 2304 values, median 0.00521, middle half -0.042 to 0.0522, RMS 0.126, 52 outliers

<img src="view-2.png" width="640">

```math
\min_{u}\ \tfrac12\|u-y\|^2+\lambda\,R(u),\quad R\in\big\{\|\nabla u\|^2,\ \|\Delta u\|^2,\ \textstyle\sum|\nabla u|,\ \sum h_\delta(|\nabla u|)\big\};\qquad\min_u\ \|u-y\|_1+\lambda\textstyle\sum|\nabla u|
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Five variational image denoisers, one line apart.
--
-- Everything below is prepared IN the program -- paste it and solve: a
-- phantom (ramp, plateau, disk), Gaussian noise by Box-Muller on hash
-- noise, salt-and-pepper outliers, the forward difference D (DT = D'),
-- the Neumann Laplacian L, and the regularisation parameters.

-- math: \min_{u}\ \tfrac12\|u-y\|^2+\lambda\,R(u),\quad R\in\big\{\|\nabla u\|^2,\ \|\Delta u\|^2,\ \textstyle\sum|\nabla u|,\ \sum h_\delta(|\nabla u|)\big\};\qquad\min_u\ \|u-y\|_1+\lambda\textstyle\sum|\nabla u|

N      = 48
eps    = 1e-4
delta  = 0.06
lam_h1 = 1.5
lam_h2 = 2.0
lam_tv = 0.22
lam_l1 = 0.70

-- the phantom: a linear ramp on the left half, a sharp plateau and a
-- sharp disk on the right (the three things denoisers disagree about)
xs[i: 0..N-1] = i / (N - 1)
onrmp(i, j) = 1.0 * (xs[j] < 0.5)
onplt(i, j) = 1.0 * ((i >= 6) * (i <= 19) * (j >= 27) * (j <= 41))
ondsk(i, j) = 1.0 * ((xs[j] - 0.72)^2 + (xs[i] - 0.72)^2 < 0.14^2)
clean[i: 0..N-1, j: 0..N-1] =
  select(ondsk(i, j) > 0, 0.95,
  select(onplt(i, j) > 0, 0.85, onrmp(i, j) * 0.70 * xs[i]))

-- deterministic noise: hash uniforms, Box-Muller gaussian, 2.5% impulses
frac(s)   = s - floor(s)
hsh(i, j, c) = frac(sin(12.9898 * i + 78.233 * j + c) * 43758.5453)
gz(i, j)  = sqrt(0 - 2.0 * log(hsh(i, j, 1.0) * 0.999998 + 1e-6))
            * cos(2.0 * pi * hsh(i, j, 2.0))
imp[i: 0..N-1, j: 0..N-1] = 1.0 * (hsh(i, j, 3.0) < 0.025)
spv(i, j) = select(hsh(i, j, 4.0) < 0.5, 0.0 - 0.25, 1.25)
y[i: 0..N-1, j: 0..N-1] =
  select(imp[i, j] > 0, spv(i, j), clean[i, j] + 0.055 * gz(i, j))

-- the operators
eq(a, b) = 1.0 * (abs(a - b) < 0.5)
D[i: 0..N-1, j: 0..N-1] = (i < N - 1) * (eq(j, i + 1) - eq(j, i))
DT[i: 0..N-1, j: 0..N-1] = D[j, i]
L = 0 - DT D

fid2(u)  = 0.5 sum((u - y)^2)
fid1(u)  = sum(sqrt((u - y)^2 + eps))

ux(u)    = D u
uy(u)    = u DT
g2(u)    = ux(u)^2 + uy(u)^2
lapu(u)  = L u + u L

-- 1. Tikhonov (H1): smooths noise, blurs sharp edges
tikhonov  = @[u: [N, N]] fid2(u) + lam_h1 * sum(g2(u))

-- 2. Biharmonic (H2): preserves linear ramps, rings at step edges
laplacian = @[u: [N, N]] fid2(u) + lam_h2 * sum(lapu(u)^2)

-- 3. Isotropic Total Variation (ROF): sharp edges, staircases on ramps
tv        = @[u: [N, N]] fid2(u) + lam_tv * sum(sqrt(g2(u) + eps))

-- 4. Huber-TV: sharp edges without staircasing on smooth ramps
huber_tv  = @[u: [N, N]] fid2(u) + lam_tv * sum(h)
  where r = sqrt(g2(u) + eps)
        h = (r <= delta) * (r^2 / (2 delta)) + (r > delta) * (r - 0.5 delta)

-- 5. Robust L1-TV: TV with L1 data fidelity, immune to impulse outliers
l1_tv     = @[u: [N, N]] fid1(u) + lam_l1 * sum(sqrt(g2(u) + eps))

tikhonov  via lbfgs start u: y
laplacian via lbfgs start u: y
tv        via lbfgs start u: y
huber_tv  via lbfgs start u: y
l1_tv     via lbfgs start u: y

-- plotting code follows
:panel clean ; ; ; bare
:add image clean ; origin=upper, cmap=viridis, range=0..1
:panel noisy ; ; ; bare
:add image y ; origin=upper, cmap=viridis, range=0..1
:panel Tikhonov blurs edges ; ; ; bare
tikhonov
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel Laplacian rings ; ; ; bare
laplacian
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel total variation ; ; ; bare
tv
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel L1 total variation ; ; ; bare
l1_tv
:add image u ; origin=upper, cmap=viridis, range=0..1
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=denoise)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`tikhonov.u`** -- tikhonov.u  [solve tikhonov]: 48x48

<img src="artifact-0-tikhonov.u.png" width="560">

**`laplacian.u`** -- laplacian.u  [solve laplacian]: 48x48

<img src="artifact-1-laplacian.u.png" width="560">

**`tv.u`** -- tv.u  [solve tv]: 48x48

<img src="artifact-2-tv.u.png" width="560">

**`l1_tv.u`** -- l1_tv.u  [solve l1_tv]: 48x48

<img src="artifact-3-l1_tv.u.png" width="560">

