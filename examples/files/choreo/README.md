# choreo

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/choreo/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/choreo/choreo.png" width="440"> |

*solved `orbit`; the program's own `picture` definition drew it*  
*argmin orbit: objective 3.87898 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin orbit: objective 3.87898 via lbfgs, converged

<img src="view-0.png" width="640">

```math
\min_{A,B}\ \tfrac{n}{2}\,\overline{|\dot q|^2}+\tfrac{n}{2}\sum_{d=1}^{n-1}\overline{\Big(\big\|q(t)-q(t+\tfrac{2\pi d}{n})\big\|^2+\mathrm{soft}\Big)^{-1/2}},\qquad q(t)=\Big(\sum_k A_k\cos\,(k{+}1)t,\ \sum_k B_k\sin\,(k{+}1)t\Big)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
n    = 3
K    = 8
M    = 96
soft = 1e-12

a0[k: 0..K-1] = select(k, 0, 1.2)
b0[k: 0..K-1] = select(k - 1, 0, 0.55)

t[m: 0..M-1] = 2 pi m / M

action(A, B) = (n / 2) * mean(dX^2 + dY^2)
             + (n / 2) * (+[d: 1..n-1] mean(gap(d)^(-1/2)))
  where dX[m: 0..M-1] = +[k: 0..K-1] -(k + 1) A[k] sin((k + 1) t[m])
        dY[m: 0..M-1] = +[k: 0..K-1]  (k + 1) B[k] cos((k + 1) t[m])
        cx(d)[m: 0..M-1] = +[k: 0..K-1] A[k] cos((k + 1) (t[m] + 2 pi d / n))
        cy(d)[m: 0..M-1] = +[k: 0..K-1] B[k] sin((k + 1) (t[m] + 2 pi d / n))
        gap(d)[m: 0..M-1] = (cx(0)[m] - cx(d)[m])^2
                          + (cy(0)[m] - cy(d)[m])^2 + soft

orbit = @[A: [K], B: [K]] action(A, B)

orbit via lbfgs start A: a0, B: b0

picture[m: 0..M-1, c: 0..1] =
  select(c, +[k: 0..K-1] B[k] sin((k + 1) 2 pi m / M),
            +[k: 0..K-1] A[k] cos((k + 1) 2 pi m / M))

-- plotting code follows
orbit
:panel three bodies, one curve ; x ; y ; equal
:add path picture
:add points [picture[0], picture[32], picture[64]] ; size=90, color=#c1121f
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=choreo)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`orbit.A`** -- orbit.A  [solve orbit]: 8 points

<img src="artifact-0-orbit.A.png" width="560">

**`orbit.B`** -- orbit.B  [solve orbit]: 8 points

<img src="artifact-1-orbit.B.png" width="560">

