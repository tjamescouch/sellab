# schmitt

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/schmitt/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schmitt/schmitt.png" width="440"> |

*default chose `plain` -- 'h' is the only drawable value in the witness*  
*argmin plain: objective 5.88794e-05 via lbfgs(1500) >> newton, converged, equation RMS 7.7e-03 (NOT satisfied)*

```math
\min_{v}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)
```

<details><summary>the program (paste it into sellab)</summary>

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
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=schmitt)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`plain.h`** -- plain.h  [solve plain]: 601 points

<img src="artifact-0-plain.h.png" width="560">

