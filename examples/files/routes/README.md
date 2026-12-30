# routes

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/routes/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/routes/routes.png" width="440"> |

*default chose `north`: y is the route over the first side of the hills.*  
*argmin north: objective 0.572109 via lbfgs(400) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

4 solves: all converged

<img src="view-0.png" width="640">

```math
\min_{h}\ \int_0^1\big(w_\ell + V(x, y(x))\big)\sqrt{1 + y'(x)^2}\,dx,\qquad y = (\text{seed}(x) + h(x))\,x(1-x),\qquad\text{seed}\in\{2.2,\ -2,\ 2.6\sin3\pi x,\ -2.4\sin3\pi x\}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
wl = 0.35

V(x, y) = 2.6 * exp(-((x - 0.28)^2 + (y - 0.08)^2) / 0.018)
        + 2.8 * exp(-((x - 0.56)^2 + (y + 0.10)^2) / 0.020)
        + 2.3 * exp(-((x - 0.80)^2 + (y - 0.04)^2) / 0.016)

north = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (2.2 + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
north via lbfgs(400) >> newton disc h: cheb(28) quad 240

south = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (0.0 - 2.0 + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
south via lbfgs(400) >> newton disc h: cheb(28) quad 240

weave_nsn = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (2.6 * sin(3.0 * pi * x) + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
weave_nsn via lbfgs(400) >> newton disc h: cheb(28) quad 240

weave_sns = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (0.0 - 2.4 * sin(3.0 * pi * x) + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
weave_sns via lbfgs(400) >> newton disc h: cheb(28) quad 240

-- plotting code follows
:dark
:panel four starts, three stable routes ; x ; y ; xlim=0..1, ylim=-0.6..0.6
:add image V(x, q) ; x=0..1, q=-0.6..0.6 ; cmap=inferno, aspect=auto
north
:add path [x, y(x)] ; x=0..1 ; color=#4fd0e8, as north
south
:add path [x, y(x)] ; x=0..1 ; color=#ffcf4d, as south
weave_sns
:add path [x, y(x)] ; x=0..1 ; color=#45d66a, as weave S-N-S
weave_nsn
:add path [x, y(x)] ; x=0..1 ; color=#ff7eb0, dashed, as N-S-N, slid out of its class
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=routes)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`north.h`** -- north.h  [solve north]: 601 points

<img src="artifact-0-north.h.png" width="560">

**`south.h`** -- south.h  [solve south]: 601 points

<img src="artifact-1-south.h.png" width="560">

**`weave_sns.h`** -- weave_sns.h  [solve weave_sns]: 601 points

<img src="artifact-2-weave_sns.h.png" width="560">

**`weave_nsn.h`** -- weave_nsn.h  [solve weave_nsn]: 601 points

<img src="artifact-3-weave_nsn.h.png" width="560">

