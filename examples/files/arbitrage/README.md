# arbitrage

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/arbitrage/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/arbitrage/arbitrage.png" width="440"> |

*default chose `trade` -- 'x' is the only drawable value in the witness*  
*max trade: objective 0.00399736 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

max trade: objective 0.00399736 via lbfgs, converged

<img src="view-0.png" width="640">

```sel
:resid
```

16 of 36 inequalities tight

<img src="view-1.png" width="640">

```math
\max_{0\le x\le 1}\ \sum_{ij}(G_{ij}-1)\,x_{ij}\ \ \text{s.t.}\ \ \sum_i G_{ij}x_{ij}\ge\sum_i x_{ji}\qquad=\qquad\min_{p\ge 1}\ \sum_{ij}\big(G_{ij}\,p_j-p_i\big)_+
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Is there free money in a table of currency quotes? Two selections, one
-- question. `trade` looks for the best round trip. `fair` looks for prices
-- that explain every quote. No trade can earn more than `fair` leaves
-- unexplained, so when the two objectives meet, each proves the other.
--
-- Q[i, j] is how much j one unit of i buys, costs included. The quotes are
-- invented; EUR -> GBP is 0.5% too generous.

-- math: \max_{0\le x\le 1}\ \sum_{ij}(G_{ij}-1)\,x_{ij}\ \ \text{s.t.}\ \ \sum_i G_{ij}x_{ij}\ge\sum_i x_{ji}\qquad=\qquad\min_{p\ge 1}\ \sum_{ij}\big(G_{ij}\,p_j-p_i\big)_+

--    USD         EUR         GBP        JPY
Q = [[1.0,        0.908909,   0.787165,  149.194],     -- one USD buys
     [1.09978,    1.0,        0.870037,  164.081],     -- one EUR buys
     [1.26962,    1.14823,    1.0,       189.42],      -- one GBP buys
     [0.00669732, 0.00608725, 0.0052719, 1.0]]         -- one JPY buys

worth = [1, 1.10, 1.27, 0.0067]          -- rough dollar values, for units only
G[i, j] = (1 - (i = j)) Q[i, j] worth[j] / worth[i]     -- value kept per dollar traded

-- x[i, j]: dollars of i sold for j, at most one per pair. Nothing goes short.
o = [1, 1, 1, 1]
trade = ^[x: [4, 4]] +[i, j] (G[i, j] - 1) x[i, j]
  st o (G * x) - x o >= 0, x >= 0, x <= 1
trade via lbfgs

-- p[i] corrects worth[i]; s[i, j] is what quote (i, j) still gives away.
fair = @[p: [4], s: [4, 4]] +[i, j] s[i, j]
  st s >= gap, s >= 0, p >= 1
  where gap[i, j] = G[i, j] p[j] - p[i]
fair via lbfgs

-- plotting code follows
trade
at[i: 0..3, d: 0..1] = [[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]][i, d]
leg[e: 0..15, s: 0..1, d: 0..1] = at[floor(e / 4), d] + s * x[floor(e / 4), mod(e, 4)] * (at[mod(e, 4), d] - at[floor(e / 4), d])
:panel the trades that pay ; left: USD over JPY ; right: EUR over GBP ; equal
:add path leg ; color=#c1121f, width=3
:add points at ; size=500, color=#2a6f97
:panel dollars moved from one currency to another ; to: USD, EUR, GBP, JPY ; from
:add image x ; origin=upper, bar
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=arbitrage)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`trade.x`** -- trade.x  [solve trade]: 4x4

<img src="artifact-0-trade.x.png" width="560">

