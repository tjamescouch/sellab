# schmitt

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/schmitt/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schmitt/schmitt.png" width="440"> |

*solved `plain`; the program's own `picture` definition drew it*  
*argmin plain: objective 5.88794e-05 via lbfgs(1500) >> newton, converged, equation RMS 7.7e-03 (NOT satisfied)*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin schmitt: objective 2.58988e-05 via lbfgs(1500) >> newton, converged, equation RMS 5.1e-03 (NOT satisfied)

<img src="view-0.png" width="640">

```math
\min_{h}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v(t)=V_{dd}+t\,h(t),\quad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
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

plain   via lbfgs(1500) >> newton disc h: cheb(256) quad 640
schmitt via lbfgs(1500) >> newton disc h: cheb(256) quad 640

-- xaxis: cycle t
picture[i: 0..600] = Vdd + i / 600 * plain(i / 600)
picture_x[i: 0..600] = i / 600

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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=schmitt)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`plain.h`** -- plain.h  [solve plain]: 601 points

<img src="artifact-0-plain.h.png" width="560">

**`schmitt.h`** -- schmitt.h  [solve schmitt]: 601 points

<img src="artifact-1-schmitt.h.png" width="560">

