# schmitt

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/schmitt/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schmitt/schmitt.png" width="440"> |

*default chose `plain` -- 'h' is the only drawable value in the witness*  
*argmin plain: objective 5.88794e-05 via lbfgs(1500) >> newton, converged, equation RMS 7.7e-03 (NOT satisfied)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin schmitt: objective 2.58988e-05 via lbfgs(1500) >> newton, converged, equation RMS 5.1e-03 (NOT satisfied)

<img src="view-0.png" width="640">

```math
\min_{v}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- A plain inverting gate vs an inverting Schmitt trigger, on one slow
-- noisy ramp. Contributed from a live run (2026-12-17); the staged
-- solve (seed the bistable trigger with the plain gate's solution) is
-- ours -- from a cold start the trigger's least-squares landscape has
-- local minima with the wrong switch times, which is what the
-- contributed NOT-CONVERGED run had found.
--
-- Plain NOT gate (beta = 0): one threshold at Vref, so input noise
-- near the threshold makes the output bounce.
--   tau v' + v = Vdd/2 (1 + tanh(G (Vref - vin)))
--
-- Schmitt trigger (beta > 0): positive feedback moves the reference
-- with the output, splitting the threshold into VT+ and VT-:
--   v+ = (1 - beta) Vref + beta v
--   tau v' + v = Vdd/2 (1 + tanh(G (v+ - vin)))
--
-- v(t) = Vdd + t h(t) builds in the initial state v(0) = Vdd.

-- math: \min_{v}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)

Vdd    = 3.3
Vref   = 1.65
G      = 9.0
tau    = 0.014
beta_s = 0.22

ramp(t)  = 0.25 + 2.8 * (1.0 - sqrt((2.0 * t - 1.0)^2 + 0.004))
noise(t) = 0.14 * sin(2.0 * pi * 15.0 * t) + 0.09 * sin(2.0 * pi * 23.0 * t + 0.7)
vin(t)   = ramp(t) + noise(t)

gate_res(h, beta) =
  int[t: 0.0..1.0] (tau * vp(t) + v(t) - target(t))^2
  where v(t)      = Vdd + t * h(t)
        vp(t)     = '[t] v(t)
        vplus(t)  = (1.0 - beta) * Vref + beta * v(t)
        target(t) = Vdd * 0.5 * (1.0 + tanh(G * (vplus(t) - vin(t))))

plain   = @[h: R -> R] gate_res(h, 0.0)
schmitt = @[h: R -> R] gate_res(h, beta_s)

-- cheb(256): the gate's tau = 0.014 edges sit mid-domain, where the
-- Chebyshev points are sparsest; 128 converges too (review F53) but its
-- waveform is 0.064 V from scipy, outside the 0.05 V check, with ~70x
-- the residual -- accuracy, not convergence, is the reason for 256
plain   via lbfgs(1500) >> newton disc h: cheb(256) quad 640
schmitt via lbfgs(1500) >> newton disc h: cheb(256) quad 640

-- plotting code follows
:dark
vg(h, t) = Vdd + t h(t)
plain
:start h = h(t)
plain
schmitt
:panel one slow noisy edge, two gates ; cycle ; volts
:add curve vin(t) ; t=0..1, n=1001 ; color=gray, as input
plain
:add curve vg(h, t) ; t=0..1, n=1601 ; color=#ff7eb0, as plain NOT gate
schmitt
:add curve vg(h, t) ; t=0..1, n=1601 ; color=#45d6a6, as Schmitt trigger
:panel feedback opens the loop ; input (V) ; output (V)
plain
:add path [vin(t), vg(h, t)] ; t=0..1, n=1601 ; color=#ff7eb0, as plain NOT gate
schmitt
:add path [vin(t), vg(h, t)] ; t=0..1, n=1601 ; color=#45d6a6, as Schmitt trigger
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=schmitt)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`plain.h`** -- plain.h  [solve plain]: 601 points

<img src="artifact-0-plain.h.png" width="560">

**`schmitt.h`** -- schmitt.h  [solve schmitt]: 601 points

<img src="artifact-1-schmitt.h.png" width="560">

