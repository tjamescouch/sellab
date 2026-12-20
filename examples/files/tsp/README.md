# tsp

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/tsp/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tsp/tsp.png" width="440"> |

*default chose `net` -- 'y' is the only drawable value in the witness*  
*argmin net: objective -1.35332 via lbfgs, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin net: objective -0.855569 via lbfgs, converged

<img src="view-0.png" width="640">

```math
\min_{y}\ \beta\,\overline{\|y_{j+1}-y_j\|^2}-\alpha\,\overline{\mathrm{lse}_j\big(-\|C_i-y_j\|^2/2\kappa^2\big)}\qquad\text{(an elastic net pulled onto the cities)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The travelling salesman by elastic net (Durbin & Willshaw 1987): a
-- continuous relaxation of a combinatorial problem, annealed.
--
-- A closed ring of M points y is pulled two ways: each city attracts the
-- ring through a soft minimum over ring points (the logsumexp is the log
-- partition of the softmin distribution %[j] over ring points), and the
-- ring's own segments want to be short. At large k a city feels the whole
-- ring; as k anneals toward zero the soft minimum hardens into "the
-- nearest ring point", and the ring snaps onto a tour.
--
-- The relaxation is NOT exact, and no gradient witness can certify a
-- discrete tour; run.py measures it against brute force where brute force
-- is affordable, and against 2-opt where it is not.
--
-- Data: cities C [n, 2], ring start y0 [M, 2], temperature k, weights a, b.

-- a full 40-city instance lives in the program (hash-noise cities, a
-- small ring to start, one mid-anneal temperature), so the paste solves
-- one honest stage; run.py replaces k, C, n, M per stage and instance
-- math: \min_{y}\ \beta\,\overline{\|y_{j+1}-y_j\|^2}-\alpha\,\overline{\mathrm{lse}_j\big(-\|C_i-y_j\|^2/2\kappa^2\big)}\qquad\text{(an elastic net pulled onto the cities)}

n = 40
M = 100
k = 0.05
a = 1.0
b = 2.0
frac(s) = s - floor(s)
C[i: 0..n-1, j: 0..1] = frac(sin(12.9898 * i + 78.233 * j + 1.0) * 43758.5453)
cx = mean(C[:, 0])
cy = mean(C[:, 1])
y0[j: 0..M-1, d: 0..1] = select(d < 0.5, cx + 0.1 * cos(2 * pi * j / M),
                                cy + 0.1 * sin(2 * pi * j / M))

net = @[y: [M, 2]] b * mean(seg) - a * mean(att)
  where D[i: 0..n-1, j: 0..M-1] = (C[i, 0] - y[j, 0])^2 + (C[i, 1] - y[j, 1])^2
        att[i: 0..n-1] = logsumexp(-D[i, :] / (2 k^2))
        seg[j: 0..M-1] = (y[mod(j + 1, M), 0] - y[j, 0])^2 + (y[mod(j + 1, M), 1] - y[j, 1])^2
net via lbfgs start y: y0

-- plotting code follows
k = 0.2
net
:follow net k = 0.2 .. 0.004 (14 log)
:panel the ring, after its temperature falls ; ; ; equal
ring[j: 0..M, d: 0..1] = y[mod(j, M), d]
:add path ring ; color=#c1121f
:add points C ; size=26, color=black
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=tsp)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`net.y`** -- net.y  [solve net]: 100x2

<img src="artifact-0-net.y.png" width="560">

