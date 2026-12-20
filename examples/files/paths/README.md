# paths

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/paths/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/paths/paths.png" width="440"> |

*default chose `field` -- 'u' is the only drawable value in the witness*  
*argmax field: objective 62.0357 via lbfgs, converged, violation 2.6e-07*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmax field: objective 62.0357 via lbfgs, converged, violation 2.6e-07

<img src="view-0.png" width="640">

```math
V_k=\min\big(V_{k-1},\ c+\min_{\mathrm{nbrs}}V_{k-1}\big)\qquad\qquad\max_{v}\ \bar v\quad\text{s.t.}\quad v_i-v_j\le c\ \ (j\sim i)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use paths
-- Shortest paths as selections: the distance-to-goal field is one argmax,
-- and Dijkstra, A* and value iteration are fast ways of reaching it.
--
-- The problem: walk the 4-neighbour grid paying c[i, j] for every cell you
-- stand on except the goal. V[i, j] is the cheapest total from (i, j), so
-- V[goal] = 0 and V = c + min over neighbours of V.
--
-- Data: costs c [n, n], the goal (gi, gj), V0 (0 at the goal, big
-- elsewhere), iteration budget K.

-- Route 1: Bellman value iteration, a pure recurrence -- no selection.
-- Clamped indices make the border cell its own neighbour, which is harmless
-- under min; the scan reaches the exact fixed point and stays there.
-- math: V_k=\min\big(V_{k-1},\ c+\min_{\mathrm{nbrs}}V_{k-1}\big)\qquad\qquad\max_{v}\ \bar v\quad\text{s.t.}\quad v_i-v_j\le c\ \ (j\sim i)

near(W)[i: 0..n-1, j: 0..n-1] =
  min(min(W[max(i - 1, 0), j], W[min(i + 1, n - 1), j]),
      min(W[i, max(j - 1, 0)], W[i, min(j + 1, n - 1)]))
V[k: 0..K] = min(V[k-1], c + near(V[k-1]))
V[0] = V0
bell = V[K]

-- Route 2: the same field as one argmax. Raise every value as far as the
-- slack allows: u <= c + u[neighbour] in each direction. This is the
-- linear-programming dual of shortest path, and like a transport potential
-- the field is defined up to a constant -- the objective measures it
-- relative to the goal, and the optimum equals the Bellman fixed point.
up(W)[i: 0..n-1, j: 0..n-1] = W[max(i - 1, 0), j]
dn(W)[i: 0..n-1, j: 0..n-1] = W[min(i + 1, n - 1), j]
lf(W)[i: 0..n-1, j: 0..n-1] = W[i, max(j - 1, 0)]
rt(W)[i: 0..n-1, j: 0..n-1] = W[i, min(j + 1, n - 1)]
-- The potential is defined only up to a constant: the objective and every
-- slack row are invariant under u + const, and that exact null direction
-- lets the iterates drift to any magnitude with zero gradient. The mask M
-- (1 everywhere, 0 at the goal) removes the gauge freedom by construction:
-- the field the problem sees is v = u * M, whose goal entry IS zero, so
-- there is no equality for the multipliers to chase -- an augmented-
-- Lagrangian equality here settles at ~2e-6 on some platforms, just
-- outside tolerance. With the goal zeroed the feasible set is compact:
-- the slack rows chain every cell to it, so no cell can exceed the cost
-- of its path there.
field = @+[u: [n, n]] mean(v)
  st v - up(v) <= c, v - dn(v) <= c, v - lf(v) <= c, v - rt(v) <= c
  where v = u * M

-- The dual is piecewise linear: away from the optimum the objective has no
-- curvature for newton's quadratic model to see, and its first step from
-- the slack interior is unbounded. lbfgs is built for exactly this flat
-- geometry.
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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=paths)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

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

