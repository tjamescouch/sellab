# curves

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/curves/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/curves/curves.png" width="440"> |

*default chose `time` -- 'y' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin time: objective 0.530884 via newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin time: objective 0.530884 via newton, converged

<img src="view-0.png" width="640">

```math
\min_{y}\ \int_0^1\sqrt{\frac{1+y'^2}{2\,g\,y}}\,dx\qquad\text{(the brachistochrone: fastest descent)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The curve of fastest descent. A bead is released at a lip and must
-- arrive one unit across, a chosen depth lower. The unknown is the
-- shape; the integral is the time. x (1 - x) pins both endpoints.
--
-- Data: depth, how far below the lip the destination lies.

-- math: \min_{y}\ \int_0^1\sqrt{\frac{1+y'^2}{2\,g\,y}}\,dx\qquad\text{(the brachistochrone: fastest descent)}

g     = 9.81
y0    = 0.02
depth = 0.3   -- run.py pins the same value

time = @[v: R -> R] int[x: 0..1] sqrt((1 + yp(x)^2) / (2 * g * y(x)))
  where y(x)  = y0 * (1 - x) + depth * x + x * (1 - x) * v(x)
        yp(x) = (depth - y0) + (1 - 2 * x) * v(x) + x * (1 - x) * v'(x)
time via newton disc v: cheb(12) quad 64

-- plotting code follows
time
:panel the fastest slide, below its destination and back up ; x ; depth ; down, equal
:add path [x, y(x)] ; x=0..1 ; as solved
:add points [[0.0, y0], [1.0, depth]] ; size=60, color=black
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=curves)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`time.v`** -- time.v  [solve time]: 601 points

<img src="artifact-0-time.v.png" width="560">

