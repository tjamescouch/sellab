# hello

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/hello/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/hello/hello.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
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
C     = corpus("tinyshakespeare")
V     = vocab(C)
D     = windows(C, 1)
Dtr   = train(D, 0.9)
Dte   = test(D, 0.9)

bigram(v) ? Wt[v, v] = \c. Wt[c]
model = bigram(V)

fit   = @ E[(x, y) ~ Dtr] xent(model x, y)
fit   via adam(0.05, 3000) batch 1024

loss  = E[(x, y) ~ Dte] xent(model x, y)

picture[c: 0..V-1] = softmax(model c)

-- plotting code follows
:dark
fit
:data tW=fit.bigram0.Wt
lp[a: 0..64, b: 0..64] = (tW[a, b] - log(+[c: 0..64] exp(tW[a, c]))) / log(10)
:panel what the bigram learned: log10 of P(next | this) ; next character ; this character ; equal
:add image lp ; origin=upper, cmap=magma, range=-4..0, bar
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=hello)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.bigram0.Wt`** -- fit.bigram0.Wt  [solve fit, NOT converged]: 65x65

<img src="artifact-0-fit.bigram0.Wt.png" width="560">

**`data.tW`** -- data.tW  [data]: 65x65

<img src="artifact-1-data.tW.png" width="560">

