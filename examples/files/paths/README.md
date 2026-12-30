# paths

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/paths/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/paths/paths.png" width="440"> |

*default chose `field`: u is the cost to the goal from every cell.*  
*argmax field: objective 62.0357 via lbfgs, converged, violation 2.6e-07*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmax field: objective 62.0357 via lbfgs, converged, violation 2.6e-07

<img src="view-0.png" width="640">

```math
V_k(i)=\min\big(V_{k-1}(i),\ c_i+\min_{j\sim i}V_{k-1}(j)\big)\qquad\qquad\max_{v}\ \bar v\quad\text{s.t.}\quad v_i-v_j\le c_i\ \ (j\sim i),\quad v_{\mathrm{goal}}=0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use paths
near(W)[i: 0..n-1, j: 0..n-1] =
  min(min(W[max(i - 1, 0), j], W[min(i + 1, n - 1), j]),
      min(W[i, max(j - 1, 0)], W[i, min(j + 1, n - 1)]))
V[k: 0..K] = min(V[k-1], c + near(V[k-1]))
V[0] = V0
bell = V[K]

up(W)[i: 0..n-1, j: 0..n-1] = W[max(i - 1, 0), j]
dn(W)[i: 0..n-1, j: 0..n-1] = W[min(i + 1, n - 1), j]
lf(W)[i: 0..n-1, j: 0..n-1] = W[i, max(j - 1, 0)]
rt(W)[i: 0..n-1, j: 0..n-1] = W[i, min(j + 1, n - 1)]
field = @+[u: [n, n]] mean(v)
  st v - up(v) <= c, v - dn(v) <= c, v - lf(v) <= c, v - rt(v) <= c
  where v = u * M

field via lbfgs

-- plotting code follows
field
:panel the cost of each cell ; ; ; bare
:add image c ; origin=upper, cmap=magma_r, range=0..6
:panel the cost to the goal, from the argmax ; ; ; bare
:add image u * M ; origin=upper
:add lines u * M ; levels=14, color=white
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=paths)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`field.u`** -- field.u  [solve field]: 32x32

<img src="artifact-0-field.u.png" width="560">

**`data.c`** -- data.c  [data]: 32x32

<img src="artifact-1-data.c.png" width="560">

**`data.V0`** -- data.V0  [data]: 32x32

<img src="artifact-2-data.V0.png" width="560">

**`data.M`** -- data.M  [data]: 32x32

<img src="artifact-3-data.M.png" width="560">

**`data.n`** -- data.n  [data] = 32

**`data.K`** -- data.K  [data] = 96

**`data.gi`** -- data.gi  [data] = 29

**`data.gj`** -- data.gj  [data] = 29

