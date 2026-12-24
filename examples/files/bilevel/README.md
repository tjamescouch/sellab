# bilevel

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/bilevel/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bilevel/bilevel.png" width="440"> |

*default chose `tune`: l is the tuned penalty, drawn on the landscape it was tuned on.*  
*argmin tune: objective 149.748 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin tune: objective 149.748 via lbfgs, converged

<img src="view-0.png" width="640">

```sel
:landscape tune
```

nothing lower than the answer in this window; 17% of it breaks a constraint or is undefined

<img src="view-1.png" width="640">

```math
\min_{\lambda\ge 0}\ \big\|y_{\mathrm{va}}-X_{\mathrm{va}}\,w^*(\lambda)\big\|^2,\qquad w^*(\lambda)=\arg\min_{w}\ \|y_{\mathrm{tr}}-X_{\mathrm{tr}}\,w\|^2+\lambda\|w\|^2
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use bilevel
R(l) = @[w: [d]] ||ytr - Xtr w||^2 + l ||w||^2
R via newton

tune = @[l >= 0] ||yva - Xva R(l)||^2
tune via lbfgs

-- plotting code follows
tune
:panel the outer loss, through the inner solve ; ridge penalty ; validation loss ; logx
:add curve ||yva - Xva R(q)||^2 ; q=0.001..3000, log, n=61
:add points [[l, ||yva - Xva R(l)||^2]] ; size=90, color=#c1121f, as found by gradient
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=bilevel)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`tune.l`** -- tune.l  [solve tune] = 111.2148344

**`data.xobs`** -- data.xobs  [data]: 41 points

<img src="artifact-1-data.xobs.png" width="560">

**`data.u`** -- data.u  [data]: 40 points

<img src="artifact-2-data.u.png" width="560">

**`data.x0`** -- data.x0  [data] = 1

**`data.Xtr`** -- data.Xtr  [data]: 24x5

<img src="artifact-4-data.Xtr.png" width="560">

**`data.ytr`** -- data.ytr  [data]: 24 points

<img src="artifact-5-data.ytr.png" width="560">

**`data.Xva`** -- data.Xva  [data]: 60x5

<img src="artifact-6-data.Xva.png" width="560">

**`data.yva`** -- data.yva  [data]: 60 points

<img src="artifact-7-data.yva.png" width="560">

**`... 4 more`** -- artifact walk truncated

