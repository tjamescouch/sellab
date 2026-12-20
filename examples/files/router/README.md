# router

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/router/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/router/router.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 0.947191 via adam(0.01, 2000), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

1 panels

<img src="view-0.png" width="640">

```math
y_i = x_i + \mathrm{attn}_{j \in (i-W,\,i]}(x_i, x_j) + \sum_b \pi_b(i)\,\mathrm{attn}_{j \in \mathrm{block}\,b}(x_i, x_j),\qquad \pi(i)=\mathrm{softmax}_b\ q_r(x_i)\cdot k_r(\bar x_b)/\tau_c
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Attention that routes: a pooled block summary decides WHERE to look,
-- exact token attention does the reading.
--
-- The corpus (make_data.py) hides two lags: the next character is
-- (x[t-2] + x[t-10]) mod 4 with probability 0.9. Mod-4 addition makes
-- either lag alone worthless, so the held-out loss says which lags a
-- model retrieves. A fine window of 4 covers the t-2 lag; the t-10 lag
-- is out of reach unless the coarse machinery finds it.
--
-- Three one-layer models on the same trunk:
--   fit  (route): block summaries appear ONLY in routing scores; the
--                 values retrieved are raw token values inside the
--                 chosen block. Top-1 routing at inference reads
--                 W + K + B positions, not L.
--   fitp (pool):  the summary itself is retrieved (mean-pooled blocks,
--                 the bottleneck: averaging 4 tokens into one vector
--                 destroys the discrete value the mod-4 rule needs).
--   fitd (dense): full causal attention, the quadratic reference.

-- math: y_i = x_i + \mathrm{attn}_{j \in (i-W,\,i]}(x_i, x_j) + \sum_b \pi_b(i)\,\mathrm{attn}_{j \in \mathrm{block}\,b}(x_i, x_j),\qquad \pi(i)=\mathrm{softmax}_b\ q_r(x_i)\cdot k_r(\bar x_b)/\tau_c

C   = text("duallag.txt")
V   = vocab(C)
L   = 24
W   = 4.0
B   = 4.0
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos  = linspace(0, L - 1, L)
bend = linspace(B - 1, L - 1, 6)
bidx = linspace(0, 5, 6)

M[i, j]    = 1e9 ((pos[j] - pos[i]) > 0)                -- causal
Mf[i, j]   = 1e9 (((pos[j] - pos[i]) > 0) + ((pos[i] - pos[j]) >= W))
Mc[i, b]   = 1e9 ((bend[b] - pos[i]) >= 0)              -- whole blocks only
has_c[i]   = (pos[i] >= B)
in_b[b, j] = ((pos[j] >= (bidx[b] * B)) * (pos[j] < ((bidx[b] + 1) * B)))
Mw[b, j]   = 1e9 (1.0 - in_b[b, j])                     -- stay inside block b

rms(x) = x / sqrt(mean(x^2) + 1e-6)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P
ffn(dm, dh)  ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)
out(dm, v)   ? Wo[v, dm] = map(\x. Wo norm(x))

route(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm],
                Wqr[dk, dm], Wkr[dk, dm],
                log_tc[1] = \xs. y
  where xn[i] = rms(xs[i]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        xc[b] = (+[j] in_b[b, j] xn[j]) / B,
        qr[i] = Wqr xn[i],
        kr[b] = Wkr rms(xc[b]),
        tc = sqrt(dk) * exp(log_tc[0]),
        pick(i, b) = E[j ~ %[j; sqrt(dk)] ((M[i, j] + Mw[b, j]) - (qf[i] . kf[j]))] vf[j],
        yc[i] = has_c[i] * (E[b ~ %[b; tc] (Mc[i, b] - (qr[i] . kr[b]))] pick(i, b)),
        y[i] = xs[i] + yf[i] + yc[i]

pool(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm],
               Wqc[dk, dm], Wkc[dk, dm], Wvc[dm, dm],
               log_tc[1] = \xs. y
  where xn[i] = rms(xs[i]),
        xc[b] = (+[j] in_b[b, j] xn[j]) / B,
        xnc[b] = rms(xc[b]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        qc[i] = Wqc xn[i],
        kc[b] = Wkc xnc[b],
        vc[b] = Wvc xnc[b],
        tc = sqrt(dk) * exp(log_tc[0]),
        yc[i] = has_c[i] * (E[b ~ %[b; tc] (Mc[i, b] - (qc[i] . kc[b]))] vc[b]),
        y[i] = xs[i] + yf[i] + yc[i]

dense(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where y[i] = xs[i] + E[j ~ %[j; sqrt(dk)] (M[i, j] - (Wq xs[i]) . (Wk xs[j]))] (Wv xs[j])

net  = embed(V, 16) >> posenc(L, 16) >> route(16, 8) >> ffn(16, 32) >> out(16, V)
netp = embed(V, 16) >> posenc(L, 16) >> pool(16, 8)  >> ffn(16, 32) >> out(16, V)
netd = embed(V, 16) >> posenc(L, 16) >> dense(16, 8) >> ffn(16, 32) >> out(16, V)

fit  = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 2000) batch 32
fitp = @ E[(x, y) ~ Dtr] +[i] xent(netp(x)[i], y[i]) / L
fitp via adam(0.01, 2000) batch 32
fitd = @ E[(x, y) ~ Dtr] +[i] xent(netd(x)[i], y[i]) / L
fitd via adam(0.01, 2000) batch 32

loss  = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
lossp = E[(x, y) ~ Dte] +[i] xent(netp(x)[i], y[i]) / L
lossd = E[(x, y) ~ Dte] +[i] xent(netd(x)[i], y[i]) / L

-- the picture: held-out loss by position -- it steps DOWN where the
-- routed branch can first reach the t-10 lag
picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])

-- plotting code follows
fit
:data tE=fit.embed0.Em
:data tP=fit.posenc0.P
:data rQ=fit.route0.Wqr
:data rK=fit.route0.Wkr
:data rT=fit.route0.log_tc
hot[b: 0..5, c: 0..5] = select(b = c, 1.0, 0.0)
xr(x, i) = rms(tE[x[i]] + tP[i])
bk(x, b) = rms((+[j: 0..L-1] in_b[b, j] xr(x, j)) / B)
rt(x)[i: 0..L-1] = E[b ~ %[b; sqrt(8) * exp(rT[0])] (Mc[i, b] - (rQ xr(x, i)) . (rK bk(x, b)))] hot[b]
send = E[(x, y) ~ Dte] rt(x)
sendT[b: 0..5, i: 0..L-1] = send[i, b]
:panel where the router sends each query, mean over the held-out windows ; query position i ; block b
:add image sendT ; cmap=viridis, bar, aspect=auto
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=router)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.embed0.Em`** -- fit.embed0.Em  [solve fit, NOT converged]: 4x16

