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
\begin{aligned}
U_t&=U_{t-1}+dt\,\big(D_u\,\Delta U_{t-1}-U_{t-1}V_{t-1}^2+f\,(1-U_{t-1})\big),\qquad\Delta U=A\,U+U A \\
V_t&=V_{t-1}+dt\,\big(D_v\,\Delta V_{t-1}+U_{t-1}V_{t-1}^2-(f+k)\,V_{t-1}\big) \\
\mathrm{fit}&=\arg\min_{f,k\ge0}\ \sum_{ij}\Big(\big(U^{f,k}_{W}-U_{T_0+W}\big)_{ij}^2+\big(V^{f,k}_{W}-V_{T_0+W}\big)_{ij}^2\Big),\qquad U^{f,k}_0=U_{T_0},\ \ V^{f,k}_0=V_{T_0}
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use turing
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=turing)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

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

