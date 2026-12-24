# pll

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/pll/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/pll/pll.png" width="440"> |

*solved `tune`; the program's own `picture` definition drew it*  
*argmin tune: objective 0.0399526 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

```sel
:landscape tune ; 0.02..0.6, 0..0.02
```

nothing lower than the answer in this window

<img src="view-0.png" width="640">

```math
\min_{k\ge0}\ \frac1T\sum_t(\theta_t-\phi_t)^2,\qquad \phi_{t+1}=\phi_t+\omega_t+k_0\sin(\theta_t+n_t-\phi_t),\quad \omega_{t+1}=\omega_t+k_1\sin(\theta_t+n_t-\phi_t)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use pll
T = 400
th[t: 0..T] = 0.8 + 0.05 * t

e(kp, ki) = err
  where ph[t: 0..T] = ph[t-1] + om[t-1] + kp * sin(th[t-1] + nz[t-1] - ph[t-1])
        om[t: 0..T] = om[t-1] + ki * sin(th[t-1] + nz[t-1] - ph[t-1])
        ph[0] = 0
        om[0] = 0
        err[t] = th[t] - ph[t]

tune = @[k: [2] >= 0] (+[t] e(k[0], k[1])[t]^2) / T
tune via lbfgs start k: k0

picture = e(k[0], k[1])
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=pll)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`tune.k`** -- tune.k  [solve tune]: 2 points

<img src="artifact-0-tune.k.png" width="560">

**`data.nz`** -- data.nz  [data]: 401 points

<img src="artifact-1-data.nz.png" width="560">

**`data.k0`** -- data.k0  [data]: 2 points

<img src="artifact-2-data.k0.png" width="560">

