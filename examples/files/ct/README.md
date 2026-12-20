# ct

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/ct/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/ct/ct.png" width="440"> |

*default chose `ridge` -- 'x' is the only drawable value in the witness*  
*argmin ridge: objective 6.60092 via newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin ridge: objective 6.60092 via newton, converged

<img src="view-0.png" width="640">

```sel
:resid ridge
```

proj(x) - p: 2130 values, median -0.00562, middle half -0.0319 to 0.00783, RMS 0.0418, 13 outliers; the mean is off zero by 19.1 standard errors

<img src="view-1.png" width="640">

```math
\min_{x}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\tfrac{\lambda_2}{2}\|x\|^2\qquad\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\lambda_{\mathrm{TV}}\mathrm{TV}_\epsilon(x),\qquad p=-\log(I/I_0),\ \ w=I/I_0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use ct
-- Computed tomography: recover the attenuation map mu from photon counts.
--
-- Data: counts I [V, T] (view v, detector bin t), counts per ray I0, angles
-- th [V], detector offsets s [T], pixel centres c [m], penalties l2 and ltv.

-- Beer-Lambert: the log turns counts into line integrals
-- math: \min_{x}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\tfrac{\lambda_2}{2}\|x\|^2\qquad\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\lambda_{\mathrm{TV}}\mathrm{TV}_\epsilon(x),\qquad p=-\log(I/I_0),\ \ w=I/I_0

p       = -log(I / I0)

-- The Radon transform on a pixel grid. Pixel (i, j) lands on the detector at
-- c[j] cos(th) + c[i] sin(th) and is shared linearly between its two bins.
A[v, t, i, j] = max(0, 1 - abs(c[j] cos(th[v]) + c[i] sin(th[v]) - s[t]))
proj(x)[v, t] = A[v, t, i, j] x[i, j]               -- forward projection
back(q)[i, j] = (pi / V) A[v, t, i, j] q[v, t]      -- backprojection (the adjoint)

-- Filtered backprojection: no selection, just the closed form.
-- H is the ramp |w| as a convolution: 1/4 at lag 0, -1/(pi n)^2 at odd lags n.
H[t, r] = h(abs(s[t] - s[r]))
h(n)    = (n = 0) * 0.25 - (sin(pi n / 2) / (pi max(n, 1)))^2
blur    = back(p)                                   -- without the ramp
fbp     = back(p H)                                 -- with it

-- The same inversion as a selection; each line is one edit from the last
fid(x)  = 0.5 sum(I / I0 * (proj(x) - p)^2)         -- a ray's weight is its count
tv(x)   = +[i: 0..m-2, j: 0..m-2]
          sqrt((x[i+1, j] - x[i, j])^2 + (x[i, j+1] - x[i, j])^2 + eps)

ridge   = @[x: [m, m]]      fid(x) + 0.5 l2 sum(x^2)
tvct    = @[x: [m, m] >= 0] fid(x) + ltv tv(x)

ridge via newton
tvct  via lbfgs

-- plotting code follows
tvct
:panel backprojection, no ramp ; ; ; bare
:add image blur ; cmap=gray, origin=upper
:panel filtered backprojection ; ; ; bare
:add image fbp ; cmap=gray, origin=upper
:panel argmin, total variation ; ; ; bare
:add image x ; cmap=gray, origin=upper
ridge
:panel argmin, ridge ; ; ; bare
:add image x ; cmap=gray, origin=upper
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=ct)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`ridge.x`** -- ridge.x  [solve ridge]: 48x48

<img src="artifact-0-ridge.x.png" width="560">

**`tvct.x`** -- tvct.x  [solve tvct]: 48x48

<img src="artifact-1-tvct.x.png" width="560">

**`data.I`** -- data.I  [data]: 30x71

<img src="artifact-2-data.I.png" width="560">

**`data.I0`** -- data.I0  [data] = 5000

**`data.th`** -- data.th  [data]: 30 points

<img src="artifact-4-data.th.png" width="560">

**`data.s`** -- data.s  [data]: 71 points

<img src="artifact-5-data.s.png" width="560">

**`data.c`** -- data.c  [data]: 48 points

<img src="artifact-6-data.c.png" width="560">

**`data.m`** -- data.m  [data] = 48

**`... 4 more`** -- artifact walk truncated

