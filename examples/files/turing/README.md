# turing

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/turing/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/turing/turing.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 1.12695e-20 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 panels

<img src="view-0.png" width="640">

```math
u_t=D_u\Delta u-uv^2+f(1-u),\quad v_t=D_v\Delta v+uv^2-(f{+}k)v;\qquad\min_{f,k\ge0}\ \sum_{ij}\big(u^{f,k}-u\big)^2+\big(v^{f,k}-v\big)^2\ \ \text{at }t=T_0{+}W
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use turing
-- Gray-Scott reaction-diffusion: Turing patterns from two coupled
-- recurrences, and the inverse problem solved through them.
--
-- Two chemicals on a periodic grid. U feeds in at rate f and is eaten by
-- V (the reaction U + 2V -> 3V); V decays at rate f + k. The whole
-- simulation is the two recurrences below -- the Laplacian is the matrix A
-- (the periodic second difference, built right here: mod wraps the
-- off-diagonals around the torus) applied on each side, and the T steps
-- run as one scan.
--
-- fit is the inverse problem: given the pattern at step T0 and the pattern
-- W steps later, recover the feed and kill rates by differentiating
-- straight through the W-step rollout.

-- math: u_t=D_u\Delta u-uv^2+f(1-u),\quad v_t=D_v\Delta v+uv^2-(f{+}k)v;\qquad\min_{f,k\ge0}\ \sum_{ij}\big(u^{f,k}-u\big)^2+\big(v^{f,k}-v\big)^2\ \ \text{at }t=T_0{+}W

A[i: 0..n-1, j: 0..n-1] = (j = mod(i + 1, n)) * 1.0 + (j = mod(i - 1, n)) - 2 (i = j)

U[t: 0..T] = U[t-1] + dt (Du (A U[t-1] + U[t-1] A) - U[t-1] * V[t-1]^2 + f (1 - U[t-1]))
V[t: 0..T] = V[t-1] + dt (Dv (A V[t-1] + V[t-1] A) + U[t-1] * V[t-1]^2 - (f + k) V[t-1])
U[0] = U0
V[0] = V0

fit = @[th: [2] >= 0] +[i] +[j] ((Uf[W, i, j] - U[T0 + W, i, j])^2
                                 + (Vf[W, i, j] - V[T0 + W, i, j])^2)
  where Uf[t: 0..W] = Uf[t-1] + dt (Du (A Uf[t-1] + Uf[t-1] A) - Uf[t-1] * Vf[t-1]^2 + th[0] (1 - Uf[t-1]))
        Vf[t: 0..W] = Vf[t-1] + dt (Dv (A Vf[t-1] + Vf[t-1] A) + Uf[t-1] * Vf[t-1]^2 - (th[0] + th[1]) Vf[t-1])
        Uf[0] = U[T0]
        Vf[0] = V[T0]
fit via lbfgs start th: th0

-- the picture: the pattern the scan ends on
picture = V[T]

-- plotting code follows
:dark
:panel after 500 steps ; ; ; bare
:add image V[500]
:panel 1500 ; ; ; bare
:add image V[1500]
:panel 2500 ; ; ; bare
:add image V[2500]
:panel 3500 ; ; ; bare
:add image V[T]
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=turing)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.th`** -- fit.th  [solve fit]: 2 points

<img src="artifact-0-fit.th.png" width="560">

**`data.n`** -- data.n  [data] = 128

**`data.U0`** -- data.U0  [data]: 128x128

<img src="artifact-2-data.U0.png" width="560">

**`data.V0`** -- data.V0  [data]: 128x128

<img src="artifact-3-data.V0.png" width="560">

**`data.dt`** -- data.dt  [data] = 1

**`data.Du`** -- data.Du  [data] = 0.16

**`data.Dv`** -- data.Dv  [data] = 0.08

**`data.f`** -- data.f  [data] = 0.0367

**`... 5 more`** -- artifact walk truncated

