# slowrl

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/slowrl/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/slowrl/slowrl.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 1.38671 via adam(0.01, 250), no convergence verdict (fixed budget)*

```math
\begin{aligned}
\mathrm{fit}&=\arg\min\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1L\sum_i\mathrm{xent}\big(\mathrm{net}(x)_i,\,y_i\big) \\
\mathrm{net}&=\mathrm{out}(16,V)\circ\mathrm{ffn}(16,32)\circ\mathrm{mix}(16,8)\circ\mathrm{posenc}(L,16)\circ\mathrm{embed}(V,16) \\
\mathrm{mix}(d_m,d_k)&:\ y_i=\mathit{xs}_i+\mathit{yf}_i+\mathrm{has\_c}_i\sum_b\mathit{PI}_{ib}\,\mathrm{pick}(i,b) \\
\mathit{yf}_i&=\sum_j\frac{e^{(\mathit{qf}_i\cdot\mathit{kf}_j-\mathit{Mf}_{ij})/\sqrt{d_k}}}{\sum_{j'}e^{(\mathit{qf}_i\cdot\mathit{kf}_{j'}-\mathit{Mf}_{ij'})/\sqrt{d_k}}}\,\mathit{vf}_j \\
\mathrm{pick}(i,b)&=\sum_j\frac{e^{(\mathit{qf}_i\cdot\mathit{kf}_j-M_{ij}-\mathit{Mw}_{bj})/\sqrt{d_k}}}{\sum_{j'}e^{(\mathit{qf}_i\cdot\mathit{kf}_{j'}-M_{ij'}-\mathit{Mw}_{bj'})/\sqrt{d_k}}}\,\mathit{vf}_j \\
\mathit{qf}_i&=W_q\,\mathrm{rms}(\mathit{xs}_i),\qquad \mathit{kf}_j=W_k\,\mathrm{rms}(\mathit{xs}_j),\qquad \mathit{vf}_j=W_v\,\mathrm{rms}(\mathit{xs}_j)
\end{aligned}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use slowrl
C   = text("duallag.txt")
V   = vocab(C)
L   = 24
W   = 4.0
B   = 4.0
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos  = linspace(0, L - 1, L)
bidx = linspace(0, 5, 6)

M[i, j]    = 1e9 ((pos[j] - pos[i]) > 0)
Mf[i, j]   = 1e9 (((pos[j] - pos[i]) > 0) + ((pos[i] - pos[j]) >= W))
has_c[i]   = (pos[i] >= 2.0 * B)
in_b[b, j] = ((pos[j] >= (bidx[b] * B)) * (pos[j] < ((bidx[b] + 1) * B)))
Mw[b, j]   = 1e9 (1.0 - in_b[b, j])

rms(x) = x / sqrt(mean(x^2) + 1e-6)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P
ffn(dm, dh)  ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)
out(dm, v)   ? Wo[v, dm] = map(\x. Wo norm(x))

mix(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where xn[i] = rms(xs[i]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        pick(i, b) = E[j ~ %[j; sqrt(dk)] ((M[i, j] + Mw[b, j]) - (qf[i] . kf[j]))] vf[j],
        yc[i] = has_c[i] * (+[b] PI[i, b] pick(i, b)),
        y[i] = xs[i] + yf[i] + yc[i]

net = embed(V, 16) >> posenc(L, 16) >> mix(16, 8) >> ffn(16, 32) >> out(16, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 250) batch 32

loss  = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
ploss = E[(x, y) ~ Dte] posxent
  where posxent[i] = xent(net(x)[i], y[i])

picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=slowrl)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.embed0.Em`** -- fit.embed0.Em  [solve fit, NOT converged]: 4x16

<img src="artifact-0-fit.embed0.Em.png" width="560">

**`fit.posenc0.P`** -- fit.posenc0.P  [solve fit, NOT converged]: 24x16

<img src="artifact-1-fit.posenc0.P.png" width="560">

**`fit.mix0.Wq`** -- fit.mix0.Wq  [solve fit, NOT converged]: 8x16

<img src="artifact-2-fit.mix0.Wq.png" width="560">

**`fit.mix0.Wk`** -- fit.mix0.Wk  [solve fit, NOT converged]: 8x16

<img src="artifact-3-fit.mix0.Wk.png" width="560">

**`fit.mix0.Wv`** -- fit.mix0.Wv  [solve fit, NOT converged]: 16x16

<img src="artifact-4-fit.mix0.Wv.png" width="560">

**`fit.ffn0.W2`** -- fit.ffn0.W2  [solve fit, NOT converged]: 16x32

<img src="artifact-5-fit.ffn0.W2.png" width="560">

**`fit.ffn0.W1`** -- fit.ffn0.W1  [solve fit, NOT converged]: 32x16

<img src="artifact-6-fit.ffn0.W1.png" width="560">

**`fit.ffn0.b1`** -- fit.ffn0.b1  [solve fit, NOT converged]: 32 points

<img src="artifact-7-fit.ffn0.b1.png" width="560">

**`... 3 more`** -- artifact walk truncated

