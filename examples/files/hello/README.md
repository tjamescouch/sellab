# hello

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/hello/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/hello/hello.png" width="440"> |

*default chose `fit` -- 'bigram0.Wt' is the only drawable value in the witness*  
*argmin fit: objective 2.46133 via adam(0.05, 3000), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

1 panels

<img src="view-0.png" width="640">

```math
\min_{W}\ \mathbb{E}_{(c,\,c')\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(W_{c},\,c'\big)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Hello, world: a next-character model of Shakespeare.
-- The corpus downloads once (to ~/.cache/sel) and is cached.

-- math: \min_{W}\ \mathbb{E}_{(c,\,c')\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(W_{c},\,c'\big)

C     = corpus("tinyshakespeare")         -- 1.1M characters, 65 distinct
V     = vocab(C)
D     = windows(C, 1)                      -- (x, y): each character and the one after it
Dtr   = train(D, 0.9)
Dte   = test(D, 0.9)

bigram(v) ? Wt[v, v] = \c. Wt[c]          -- logits for the next character, given this one
model = bigram(V)

fit   = @ E[(x, y) ~ Dtr] xent(model x, y)
fit   via adam(0.05, 3000) batch 1024

loss  = E[(x, y) ~ Dte] xent(model x, y)  -- held-out cross-entropy, nats per character

-- plotting code follows
fit
:data tW=fit.bigram0.Wt
lp[a: 0..64, b: 0..64] = (tW[a, b] - log(+[c: 0..64] exp(tW[a, c]))) / log(10)
:panel what the bigram learned: log10 of P(next | this) ; next character ; this character ; equal
:add image lp ; origin=upper, cmap=magma, range=-4..0, bar
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=hello)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.bigram0.Wt`** -- fit.bigram0.Wt  [solve fit, NOT converged]: 65x65

<img src="artifact-0-fit.bigram0.Wt.png" width="560">

**`data.tW`** -- data.tW  [data]: 65x65

<img src="artifact-1-data.tW.png" width="560">

