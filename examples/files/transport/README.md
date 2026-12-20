# transport

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/transport/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/transport/transport.png" width="440"> |

*default chose `plan` -- 'f' is the selection's first unknown*  
*argmax plan: objective 0.128304 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmax plan: objective 0.128304 via lbfgs, converged

<img src="view-0.png" width="640">

```math
\max_{f,\,g}\ f^{ \top}a+g^{ \top}b-\epsilon\sum_{i,j}a_i\,b_j\,e^{(f_i+g_j-c_{ij})/\epsilon},\qquad c_{ij}=\|X_i-Y_j\|^2\quad\text{(entropic optimal transport, dual)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use transport
-- Entropic optimal transport, stated as the concave problem it is.
--
-- Two clouds of points with weights a and b (here: the glyphs "@" and
-- "lambda", the language's own argmin and lambda, n and m points from
-- run.py). The entropic plan is found through its dual: choose potentials
-- f and g to maximise
--
--     f . a + g . b - eps sum_ij a_i b_j exp((f_i + g_j - c_ij) / eps),
--
-- an unconstrained smooth concave problem over n + m numbers -- so L-BFGS
-- applies directly, where the primal (a distribution over n x m) would
-- need its simplex constraints. The plan P recovers from the solved duals,
-- and its row and column sums ARE the dual's gradient, so "gradient norm
-- 1e-9" in the witness literally means "the marginals match a and b".

-- math: \max_{f,\,g}\ f^{ \top}a+g^{ \top}b-\epsilon\sum_{i,j}a_i\,b_j\,e^{(f_i+g_j-c_{ij})/\epsilon},\qquad c_{ij}=\|X_i-Y_j\|^2\quad\text{(entropic optimal transport, dual)}

cost[i, j] = ||X[i] - Y[j]||^2

plan = @+[f: [n], g: [m]] f . a + g . b
         - eps (+[i] +[j] a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps))
plan via lbfgs

P[i, j] = a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps)
ot      = +[i] +[j] P[i, j] cost[i, j]        -- the transport cost itself

-- plotting code follows
plan
to[i: 0..n-1, d: 0..1] = (+[j: 0..m-1] P[i, j] Y[j, d]) / (+[j: 0..m-1] P[i, j])
:panel t = 0 ; ; ; bare, equal
:add points X colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.25 ; ; ; bare, equal
:add points 0.75 X + 0.25 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.5 ; ; ; bare, equal
:add points 0.5 X + 0.5 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.75 ; ; ; bare, equal
:add points 0.25 X + 0.75 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel t = 1 ; ; ; bare, equal
:add points to colored X[:, 0] ; size=6, cmap=coolwarm
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=transport)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`plan.f`** -- plan.f  [solve plan]: 2200 points

<img src="artifact-0-plan.f.png" width="560">

**`plan.g`** -- plan.g  [solve plan]: 1800 points

<img src="artifact-1-plan.g.png" width="560">

**`data.X`** -- data.X  [data]: 2200x2

<img src="artifact-2-data.X.png" width="560">

**`data.Y`** -- data.Y  [data]: 1800x2

<img src="artifact-3-data.Y.png" width="560">

**`data.a`** -- data.a  [data]: 2200 points

<img src="artifact-4-data.a.png" width="560">

**`data.b`** -- data.b  [data]: 1800 points

<img src="artifact-5-data.b.png" width="560">

**`data.eps`** -- data.eps  [data] = 0.01

**`data.n`** -- data.n  [data] = 2200

**`... 1 more`** -- artifact walk truncated