<img src="artifact-0-fit.embed0.Em.png" width="560">

**`fit.posenc0.P`** -- fit.posenc0.P  [solve fit, NOT converged]: 24x16

<img src="artifact-1-fit.posenc0.P.png" width="560">

**`fit.route0.Wq`** -- fit.route0.Wq  [solve fit, NOT converged]: 8x16

<img src="artifact-2-fit.route0.Wq.png" width="560">

**`fit.route0.Wk`** -- fit.route0.Wk  [solve fit, NOT converged]: 8x16

<img src="artifact-3-fit.route0.Wk.png" width="560">

**`fit.route0.Wv`** -- fit.route0.Wv  [solve fit, NOT converged]: 16x16

<img src="artifact-4-fit.route0.Wv.png" width="560">

**`fit.route0.log_tc`** -- fit.route0.log_tc  [solve fit, NOT converged]: 1 points

<img src="artifact-5-fit.route0.log_tc.png" width="560">

**`fit.route0.Wqr`** -- fit.route0.Wqr  [solve fit, NOT converged]: 8x16

<img src="artifact-6-fit.route0.Wqr.png" width="560">

**`fit.route0.Wkr`** -- fit.route0.Wkr  [solve fit, NOT converged]: 8x16

<img src="artifact-7-fit.route0.Wkr.png" width="560">

**`... 34 more`** -- artifact walk truncated

