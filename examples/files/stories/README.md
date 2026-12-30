# stories

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/stories/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/stories/stories.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 1.64796 via adam(0.001, 350), no convergence verdict (fixed budget)*

```math
\begin{aligned}
\mathrm{fit}&=\arg\min\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1L\sum_i\mathrm{xent}\big(\mathrm{net}(x)_i,\,y_i\big) \\
\mathrm{net}&=\mathrm{out}(192,V)\circ\mathrm{block}(192)\circ\mathrm{block}(192)\circ\mathrm{block}(192)\circ\mathrm{posenc}(L,192)\circ\mathrm{embed}(V,192) \\
\mathrm{block}(d_m)&=\mathrm{ffn}(d_m,4d_m)\circ\mathrm{attn}(d_m,48,4) \\
\mathrm{attn}&:\ y_i=\mathit{xs}_i+\sum_hW_{o,h}\sum_j\frac{e^{(q_{hi}\cdot k_{hj}-M_{ij})/\sqrt{d_k}}}{\sum_{j'}e^{(q_{hi}\cdot k_{hj'}-M_{ij'})/\sqrt{d_k}}}\,v_{hj},\qquad M_{ij}=10^9\,\big[\,\mathrm{pos}_j\gt\mathrm{pos}_i\,\big] \\
q_{hi}&=W_{q,h}\,\mathrm{norm}(\mathit{xs}_i),\qquad k_{hj}=W_{k,h}\,\mathrm{norm}(\mathit{xs}_j),\qquad v_{hj}=W_{v,h}\,\mathrm{norm}(\mathit{xs}_j) \\
\mathrm{ffn}&:\ x\mapsto x+W_2\,\mathrm{relu}\big(W_1\,\mathrm{norm}(x)+b_1\big)+b_2,\qquad\mathrm{out}:\ x\mapsto W_o\,\mathrm{norm}(x)
\end{aligned}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use stories
L   = 128
Dtr = windows(Str, L)
Dte = data(Xte, Yte)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P

attn(dm, dk, nh) ? Wq[nh, dk, dm], Wk[nh, dk, dm], Wv[nh, dk, dm], Wo[nh, dm, dk] = \xs. y
  where q[h, i] = Wq[h] norm(xs[i]),
        k[h, j] = Wk[h] norm(xs[j]),
        v[h, j] = Wv[h] norm(xs[j]),
        y[i] = xs[i] + +[h: 0..nh-1] Wo[h] E[j ~ %[j; sqrt(dk)] (M[i, j] - q[h, i] . k[h, j])] v[h, j]

ffn(dm, dh) ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 norm(x) + b1) + b2)
out(dm, v)  ? Wo[v, dm] = map(\x. Wo norm(x))

block(dm) = attn(dm, 48, 4) >> ffn(dm, 4 dm)
net = embed(V, 192) >> posenc(L, 192) >> block(192) >> block(192) >> block(192) >> out(192, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.001, 350) batch 64 measure 1024

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L

picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=stories)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.embed0.Em`** -- fit.embed0.Em  [solve fit, NOT converged]: 75x192

<img src="artifact-0-fit.embed0.Em.png" width="560">

**`fit.posenc0.P`** -- fit.posenc0.P  [solve fit, NOT converged]: 128x192

<img src="artifact-1-fit.posenc0.P.png" width="560">

**`fit.attn0.Wo`** -- fit.attn0.Wo  [solve fit, NOT converged]: MPR, 4x192x48

<img src="artifact-2-fit.attn0.Wo.png" width="560">

**`fit.attn0.Wq`** -- fit.attn0.Wq  [solve fit, NOT converged]: MPR, 4x48x192

<img src="artifact-3-fit.attn0.Wq.png" width="560">

**`fit.attn0.Wk`** -- fit.attn0.Wk  [solve fit, NOT converged]: MPR, 4x48x192

<img src="artifact-4-fit.attn0.Wk.png" width="560">

**`fit.attn0.Wv`** -- fit.attn0.Wv  [solve fit, NOT converged]: MPR, 4x48x192

<img src="artifact-5-fit.attn0.Wv.png" width="560">

**`fit.ffn0.W2`** -- fit.ffn0.W2  [solve fit, NOT converged]: 192x768

<img src="artifact-6-fit.ffn0.W2.png" width="560">

**`fit.ffn0.W1`** -- fit.ffn0.W1  [solve fit, NOT converged]: 768x192

<img src="artifact-7-fit.ffn0.W1.png" width="560">

**`... 23 more`** -- artifact walk truncated

