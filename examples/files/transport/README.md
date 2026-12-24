# transport

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/transport/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/transport/transport.png" width="440"> |

*solved `plan`; the program's own `picture` definition drew it*  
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
cost[i, j] = ||X[i] - Y[j]||^2

plan = @+[f: [n], g: [m]] f . a + g . b
         - eps (+[i] +[j] a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps))
plan via lbfgs

P[i, j] = a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps)
ot      = +[i] +[j] P[i, j] cost[i, j]

halfway[i] = 0.5 X[i] + 0.5 (+[j] P[i, j] Y[j]) / (+[j] P[i, j])
picture[r: 0..80, c: 0..80] = +[i] a[i] exp(-((halfway[i, 0] - (c / 40 - 1))^2 + (halfway[i, 1] - (r / 40 - 1))^2) / 0.0008)

-- plotting code follows
:dark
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=transport)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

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

