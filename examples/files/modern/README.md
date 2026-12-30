# modern

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/modern/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/modern/modern.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 0.464529 via adam(0.01, 500), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 panels

<img src="view-0.png" width="640">

```math
\begin{aligned}
\mathrm{fit}&=\arg\min\ \mathbb E_{(x,y)\sim D_{\mathrm{tr}}}\ \frac1L\sum_i\mathrm{xent}\big(\mathrm{net}(x)_i,\,y_i\big) \\
a_i&=e_i+\sum_{g,r}W_{o,gr}\sum_j\mathrm{softmax}_j\Big(\frac{\mathit{qa}_{gri}\cdot\mathit{ka}_{gj}+\mathit{qb}_{gri}\cdot\mathit{kb}_{gj}-M_{ij}}{\sqrt{d_k}}\Big)\,w_{gj},\qquad M_{ij}=10^9\,[\,j\gt i\,]
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
C   = text("markov2.txt")
V   = vocab(C)
L   = 12
DK  = 8
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)

freq = exp(-log(10000) linspace(0, (DK - 2) / DK, DK / 2))
theta[i, m] = pos[i] freq[m]
rc[i, m] = cos(theta[i, m])
rs[i, m] = sin(theta[i, m])

rms(x)  = x / sqrt(mean(x^2) + 1e-6)
silu(x) = x / (1 + exp(-x))

modern(v, dm, dk, ng, nr, dh) ? Em[v, dm], Wqa[ng, nr, dk/2, dm], Wqb[ng, nr, dk/2, dm], Wka[ng, dk/2, dm], Wkb[ng, dk/2, dm], Wv[ng, dk, dm], Wo[ng, nr, dm, dk], W1[dh, dm], W3[dh, dm], W2[dm, dh] = \x. o
  where e[i] = Em[x[i]],
        qa[g, r, i] = rc[i] * (Wqa[g, r] rms(e[i])) - rs[i] * (Wqb[g, r] rms(e[i])),
        qb[g, r, i] = rs[i] * (Wqa[g, r] rms(e[i])) + rc[i] * (Wqb[g, r] rms(e[i])),
        ka[g, j] = rc[j] * (Wka[g] rms(e[j])) - rs[j] * (Wkb[g] rms(e[j])),
        kb[g, j] = rs[j] * (Wka[g] rms(e[j])) + rc[j] * (Wkb[g] rms(e[j])),
        w[g, j] = Wv[g] rms(e[j]),
        a[i] = e[i] + +[g, r] Wo[g, r] E[j ~ %[j; sqrt(dk)] (M[i, j] - (qa[g, r, i] . ka[g, j] + qb[g, r, i] . kb[g, j]))] w[g, j],
        f[i] = a[i] + W2 (silu(W1 rms(a[i])) * (W3 rms(a[i]))),
        o[i] = Em rms(f[i])

net = modern(V, 16, DK, 2, 2, 32)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 500) batch 32

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L

picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])

-- plotting code follows
:dark
fit
:data tE=fit.modern0.Em
:data qA=fit.modern0.Wqa
:data qB=fit.modern0.Wqb
:data kA=fit.modern0.Wka
:data kB=fit.modern0.Wkb
hot[j: 0..L-1, c: 0..L-1] = select(j = c, 1.0, 0.0)
ew(x, i) = rms(tE[x[i]])
sc(x, g, r, i, j) = (rc[i] * (qA[g, r] ew(x, i)) - rs[i] * (qB[g, r] ew(x, i))) . (rc[j] * (kA[g] ew(x, j)) - rs[j] * (kB[g] ew(x, j))) + (rs[i] * (qA[g, r] ew(x, i)) + rc[i] * (qB[g, r] ew(x, i))) . (rs[j] * (kA[g] ew(x, j)) + rc[j] * (kB[g] ew(x, j)))
at(x, g, r)[i: 0..L-1] = E[j ~ %[j; sqrt(DK)] (M[i, j] - sc(x, g, r, i, j))] hot[j]
att(g, r) = E[(x, y) ~ Dte] at(x, g, r)
:panel group 0, head 0 ; key j ; query i ; equal
:add image att(0, 0) ; origin=upper, cmap=magma
:panel group 0, head 1 ; key j ; query i ; equal
:add image att(0, 1) ; origin=upper, cmap=magma
:panel group 1, head 0 ; key j ; query i ; equal
:add image att(1, 0) ; origin=upper, cmap=magma
:panel group 1, head 1 ; key j ; query i ; equal
:add image att(1, 1) ; origin=upper, cmap=magma
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=modern)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.modern0.Em`** -- fit.modern0.Em  [solve fit, NOT converged]: 4x16

<img src="artifact-0-fit.modern0.Em.png" width="560">

**`fit.modern0.Wo`** -- fit.modern0.Wo  [solve fit, NOT converged]: MPR, 2x2x16x8

<img src="artifact-1-fit.modern0.Wo.png" width="560">

**`fit.modern0.Wqa`** -- fit.modern0.Wqa  [solve fit, NOT converged]: MPR, 2x2x4x16

<img src="artifact-2-fit.modern0.Wqa.png" width="560">

**`fit.modern0.Wqb`** -- fit.modern0.Wqb  [solve fit, NOT converged]: MPR, 2x2x4x16

<img src="artifact-3-fit.modern0.Wqb.png" width="560">

**`fit.modern0.Wka`** -- fit.modern0.Wka  [solve fit, NOT converged]: MPR, 2x4x16

<img src="artifact-4-fit.modern0.Wka.png" width="560">

**`fit.modern0.Wkb`** -- fit.modern0.Wkb  [solve fit, NOT converged]: MPR, 2x4x16

<img src="artifact-5-fit.modern0.Wkb.png" width="560">

**`fit.modern0.Wv`** -- fit.modern0.Wv  [solve fit, NOT converged]: MPR, 2x8x16

<img src="artifact-6-fit.modern0.Wv.png" width="560">

**`fit.modern0.W2`** -- fit.modern0.W2  [solve fit, NOT converged]: 16x32

<img src="artifact-7-fit.modern0.W2.png" width="560">

**`... 7 more`** -- artifact walk truncated

