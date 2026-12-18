# routes

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/routes/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/routes/routes.png" width="440"> |

*default chose `north` -- 'y' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin north: objective 0.572109 via lbfgs(400) >> newton, converged*

```math
\min_{h}\ \int_0^1\big(w_\ell + V(x, y(x))\big)\sqrt{1 + y'(x)^2}\,dx,\qquad y = (\text{seed}(x) + h(x))\,x(1-x)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Four ways around three hills. A path y(x) from (0,0) to (1,0) pays its
-- length, weighted by a terrain of three Gaussian hills. The functional
-- is the same in all four selections; what differs is the base path the
-- unknown bends: over all three hills, under all three, or weaving
-- between them. Each base path is a homotopy class's representative and
-- the cold start flows from it. In this basis three classes hold and give three
-- distinct local minima; the fourth (north-south-north) is not -- smooth
-- descent slides out of it in the cheb(28) basis -- the piecewise-linear
-- reference holds the class -- and run.py measures both instead of hiding them.

-- math: \min_{h}\ \int_0^1\big(w_\ell + V(x, y(x))\big)\sqrt{1 + y'(x)^2}\,dx,\qquad y = (\text{seed}(x) + h(x))\,x(1-x)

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
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=routes)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`north.h`** -- north.h  [solve north]: 601 points

<img src="artifact-0-north.h.png" width="560">

