# optimizers

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/optimizers/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/optimizers/optimizers.png" width="440"> |

*default chose `fit` -- 'p' is the only drawable value in the witness*  
*argmin fit: objective 7.44071e-10 via rule(mom), no convergence verdict (fixed budget)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin fit: objective 7.44071e-10 via rule(mom), no convergence verdict (fixed budget)

<img src="view-0.png" width="640">

```math
\min_{p}\ (1-p_1)^2+100\,(p_2-p_1^2)^2,\qquad x_{k+1}=x_k-\eta\,(\beta\,m_k+\nabla f(x_k)),\ \ m_{k+1}=\beta\,m_k+\nabla f(x_k)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Three optimizers written in SEL, raced down the Rosenbrock valley.
--
-- A step rule is an ordinary function (x, g, state...) -> (x', state'...);
-- `via rule(mom) steps 500` hands it the optimizer's seat, and the runtime
-- keeps the gradient, the scan and the witness. The same updates written as
-- explicit-range recurrences give the full trajectories for the picture --
-- and a check: the rule machinery and the hand-written recurrence must land
-- on the same point exactly.

-- math: \min_{p}\ (1-p_1)^2+100\,(p_2-p_1^2)^2,\qquad x_{k+1}=x_k-\eta\,(\beta\,m_k+\nabla f(x_k)),\ \ m_{k+1}=\beta\,m_k+\nabla f(x_k)

p0 = [-1.5, 1.8]               -- the start, high on the valley wall

lo(p) = (1 - p[0])^2 + 100 (p[1] - p[0]^2)^2
g(p)  = '[p] lo(p)

gd(x, gr)     = x - 0.0015 gr
mom(x, gr, m) = (x - 0.0015 (0.95 m + gr), 0.95 m + gr)
sgn(x, gr, m) = (x - 0.01 sign(0.9 m + gr), 0.9 m + gr)

fit = @[p: [2]] lo(p)
fit via rule(mom) steps 500 start p: p0

-- the same updates as recurrences: the trajectories
xg[k: 0..500] = xg[k-1] - 0.0015 g(xg[k-1])
xg[0] = p0

xm[k: 0..500] = xm[k-1] - 0.0015 (0.95 mm[k-1] + g(xm[k-1]))
mm[k: 0..500] = 0.95 mm[k-1] + g(xm[k-1])
xm[0] = p0
mm[0] = [0.0, 0.0]

xs[k: 0..500] = xs[k-1] - 0.01 sign(0.9 ms[k-1] + g(xs[k-1]))
ms[k: 0..500] = 0.9 ms[k-1] + g(xs[k-1])
xs[0] = p0
ms[0] = [0.0, 0.0]

-- plotting code follows
fit
:panel three rules on one valley ; p0 ; p1 ; xlim=-2..2, ylim=-1..3
:add image log(1 + lo([a, b])) ; a=-2..2, b=-1..3 ; cmap=gray
:add path xg ; color=#4fb3f0, as gradient descent
:add path xm ; color=#e63946, as momentum
:add path xs ; color=#ffb03b, as sign-momentum
:add points [[1.0, 1.0]] ; size=120, color=white
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=optimizers)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.p`** -- fit.p  [solve fit, NOT converged]: 2 points

<img src="artifact-0-fit.p.png" width="560">

