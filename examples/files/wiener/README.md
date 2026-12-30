# wiener

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/wiener/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/wiener/wiener.png" width="440"> |

*solved `hedge`; the program's own `picture` definition drew it*  
*argmin hedge: objective 0.000222876 via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin hedge: objective 0.000222876 via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200), no convergence verdict (fixed budget)

<img src="view-0.png" width="640">

```math
\min_{h,\,c}\ \mathbb E_{z\sim\mathcal N(0,1)}\Big[\big((S_T-K)^+-\,c-\textstyle\sum_t h(t\,\Delta t,\,m(S_t))\,(S_{t+1}-S_t)\big)^2\Big],\qquad S_{t+1}=S_t\,(1+\sigma\sqrt{\Delta t}\,z_t),\ S_0=1,\quad m(s)=\tfrac{\ln s+1}{2}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
T  = 32
zs[t: 0..T-1] = 0

dt  = 1 / T
sig = 0.2
K   = 1

hedge = @[h: (R, R) -> R, c: R] E[z ~ N(zs, 1)]
          (max(S[T] - K, 0) - c - +[t: 0..T-1] h(t * dt, m(S[t])) * (S[t+1] - S[t]))^2
  where S[t: 0..T] = S[t-1] * (1 + sig * sqrt(dt) * z[t-1]),
        S[0] = 1,
        m(s) = (log(s) + 1) / 2
hedge via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200) disc h: cheb(8, 8) samples 2048

-- xaxis: spot price, halfway to expiry
picture[i: 0..120] = h(0.5, (log(0.8 + 0.4 * i / 120) + 1) / 2)
picture_x[i: 0..120] = 0.8 + 0.4 * i / 120

-- plotting code follows
hedge
bs(t, s) = (1 + erf((log(s) + 0.5 sig^2 (1 - t)) / (sig sqrt(1 - t)) / sqrt(2))) / 2
hg(t, s) = h(t, (log(s) + 1) / 2)
:panel the learned hedge is the delta no one wrote down ; spot ; units held
:add curve bs(0.25, s) ; s=0.78..1.28 ; dashed, color=gray, as Black-Scholes delta
:add curve bs(0.5, s) ; s=0.78..1.28 ; dashed, color=gray
:add curve bs(0.75, s) ; s=0.78..1.28 ; dashed, color=gray
:add curve hg(0.25, s) ; s=0.78..1.28 ; color=#9bc1d4, as t = 0.25
:add curve hg(0.5, s) ; s=0.78..1.28 ; color=#4a8bab, as t = 0.5
:add curve hg(0.75, s) ; s=0.78..1.28 ; color=#1d3557, as t = 0.75
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=wiener)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`hedge.h`** -- hedge.h  [solve hedge, NOT converged]: 161x161

<img src="artifact-0-hedge.h.png" width="560">

**`hedge.c`** -- hedge.c  [solve hedge, NOT converged] = 0.0795700668

