# frontier

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/frontier/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/frontier/frontier.png" width="440"> |

*default chose `port`: w is the weights of the portfolio.*  
*argmin port: objective 0.0126981 via lbfgs, converged, violation 5.6e-10*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```math
\min_{w}\ w^{ \top}\Sigma\,w\quad\text{s.t.}\quad\textstyle\sum_i w_i=1,\ \ w^{ \top}\mu=r_t\qquad\qquad\max_{w}\ \frac{w^{ \top}\mu-r_f}{\sqrt{w^{ \top}\Sigma\,w}}\quad\text{s.t.}\quad\textstyle\sum_i w_i=1
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use frontier
port = @[w: [N]] w . (S w)
  st +[i] w[i] = 1, w . mu = rt
port via lbfgs

long = @[w: [N] >= 0] w . (S w)
  st +[i] w[i] = 1, w . mu = rt
long via lbfgs

sharpe = @+[w: [N]] (w . mu - rf) / sqrt(w . (S w))
  st +[i] w[i] = 1
sharpe via lbfgs

-- plotting code follows
:panel every point is its own argmin ; volatility (% a year) ; expected return (% a year)
:add follow port rt=0..0.36 (19) plot [100 sqrt(w . (S w)), 100 (w . mu)] ; path, as efficient frontier
:add follow long rt=0..0.11 (12) plot [100 sqrt(w . (S w)), 100 (w . mu)] ; path, as long-only
one[i: 0..N-1, c: 0..1] = 100 select(c, mu[i], sqrt(S[i, i]))
:add points one ; size=26, color=gray, as single assets
ev[i: 0..N-1] = 1 / N
:start w = ev
sharpe
:add points [[100 sqrt(w . (S w)), 100 (w . mu)]] ; size=110, as best return for its risk
:panel who is held, long-only ; target return ; weight
:add follow long rt=0..0.11 (12) plot w ; as A0, A1, A2, A3, A4, A5, A6, A7
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=frontier)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`port.w`** -- port.w  [solve port]: 8 points

<img src="artifact-0-port.w.png" width="560">

**`long.w`** -- long.w  [solve long]: 8 points

<img src="artifact-1-long.w.png" width="560">

**`sharpe.w`** -- sharpe.w  [solve sharpe]: 8 points

<img src="artifact-2-sharpe.w.png" width="560">

**`data.N`** -- data.N  [data] = 8

**`data.mu`** -- data.mu  [data]: 8 points

<img src="artifact-4-data.mu.png" width="560">

**`data.S`** -- data.S  [data]: 8x8

<img src="artifact-5-data.S.png" width="560">

**`data.rt`** -- data.rt  [data] = 0.11

**`data.rf`** -- data.rf  [data] = 0.02

