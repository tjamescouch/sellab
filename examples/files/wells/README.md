# wells

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/wells/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/wells/wells.png" width="440"> |

*solved `well`; the program's own `picture` definition drew it*  
*argmin well: objective -2.06734 via lbfgs >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin well: objective -2.06734 via lbfgs >> newton, converged

<img src="view-0.png" width="640">

```sel
:landscape well ; -3..3, -3..3
```

nothing lower than the answer in this window

<img src="view-1.png" width="640">

```sel
:contour V(x, y) ; x=-3..3, y=-3..3 arrows
```

V(x, y): from -2.0666 at (1.1, 1.1) to 2.1348 at (-2.35, -3)

<img src="view-2.png" width="640">

```math
\begin{aligned}
\min_{x,y}\ V(x,y),\qquad V&=0.08\,(x^2+y^2)+0.45\sin2.1x\,\cos2.1y+0.55\cos\big(1.7\sqrt{x^2+y^2+0.2}\big) \\
&\quad-1.6\,e^{-(x-1.2)^2-(y-0.9)^2}-1.4\,e^{-(x+1.3)^2-(y-1)^2}-1.3\,e^{-(x-0.2)^2-(y+1.4)^2}
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
V(x, y) = 0.08 * (x^2 + y^2)
        + 0.45 * sin(2.1 * x) * cos(2.1 * y)
        - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2))
        - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2))
        - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2))
        + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))

well = @[x: R, y: R] V(x, y)
well via lbfgs >> newton start x: 1.0, y: 0.8

picture[j: 0..120, i: 0..120] = V(i / 20 - 3, j / 20 - 3)

-- plotting code follows
:dark
:panel the deepest of three valleys ; x ; y
:add image V(x, y) ; x=-3..3, y=-3..3 ; cmap=magma, bar
:add lines V(x, y) ; x=-3..3, y=-3..3 ; levels=18
:add points [[1.0, 0.8]] ; size=40, color=#8fd3ff, as start
well
:add points [[x, y]] ; size=110, color=white, as the answer
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=wells)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`well.x`** -- well.x  [solve well] = 1.082137476

**`well.y`** -- well.y  [solve well] = 1.099930218

