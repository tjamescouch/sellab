# overdrive

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/overdrive/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/overdrive/overdrive.png" width="440"> |

*default chose `overdrive` -- 'vout' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin overdrive: objective 1.27572e-15 via lbfgs(600) >> newton, converged, violation 1.2e-15, equation RMS 3.6e-08*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin overdrive: objective 2.44137e-09 via lbfgs(600) >> newton, converged, violation 2.2e-16, equation RMS 4.9e-05

<img src="view-0.png" width="640">

```math
\min_{u}\ \int_0^1\Big(\tfrac{v_{\mathrm{in}}-v_-}{R_{\mathrm{in}}}+\tfrac{v_{\mathrm{out}}-v_-}{R_f}+i_D(v_{\mathrm{out}}-v_-)+C_f\tfrac{d}{dt}(v_{\mathrm{out}}-v_-)\Big)^2dt\ \ \text{s.t.}\ u(0)=u(1),\qquad v_-=\tfrac{u}{A},\ v_{\mathrm{out}}=-V_{\mathrm{rail}}\tanh\tfrac{u}{V_{\mathrm{rail}}}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
Vin   = 0.25
Rin   = 1.0
Rf    = 10.0
Cf    = 0.04
A     = 500.0
Vrail = 4.5
Is    = 1e-6
nVt   = 0.048

vin(t) = Vin * sin(2.0 * pi * t)
i_diode(vd) = 2.0 * Is * sinh(0.95 * tanh(vd / 0.95) / nVt)

overdrive = @[u: R -> R]
  int[t: 0.0..1.0] (
    (vin(t) - u(t) / A) / Rin
    + (vout(t) - u(t) / A) / Rf
    + i_diode(vout(t) - u(t) / A)
    + Cf * dvdf(t)
  )^2
  st u(0) = u(1)
  where vout(t) = -Vrail * tanh(u(t) / Vrail)
        vd(t)   = vout(t) - u(t) / A
        dvdf(t) = '[t] vd(t)

overdrive via lbfgs(600) >> newton disc u: cheb(128) quad 320

-- plotting code follows
:dark
:panel the clipped output ; cycle ; volts
:add curve vin(t) ; t=0..1 ; dashed, color=gray, as input
overdrive
:add curve vout(t) ; t=0..1 ; color=#ffcf4d, as 0.25 V in
:panel output against input, with the capacitor's lag ; input (V) ; output (V)
:add path [vin(t), vout(t)] ; t=0..1 ; color=#ffcf4d, as 0.25 V in
Vin = 0.5
overdrive
:add path [vin(t), vout(t)] ; t=0..1 ; color=#ff7eb0, as 0.5 V in
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=overdrive)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`overdrive.u`** -- overdrive.u  [solve overdrive]: 601 points

<img src="artifact-0-overdrive.u.png" width="560">

