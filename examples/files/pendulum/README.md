# pendulum

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/pendulum/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/pendulum/pendulum.png" width="440"> |

*default chose `swing` -- 'th' is the only drawable value in the witness*  
*argmin swing: objective 1.47931e-07 via newton, converged, violation 1.4e-14, equation RMS 8.6e-05*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```math
\min_{\theta}\ \int_0^{20}\big(\theta''(t) + c\,\theta'(t) + \sin\theta(t)\big)^2\,dt,\qquad \theta(0)=\theta_0,\ \ \theta'(0)=0
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A damped nonlinear pendulum: choose the motion th: R -> R minimising the
-- squared ODE residual
--     th'' + c th' + sin(th) = 0,    th(0) = th0,  th'(0) = 0.
-- Solving an ODE as an argmin over a function is not a numerically gentle
-- method, yet the Chebyshev solution matches an RK45 integration to ~1e-5
-- even when launched near the inverted saddle (run.py checks, and draws the
-- phase portrait: trajectories spiralling through the vector field).
-- th0 below is a working default, so the program runs as pasted;
-- run.py replaces it (p.edit) to solve the whole family of starts.

-- math: \min_{\theta}\ \int_0^{20}\big(\theta''(t) + c\,\theta'(t) + \sin\theta(t)\big)^2\,dt,\qquad \theta(0)=\theta_0,\ \ \theta'(0)=0

c   = 0.25
th0 = 2.4

swing = @[th: R -> R] int[t: 0..20] (th''(t) + c th'(t) + sin(th(t)))^2
          st  th(0) = th0,  th'(0) = 0
swing via lsq disc th: cheb(48)

-- plotting code follows
:panel every swing spirals into rest ; angle ; angular velocity ; xlim=-3.5..3.5, ylim=-2.9..2.9
:add stream [a, 0 - c a - sin(h)] ; h=-3.5..3.5, a=-2.9..2.9 ; plain, color=lightgray
th0 = 0.8
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 0.8
th0 = 1.6
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 1.6
th0 = 2.4
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 2.4
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=pendulum)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`swing.th`** -- swing.th  [solve swing]: 601 points

<img src="artifact-0-swing.th.png" width="560">

