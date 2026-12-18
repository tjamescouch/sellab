# diffusion

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/diffusion/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/diffusion/diffusion.png" width="440"> |

*default chose `fit` -- 'lin0.W' is the selection's first unknown*  
*argmin fit: objective 0.10325 via adam(0.003, 2000), no convergence verdict (fixed budget)*

```math
\min_{\theta}\ \mathbb E_{(x_t,\,t),\,\varepsilon}\ \tfrac{1}{D}\big\|\varepsilon_\theta(x_t,t)-\varepsilon\big\|^2
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use diffusion
-- Class-conditional denoising diffusion (DDPM) denoiser in pure SEL.
-- Input x = [noisy_signal (64), time_features (4), class_onehot (4)] (72 dims)
-- Target y = true Gaussian noise epsilon (64 dims)
--
-- Used for both:
--   1. 8x8 pixel-space sprite diffusion (+, x, box, ring)
--   2. 32x32 spectral-space (top 8x8 2D DCT coefficients) diffusion
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{\theta}\ \mathbb E_{(x_t,\,t),\,\varepsilon}\ \tfrac{1}{D}\big\|\varepsilon_\theta(x_t,t)-\varepsilon\big\|^2

Xin : [N, Din]
Yeps : [N, Dout]
Dtr = data(Xin, Yeps)

lin(n, m) ? W[m, n], b[m] = \x. W x + b
res(d) ? W1[d, d], b1[d], W2[d, d], b2[d] = \x. x + W2 relu(W1 x + b1) + b2

net = lin(Din, 128) >> res(128) >> res(128) >> lin(128, Dout)

fit = @ E[(x, y) ~ Dtr] sum((net(x) - y)^2) / Dout
fit via adam(0.003, 2000) batch 128
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=diffusion)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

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

