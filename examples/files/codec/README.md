# codec

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/codec/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/codec/codec.png" width="440"> |

*default chose `elbo` -- 'enc0.W2' is the selection's first unknown*  
*argmin elbo: objective 621.721 via adam(0.002, 12000), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

2 panels

<img src="view-0.png" width="640">

```math
\min_{\theta,\phi}\ \mathbb E_{x,\,\varepsilon}\Big[\tfrac{1}{2\sigma^2}\big\|g_\theta(z)-x\big\|^2+\sum_i\mathrm{KL}\big(\mathcal N(\mu_i,\sigma_i)\,\big\|\,\mathcal N(0,1)\big)\Big],\qquad z=\mu_\phi(x)+\sigma_\phi(x)\,\varepsilon
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use codec
-- A tiny image codec: a VAE trained on the 32x32 patches of one image, so
-- the whole model is part of the compressed file, tuned to that image.
--
-- The ELBO is four lines. Each training row pairs a centred patch x with a
-- fixed noise vector e (the sample-average approximation the runtime uses
-- everywhere), so the reparameterised z = mu + sd * e is deterministic and
-- any solver applies; KL(N, N) is the closed form.
--
-- Data: patches X [R, D] (mean removed), noise Ns [R, K], observation
-- variance s2 (the rate-distortion knob: recon error is weighed 1/(2 s2)
-- against the KL).

-- math: \min_{\theta,\phi}\ \mathbb E_{x,\,\varepsilon}\Big[\tfrac{1}{2\sigma^2}\big\|g_\theta(z)-x\big\|^2+\sum_i\mathrm{KL}\big(\mathcal N(\mu_i,\sigma_i)\,\big\|\,\mathcal N(0,1)\big)\Big],\qquad z=\mu_\phi(x)+\sigma_\phi(x)\,\varepsilon

X : [R, D]
Ns : [R, K]
Dtr = data(X, Ns)

enc(d, h, k2) ? W1[h, d], b1[h], W2[k2, h], b2[k2] = \x. W2 tanh(W1 x + b1) + b2
dec(k, h, d) ? V1[h, k], c1[h], V2[d, h], c2[d] = \z. V2 tanh(V1 z + c1) + c2
f = enc(D, Hh, 2 K)
g = dec(K, Hh, D)

elbo = @ E[(x, e) ~ Dtr] (sum((g(z) - x)^2) / (2 s2)
                          + +[i: 0..K-1] KL(N(mu[i], sd[i]), N(0, 1)))
  where u = f(x)
        mu = u[0..K-1]
        sd = exp(u[K..2 K - 1] / 2)
        z = mu + sd * e
elbo via adam(0.002, 12000) batch 128 measure 512 warmup 200

-- plotting code follows
elbo
:data e1=elbo.enc0.W1
:data e2=elbo.enc0.b1
:data e3=elbo.enc0.W2
:data e4=elbo.enc0.b2
:data d1=elbo.dec0.V1
:data d2=elbo.dec0.c1
:data d3=elbo.dec0.V2
:data d4=elbo.dec0.c2
cd(x) = (e3 tanh(e1 x + e2) + e4)[0..K-1]
rb(x) = d3 tanh(d1 cd(x) + d2) + d4
pt[a: 0..17, b: 0..15] = X[2 * a * 31 + 2 * b]
rp[a: 0..17, b: 0..15] = rb(pt[a, b])
was[i: 0..575, j: 0..511] = pt[floor(i / 32), floor(j / 32), mod(i, 32) * 32 + mod(j, 32)]
now[i: 0..575, j: 0..511] = rp[floor(i / 32), floor(j / 32), mod(i, 32) * 32 + mod(j, 32)]
:panel the image, each patch less its mean ; ; ; bare
:add image was ; origin=upper, cmap=gray, range=-0.4..0.4
:panel rebuilt from 16 numbers a patch ; ; ; bare
:add image now ; origin=upper, cmap=gray, range=-0.4..0.4
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=codec)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`elbo.enc0.W2`** -- elbo.enc0.W2  [solve elbo, NOT converged]: 32x96

<img src="artifact-0-elbo.enc0.W2.png" width="560">

**`elbo.enc0.W1`** -- elbo.enc0.W1  [solve elbo, NOT converged]: 96x1024

<img src="artifact-1-elbo.enc0.W1.png" width="560">

**`elbo.enc0.b1`** -- elbo.enc0.b1  [solve elbo, NOT converged]: 96 points

<img src="artifact-2-elbo.enc0.b1.png" width="560">

**`elbo.enc0.b2`** -- elbo.enc0.b2  [solve elbo, NOT converged]: 32 points

<img src="artifact-3-elbo.enc0.b2.png" width="560">

**`elbo.dec0.V2`** -- elbo.dec0.V2  [solve elbo, NOT converged]: 1024x96

<img src="artifact-4-elbo.dec0.V2.png" width="560">

**`elbo.dec0.V1`** -- elbo.dec0.V1  [solve elbo, NOT converged]: 96x16

<img src="artifact-5-elbo.dec0.V1.png" width="560">

**`elbo.dec0.c1`** -- elbo.dec0.c1  [solve elbo, NOT converged]: 96 points

<img src="artifact-6-elbo.dec0.c1.png" width="560">

**`elbo.dec0.c2`** -- elbo.dec0.c2  [solve elbo, NOT converged]: 1024 points

<img src="artifact-7-elbo.dec0.c2.png" width="560">

**`... 15 more`** -- artifact walk truncated

