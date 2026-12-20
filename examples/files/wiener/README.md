# wiener

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/wiener/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/wiener/wiener.png" width="440"> |

*default chose `hedge` -- 'h' is the selection's first unknown*  
*argmin hedge: objective 0.000222876 via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin hedge: objective 0.000222876 via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200), no convergence verdict (fixed budget)

<img src="view-0.png" width="640">

```math
\min_{h,\,c}\ \mathbb E\Big[\big((S_T-K)^+-\,c-\textstyle\sum_t h(t,S_t)\,(S_{t+1}-S_t)\big)^2\Big],\qquad S_{t+1}=S_t\,(1+\sigma\sqrt{\Delta t}\,z_t)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Hedging a call option, with no formula in sight. The unknown is a whole
-- trading strategy h(t, moneyness) plus a premium c; the objective is the
-- variance of the hedged book over the Wiener process: sell the option,
-- collect c, trade h, square what is left at expiry. The minimiser of
-- that variance is the Black-Scholes delta, and the premium is the
-- Black-Scholes price -- found here from sampled paths alone.
--
-- Data: T (rebalancing steps) and zs (a zero vector of length T).

-- math: \min_{h,\,c}\ \mathbb E\Big[\big((S_T-K)^+-\,c-\textstyle\sum_t h(t,S_t)\,(S_{t+1}-S_t)\big)^2\Big],\qquad S_{t+1}=S_t\,(1+\sigma\sqrt{\Delta t}\,z_t)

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
-- a sampled variance offers no verdict: the payoff kink (max) defeats
-- the gradient test, so the schedule explores (adam), polishes the
-- fixed-noise objective (lbfgs), then holds under fresh noise -- and
-- run.py pins the VALUES (premium, delta) against the formula
hedge via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200) disc h: cheb(8, 8) samples 2048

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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=wiener)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`hedge.h`** -- hedge.h  [solve hedge, NOT converged]: 161x161

<img src="artifact-0-hedge.h.png" width="560">

**`hedge.c`** -- hedge.c  [solve hedge, NOT converged] = 0.0795700668

