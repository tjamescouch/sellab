# transformer

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/transformer/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/transformer/transformer.png" width="440"> |

*default chose `fit` -- 'embed0.Em' is the selection's first unknown*  
*argmin fit: objective 0.44787 via adam(0.01, 500), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

1 panels

<img src="view-0.png" width="640">

```math
\min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A small causal transformer language model.
--
-- The corpus (make_data.py) is an order-2 Markov chain over "abcd": the next
-- character is decided (90%) by the character TWO positions back. One token
-- of context is then worthless -- the best any bigram model can do is ln 4 --
-- so the held-out loss is a proof about the architecture: beating the bigram
-- optimum means attention reaches back, and NOT beating the order-2 oracle
-- means the causal mask leaks nothing, because the targets sit inside the
-- input window.
--
-- The causal mask needs no special feature. A soft selection weights outcome
-- j by exp(-score/t), so adding 1e9 to every future position's score removes
-- it exactly.

-- math: \min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)

C   = text("markov2.txt")
V   = vocab(C)
L   = 12
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)     -- the causal mask

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P

attn(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where y[i] = xs[i] + E[j ~ %[j; sqrt(dk)] (M[i, j] - (Wq xs[i]) . (Wk xs[j]))] (Wv xs[j])

ffn(dm, dh) ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)

out(dm, v) ? Wo[v, dm] = map(\x. Wo norm(x))

net = embed(V, 16) >> posenc(L, 16) >> attn(16, 8) >> ffn(16, 32) >> out(16, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 500) batch 32

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L

-- plotting code follows
fit
:data tE=fit.embed0.Em
:data tP=fit.posenc0.P
:data tQ=fit.attn0.Wq
:data tK=fit.attn0.Wk
hot[j: 0..L-1, c: 0..L-1] = select(j = c, 1.0, 0.0)
at(x)[i: 0..L-1] = E[j ~ %[j; sqrt(8)] (M[i, j] - (tQ (tE[x[i]] + tP[i])) . (tK (tE[x[j]] + tP[j])))] hot[j]
att = E[(x, y) ~ Dte] at(x)
:panel where attention looks, mean over the held-out windows ; attended position j ; query position i ; equal
:add image att ; origin=upper, cmap=viridis, bar
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=transformer)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.embed0.Em`** -- fit.embed0.Em  [solve fit, NOT converged]: 4x16

<img src="artifact-0-fit.embed0.Em.png" width="560">

**`fit.posenc0.P`** -- fit.posenc0.P  [solve fit, NOT converged]: 12x16

<img src="artifact-1-fit.posenc0.P.png" width="560">

**`fit.attn0.Wq`** -- fit.attn0.Wq  [solve fit, NOT converged]: 8x16

<img src="artifact-2-fit.attn0.Wq.png" width="560">

**`fit.attn0.Wk`** -- fit.attn0.Wk  [solve fit, NOT converged]: 8x16

<img src="artifact-3-fit.attn0.Wk.png" width="560">

**`fit.attn0.Wv`** -- fit.attn0.Wv  [solve fit, NOT converged]: 16x16

<img src="artifact-4-fit.attn0.Wv.png" width="560">

**`fit.ffn0.W2`** -- fit.ffn0.W2  [solve fit, NOT converged]: 16x32

<img src="artifact-5-fit.ffn0.W2.png" width="560">

**`fit.ffn0.W1`** -- fit.ffn0.W1  [solve fit, NOT converged]: 32x16

<img src="artifact-6-fit.ffn0.W1.png" width="560">

**`fit.ffn0.b1`** -- fit.ffn0.b1  [solve fit, NOT converged]: 32 points

<img src="artifact-7-fit.ffn0.b1.png" width="560">

**`... 6 more`** -- artifact walk truncated

