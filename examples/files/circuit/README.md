# circuit

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/circuit/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/circuit/circuit.png" width="440"> |

*default chose `bridge` -- 'v' is the only drawable value in the witness*  
*argmin bridge: objective 0.0083802 via lbfgs >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin bridge: objective 0.0083802 via lbfgs >> newton, converged

<img src="view-0.png" width="640">

```math
\min_{v}\ \tfrac12\sum_e g_e\,(B^{\mathrm r}v+s^{\mathrm r})_e^2+\sum_d\Big(I_sV_T\big(e^{u_d/V_T}-1\big)-I_s\,u_d\Big),\qquad u=B^{\mathrm d}v+s^{\mathrm d}\quad\text{(the co-content; its stationarity is KCL)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- DC operating point of a diode bridge. SPICE Newton-iterates Kirchhoff's
-- equations and famously needs rescue heuristics; for voltage-controlled
-- monotone elements the same point is the argmin of the circuit's
-- co-content (Millar 1951): each resistor contributes half g (dv)^2, each
-- diode the integral of Shockley's law -- and that sum is convex, so the
-- solve carries a certificate where SPICE has folklore.

-- the Graetz bridge: four diodes between a source and a load
-- math: \min_{v}\ \tfrac12\sum_e g_e\,(B^{\mathrm r}v+s^{\mathrm r})_e^2+\sum_d\Big(I_sV_T\big(e^{u_d/V_T}-1\big)-I_s\,u_d\Big),\qquad u=B^{\mathrm d}v+s^{\mathrm d}\quad\text{(the co-content; its stationarity is KCL)}

Br   = [[-1, 0, 0], [0, 1, -1], [0, 1, 0], [0, 0, 1]]
sr   = [5.0, 0, 0, 0]
gr   = [0.01, 0.001, 1e-6, 1e-6]
Bd   = [[1, -1, 0], [0, -1, 0], [-1, 0, 1], [0, 0, 1]]
sd   = [0.0, 0, 0, 0]
mr   = 4
md   = 4
nf   = 3
isat = 1e-9
vt   = 0.025

bridge = @[v: [nf]] 0.5 * sum(gr * (Br v + sr)^2)
       + sum(isat * vt * (exp((Bd v + sd) / vt) - 1) - isat * (Bd v + sd))

bridge via lbfgs >> newton

-- plotting code follows
bridge
:panel the bridge's node voltages ; ; volts
:add bars v ; each, as n1, n2, n3
drop = Br v
:panel voltage across each diode ; ; volts
:add bars Bd v + sd ; each, as D1, D2, D3, D4
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=circuit)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`bridge.v`** -- bridge.v  [solve bridge]: 3 points

<img src="artifact-0-bridge.v.png" width="560">

