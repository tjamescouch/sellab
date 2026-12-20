# lqr

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/lqr/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/lqr/lqr.png" width="440"> |

*solved `lqr`; the program's own `picture` definition drew it*  
*argmin lqr: objective 69.2179 via newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin lqr: objective 69.2179 via newton, converged

<img src="view-0.png" width="640">

```sel
:spectrum lqr
```

40 curvatures from 1.005 to 663.6; all positive; condition number 660

<img src="view-1.png" width="640">

```math
\min_{u}\ \sum_{t=0}^{H-1}\big(x_{t+1}^{ \top}Q\,x_{t+1}+u_t^{ \top}R\,u_t\big)+x_H^{ \top}Q_f\,x_H\quad\text{s.t.}\quad x_{t+1}=A\,x_t+B\,u_t,\ x_0\ \text{given}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Finite-horizon LQR on a double integrator: position p, velocity v,
-- controllable acceleration u. Move to the origin, paying for state error
-- and control effort:
--
--   min over u[0..H-1] of  sum_t (x[t+1]' Q x[t+1] + u[t]' R u[t])
--                          + x[H]' Qf x[H]
--   with x[t+1] = A x[t] + B u[t], x[0] = x0.
--
-- The only decision variable is the control sequence: the trajectory is
-- the recurrence, so every candidate u is dynamically feasible by
-- construction (single shooting). The classic solution is the backward
-- Riccati recursion -- dynamic programming -- and reference.py runs it
-- independently; the argmin must land on the same controls.
--
-- The stage cost reads the successor state x[t+1] (the states the
-- controls can influence), which is also what lets the offsets infer
-- every index range from the data.
-- the double integrator, dt = 0.1, over H steps
-- math: \min_{u}\ \sum_{t=0}^{H-1}\big(x_{t+1}^{ \top}Q\,x_{t+1}+u_t^{ \top}R\,u_t\big)+x_H^{ \top}Q_f\,x_H\quad\text{s.t.}\quad x_{t+1}=A\,x_t+B\,u_t,\ x_0\ \text{given}

H  = 40
A  = [[1, 0.1], [0, 1]]
B  = [[0.005], [0.1]]
Q  = [[10, 0], [0, 1]]
R  = [[0.5]]
Qf = [[50, 0], [0, 10]]
x0 = [1.0, 0.0]

lqr = @[u: [H, 1]]
  (+[t] (x[t+1] . (Q x[t+1]) + u[t] . (R u[t]))) + x[H] . (Qf x[H])
  where x[t: 0..H] = A x[t-1] + B u[t-1], x[0] = x0

-- The objective is a strictly convex quadratic in u, so newton's first
-- step solves it: two iterations, the second to see the gradient vanish.
lqr via newton

-- the picture: the closed-loop trajectory the solved controls produce
picture[t: 0..H] = A picture[t-1] + B u[t-1]
picture[0] = x0

-- plotting code follows
lqr
:panel the trajectory ; step ; state
:add curve picture ; as position, velocity
:panel the control, one argmin ; step ; u
:add curve u[:, 0]
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=lqr)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`lqr.u`** -- lqr.u  [solve lqr]: 40x1

<img src="artifact-0-lqr.u.png" width="560">

