# allencahn

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/allencahn/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/allencahn/allencahn.png" width="440"> |

*default chose `ac` -- 'u' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin ac: objective 0.495376 via lbfgs(500) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin ac: objective 0.495376 via lbfgs(500) >> newton, converged

<img src="view-0.png" width="640">

```math
\min_{v}\ \int_{-1}^{1}\int_{-1}^{1}\Big(\tfrac{\varepsilon^2}{2}|\nabla u|^2 + \tfrac14\,(u^2-1)^2\Big)\,dx\,dy,\qquad u = (x^2{-}y^2) + (1{-}x^2)(1{-}y^2)\,v
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Allen-Cahn on the square, twice.
--
-- 'ac' is frustrated: the boundary term x^2 - y^2 forces the +1 phase on
-- the left and right edges and the -1 phase on the top and bottom, so the
-- two phases must meet somewhere inside. The minimum is a bridge -- one
-- phase connects its two edges through the centre, the other is cut in
-- two -- and there are two of them, images of each other under a quarter
-- turn. A cold start lands on one, with a positive-definite Hessian.
--
-- 'well' is the bare double well. The uniform state u = 0 is a perfect
-- stationary point and a perfect saddle: from a cold start the solver
-- says so and refuses (the witness suggests seeds); with seeds it drops
-- into a pure phase at essentially zero energy.

-- math: \min_{v}\ \int_{-1}^{1}\int_{-1}^{1}\Big(\tfrac{\varepsilon^2}{2}|\nabla u|^2 + \tfrac14\,(u^2-1)^2\Big)\,dx\,dy,\qquad u = (x^2{-}y^2) + (1{-}x^2)(1{-}y^2)\,v

eps = 0.14

ac = @[v: (R, R) -> R]
  int[x: -1..1, y: -1..1] (
    0.5 * eps^2 * (dx(u)(x, y)^2 + dy(u)(x, y)^2)
    + 0.25 * (u(x, y)^2 - 1.0)^2
  )
  where u(x, y) = (x^2 - y^2) + (1.0 - x^2) * (1.0 - y^2) * v(x, y)

ac via lbfgs(500) >> newton disc v: cheb(18, 18) quad 28

well = @[u: (R, R) -> R]
  int[x: -1..1, y: -1..1] (
    0.5 * eps^2 * (dx(u)(x, y)^2 + dy(u)(x, y)^2)
    + 0.25 * (u(x, y)^2 - 1.0)^2
  )

well via lbfgs(400) seeds 3 disc u: cheb(16, 16) quad 24

-- plotting code follows
ac
:panel the bridge between two walls ; x ; y
:add image u(x, y) ; x=-1..1, y=-1..1 ; bar
:add lines u(x, y) ; x=-1..1, y=-1..1 ; levels=3
:panel across the wall ; y ; u(0, y)
:add curve u(0.0, y) ; y=-1..1 ; as solved
:add curve tanh((y + 0.8) / (eps sqrt(2))) ; y=-1..0 ; dashed, as one flat wall
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=allencahn)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`well.u`** -- well.u  [solve well]: 161x161

<img src="artifact-0-well.u.png" width="560">

**`ac.v`** -- ac.v  [solve ac]: 161x161

<img src="artifact-1-ac.v.png" width="560">

