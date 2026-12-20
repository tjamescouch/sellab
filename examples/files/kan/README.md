# kan

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/kan/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/kan/kan.png" width="440"> |

*default chose `kan` -- nothing drawable in the witness*  
*argmin kan: objective 1.71974e-06 via lbfgs(8000), converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```sel
:resid kan
```

net(A, B, X) - y: 600 values, median 1.51e-05, middle half -0.000733 to 0.000823, RMS 0.00127, 1 outlier

<img src="view-1.png" width="640">

```math
\min_{A,B}\ \frac{1}{600}\sum_r\big(\mathrm{net}(A,B,X_r) - y_r\big)^2 + 10^{-9}\big(\lVert A\rVert^2+\lVert B\rVert^2\big),\qquad \mathrm{net} = \ell_B\circ\ell_A,\ \ \ell_C(x)_o = \textstyle\sum_{i,m} C_{oim}\,T_m(\tanh x_i)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A Kolmogorov-Arnold network: every edge is its own learnable function
-- (a Chebyshev series), and nodes only add. Trained on 600 samples of
-- exp(sin(pi x) + y^2) it recovers all three parts as readable curves.
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{A,B}\ \frac{1}{600}\sum_r\big(\mathrm{net}(A,B,X_r) - y_r\big)^2 + 10^{-9}\big(\lVert A\rVert^2+\lVert B\rVert^2\big),\qquad \mathrm{net} = \ell_B\circ\ell_A,\ \ \ell_C(x)_o = \textstyle\sum_{i,m} C_{oim}\,T_m(\tanh x_i)

cheb(m, s) = cos(m * acos1(s))
acos1(s) = atan2(sqrt(max(1 - s^2, 1e-12)), s)
layer(C, x)[b, o] = C[o, i, m] * T[b, i, m]
  where T[b: 0..len(x)-1, i: 0..len(C[0])-1, m: 0..len(C[0,0])-1] = cheb(m, tanh(x[b, i]))

-- learn exp(sin(pi x) + y^2) from 600 samples, without being told the parts
K = 9
X[r: 0..599, i: 0..1] = 2 * frac(sin(12.9898 * r + 78.233 * i + 1) * 43758.5453) - 1
frac(s) = s - floor(s)
y[r: 0..599] = exp(sin(pi * X[r, 0]) + X[r, 1]^2)
net(A, B, x) = layer(B, layer(A, x))[:, 0]
A0[o: 0..0, i: 0..1, m: 0..K-1] = 0.3 * cos(2 * m + 3 * i + 1) / (1 + m)
B0[o: 0..0, i: 0..0, m: 0..K-1] = 0.3 * cos(3 * m + 1) / (1 + m)
kan = @[A: [1, 2, K], B: [1, 1, K]] mean((net(A, B, X) - y)^2) + 1e-9 * (sum(A^2) + sum(B^2))
kan via lbfgs(8000) start A: A0, B: B0

-- plotting code follows
kan
edge(D, s) = +[m: 0..K-1] D[m] cheb(m, tanh(s))
gs[q: 0..100] = 2 * q / 100 - 1
sinfit = @[p: [2]] mean((edge(A[0, 0], gs) - p[0] sin(pi gs) - p[1])^2)
sqfit = @[q: [2]] mean((edge(A[0, 1], gs) - q[0] gs^2 - q[1])^2)
:panel inner edge of x ; x
:add curve edge(A[0, 0], s) ; s=-1..1 ; as learned
sinfit
:add curve p[0] sin(pi s) + p[1] ; s=-1..1 ; dashed, as best a sin(pi x) + b
:panel inner edge of y ; y
:add curve edge(A[0, 1], s) ; s=-1..1 ; as learned
sqfit
:add curve q[0] s^2 + q[1] ; s=-1..1 ; dashed, as best a y^2 + b
:panel outer edge, an exponential ; sum of the inner edges
:add curve edge(B[0, 0], s) ; s=1..2.6 ; as learned
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=kan)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`kan.A`** -- kan.A  [solve kan]: MPR, 1x2x9

<img src="artifact-0-kan.A.png" width="560">

**`kan.B`** -- kan.B  [solve kan]: MPR, 1x1x9

<img src="artifact-1-kan.B.png" width="560">

**`sinfit.p`** -- sinfit.p  [solve sinfit]: 2 points

<img src="artifact-2-sinfit.p.png" width="560">

**`sqfit.q`** -- sqfit.q  [solve sqfit]: 2 points

<img src="artifact-3-sqfit.q.png" width="560">

