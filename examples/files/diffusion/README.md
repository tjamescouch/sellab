# diffusion

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/diffusion/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/diffusion/diffusion.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 0.10325 via adam(0.003, 2000), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

1 panels

<img src="view-0.png" width="640">

```math
\min_{\theta}\ \mathbb E_{(x_t,\,t),\,\varepsilon}\ \tfrac{1}{D}\big\|\varepsilon_\theta(x_t,t)-\varepsilon\big\|^2
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use diffusion
Xin : [N, Din]
Yeps : [N, Dout]
Dtr = data(Xin, Yeps)

lin(n, m) ? W[m, n], b[m] = \x. W x + b
res(d) ? W1[d, d], b1[d], W2[d, d], b2[d] = \x. x + W2 relu(W1 x + b1) + b2

net = lin(Din, 128) >> res(128) >> res(128) >> lin(128, Dout)

fit = @ E[(x, y) ~ Dtr] sum((net(x) - y)^2) / Dout
fit via adam(0.003, 2000) batch 128

beta[t: 0..40] = 0.0001 + 0.2499 * t / 39
left[t: 0..40] = left[t-1] * (1 - beta[t])
left[0] = 1 - beta[0]
told(Z, t)[c: 0..3] = concat(Z[c], [t / 39, sin(pi * t / 39), cos(pi * t / 39), sin(2 pi * t / 39), (c = 0) * 1.0, (c = 1) * 1.0, (c = 2) * 1.0, (c = 3) * 1.0])
guess(Z, t)[c: 0..3] = net(told(Z, t)[c])
back(Z, e, t) = sqrt(left[t-1] / left[t]) * (Z - sqrt(1 - left[t]) * e) + sqrt(1 - left[t-1]) * e
sprite[k: 0..39] = back(sprite[k-1], guess(sprite[k-1], 40 - k), 40 - k)
sprite[0] = Yeps[0..3]
picture[r: 0..15, q: 0..15] = sprite[39, 2 * floor((15 - r) / 8) + floor(q / 8)][8 * mod(15 - r, 8) + mod(q, 8)]

-- plotting code follows
:dark
fit
bt[t: 0..39] = 0.0001 + 0.2499 * t / 39
ab[t: 0..39] = exp(+[s: 0..39] select(s <= t, log(1 - bt[s]), 0.0))
hs(a, b, c) = mod(abs(sin(12.9898 * a + 78.233 * b + 37.719 * c + 1) * 43758.5453), 1)
nz(c, n)[i: 0..63] = sqrt(0 - 2 * log(hs(i, n, c) * 0.999998 + 0.000001)) * cos(2 * pi * hs(i, n, c + 10))
inp(x, t, c)[i: 0..71] = select(i < 64, x[min(i, 63)], select(i < 65, t / 39, select(i < 66, sin(pi * t / 39), select(i < 67, cos(pi * t / 39), select(i < 68, sin(2 * pi * t / 39), select(abs(i - 68 - c) < 0.5, 1.0, 0.0))))))
back(x, t, c, n) = (x - bt[t] / sqrt(1 - ab[t]) * net(inp(x, t, c))) / sqrt(1 - bt[t]) + select(t > 0, sqrt(bt[t]), 0.0) * nz(c, n)
each(X, n)[c: 0..3] = back(X[c], min(39, 40 - n), c, n)
start[c: 0..3] = nz(c, 0)
gen[n: 0..40] = each(gen[n-1], n)
gen[0] = start
seen[k: 0..5] = min(40, floor(8.2 * k))
sheet[i: 0..35, j: 0..53] = select((mod(i, 9) < 8) * (mod(j, 9) < 8) > 0, gen[seen[floor(j / 9)], floor(i / 9), min(mod(i, 9), 7) * 8 + min(mod(j, 9), 7)], 0.0 - 1.2)
:panel from noise to a plus, a cross, a box and a ring, one row each ; denoising, left to right ; ; bare
:add image sheet ; origin=upper, cmap=magma, range=-1.2..1.2
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=diffusion)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.lin0.W`** -- fit.lin0.W  [solve fit, NOT converged]: 128x72

<img src="artifact-0-fit.lin0.W.png" width="560">

**`fit.lin0.b`** -- fit.lin0.b  [solve fit, NOT converged]: 128 points

<img src="artifact-1-fit.lin0.b.png" width="560">

**`fit.res0.W2`** -- fit.res0.W2  [solve fit, NOT converged]: 128x128

<img src="artifact-2-fit.res0.W2.png" width="560">

**`fit.res0.W1`** -- fit.res0.W1  [solve fit, NOT converged]: 128x128

<img src="artifact-3-fit.res0.W1.png" width="560">

**`fit.res0.b1`** -- fit.res0.b1  [solve fit, NOT converged]: 128 points

<img src="artifact-4-fit.res0.b1.png" width="560">

**`fit.res0.b2`** -- fit.res0.b2  [solve fit, NOT converged]: 128 points

<img src="artifact-5-fit.res0.b2.png" width="560">

**`fit.res1.W2`** -- fit.res1.W2  [solve fit, NOT converged]: 128x128

<img src="artifact-6-fit.res1.W2.png" width="560">

**`fit.res1.W1`** -- fit.res1.W1  [solve fit, NOT converged]: 128x128

<img src="artifact-7-fit.res1.W1.png" width="560">

**`... 8 more`** -- artifact walk truncated

