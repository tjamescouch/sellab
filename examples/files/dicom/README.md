# dicom

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/dicom/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/dicom/dicom.png" width="440"> |

*default chose `ridge`: x is the reconstructed slice.*  
*argmin ridge: objective 14.6476 via newton, converged*

```math
\min_{x}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\tfrac{\lambda_2}{2}\|x\|^2\qquad\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\lambda_{\mathrm{TV}}\mathrm{TV}_\epsilon(x),\qquad p=-\log(I/I_0),\ \ w=I/I_0
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use dicom
p       = -log(I / I0)

A[v, t, i, j] = max(0, 1 - abs(c[j] cos(th[v]) + c[i] sin(th[v]) - s[t]))
proj(x)[v, t] = A[v, t, i, j] x[i, j]
back(q)[i, j] = (pi / V) A[v, t, i, j] q[v, t]

H[t, r] = h(abs(s[t] - s[r]))
h(n)    = (n = 0) * 0.25 - (sin(pi n / 2) / (pi max(n, 1)))^2
blur    = back(p)
fbp     = back(p H)

fid(x)  = 0.5 sum(I / I0 * (proj(x) - p)^2)
tv(x)   = +[i: 0..m-2, j: 0..m-2]
          sqrt((x[i+1, j] - x[i, j])^2 + (x[i, j+1] - x[i, j])^2 + eps)

ridge   = @[x: [m, m]]      fid(x) + 0.5 l2 sum(x^2)
tvct    = @[x: [m, m] >= 0] fid(x) + ltv tv(x)

ridge via newton
tvct  via lbfgs
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=dicom)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`ridge.x`** -- ridge.x  [solve ridge]: 64x64

<img src="artifact-0-ridge.x.png" width="560">

**`data.I`** -- data.I  [data]: 90x95

<img src="artifact-1-data.I.png" width="560">

**`data.I0`** -- data.I0  [data] = 20000

**`data.th`** -- data.th  [data]: 90 points

<img src="artifact-3-data.th.png" width="560">

**`data.s`** -- data.s  [data]: 95 points

<img src="artifact-4-data.s.png" width="560">

**`data.c`** -- data.c  [data]: 64 points

<img src="artifact-5-data.c.png" width="560">

**`data.m`** -- data.m  [data] = 64

**`data.V`** -- data.V  [data] = 90

**`... 3 more`** -- artifact walk truncated

