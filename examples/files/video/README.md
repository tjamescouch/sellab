# video

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/video/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/video/video.png" width="440"> |

*default chose `flow` -- 'u' is the selection's first unknown*  
*argmin flow: objective 0.00388162 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin flow: objective 0.00388162 via lbfgs, converged

<img src="view-0.png" width="640">

```math
\min_{u,v}\ \overline{\big(I_x\,u+I_y\,v-I_t\big)^2}+\lambda\,\Big(\overline{|\nabla u|^2}+\overline{|\nabla v|^2}\Big)\qquad\text{(Horn--Schunck optical flow)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use video
-- Optical flow as a selection: Horn and Schunck's 1981 energy, verbatim.
-- The data term wants the flow to explain the next frame's change
-- (Ix u + Iy v = It is the linearized brightness-constancy equation);
-- the smoothness term wants the field to vary slowly. Both are means,
-- so the objective is per-pixel and lam has units.

-- math: \min_{u,v}\ \overline{\big(I_x\,u+I_y\,v-I_t\big)^2}+\lambda\,\Big(\overline{|\nabla u|^2}+\overline{|\nabla v|^2}\Big)\qquad\text{(Horn--Schunck optical flow)}

Ix : [n, n]
Iy : [n, n]
It : [n, n]

flow = @[u: [n, n], v: [n, n]]
         mean((Ix * u + Iy * v - It)^2)
         + lam * (mean(dr(u)^2) + mean(dc(u)^2) + mean(dr(v)^2) + mean(dc(v)^2))
  where dr(W)[i: 0..n-1, j: 0..n-1] = W[min(i + 1, n - 1), j] - W[i, j]
        dc(W)[i: 0..n-1, j: 0..n-1] = W[i, min(j + 1, n - 1)] - W[i, j]

flow via lbfgs

-- plotting code follows
flow
:panel the change from frame to frame ; ; ; bare
:add image abs(It) ; origin=upper, cmap=magma
:panel what the flow leaves unexplained ; ; ; bare
:add image abs(Ix * u + Iy * v - It) ; origin=upper, cmap=magma, range=0..0.5
:panel how fast each pixel moves ; ; ; bare
:add image sqrt(u^2 + v^2) ; origin=upper, bar
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=video)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`flow.u`** -- flow.u  [solve flow]: 192x192

<img src="artifact-0-flow.u.png" width="560">

**`flow.v`** -- flow.v  [solve flow]: 192x192

<img src="artifact-1-flow.v.png" width="560">

**`data.Ix`** -- data.Ix  [data]: 192x192

<img src="artifact-2-data.Ix.png" width="560">

**`data.Iy`** -- data.Iy  [data]: 192x192

<img src="artifact-3-data.Iy.png" width="560">

**`data.It`** -- data.It  [data]: 192x192

<img src="artifact-4-data.It.png" width="560">

**`data.n`** -- data.n  [data] = 192

**`data.lam`** -- data.lam  [data] = 0.02

