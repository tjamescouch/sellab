# heavyfilm

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/heavyfilm/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/heavyfilm/heavyfilm.png" width="440"> |

*default chose `film` -- 'u' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin film: objective 0.956182 via newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

film over k: 14 of 14 converged

<img src="view-0.png" width="640">

```sel
:landscape
```

nothing lower than the answer in this window

<img src="view-1.png" width="640">

```sel
:spectrum
```

144 curvatures from 1.203e-06 to 0.6025; all positive; condition number 5.01e+05; 2 equal at 1.67756e-06, 36 such groups

<img src="view-2.png" width="640">

```math
\min_{v}\ \int_0^1\int_0^1 (1 + k\,u)\,\sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A soap film heavy enough to sag, hung in a flat square frame. Surface
-- tension pulls it toward least area and gravity pulls it down. A patch at
-- height u costs its area times (1 + k u): one part tension, k parts weight.
--
-- k is the load, (density * g * thickness * frame side) / (2 * tension).
-- At k = 0 this is soapfilm.sel with a flat wire. Past k = 1.992 the film
-- cannot hold itself up: no minimum is left, and the solve is NOT converged.
--
-- The film hangs at a local minimum. Far enough below the frame the cost of
-- more area turns negative, so nothing is lowest overall at any k > 0.

-- math: \min_{v}\ \int_0^1\int_0^1 (1 + k\,u)\,\sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)

k = 1.5
g(x, y) = 0                              -- the frame: flat and level

film = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] (1 + k u(x, y)) sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
film via newton disc v: cheb(12, 12)

-- plotting code follows
:panel k = 1.9, near the heaviest film ; ; ; view=22/-60
k = 1.9
film
:add surface u(x, y) ; x=0..1, y=0..1
k = 0.0
:panel the sag, as the film gets heavier ; load k ; sag at the centre
:add follow film k=0..1.95 (14) plot 0 - v(0.5, 0.5) / 16
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=heavyfilm)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`film.v`** -- film.v  [solve film]: 161x161

<img src="artifact-0-film.v.png" width="560">

