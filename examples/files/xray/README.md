# xray

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/xray/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/xray/xray.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 0.377008 via lbfgs >> lbfgs >> newton >> newton, converged, violation 4.0e-11*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin fit: objective 0.473325 via lbfgs >> lbfgs >> newton >> newton, converged, violation 3.7e-10

<img src="view-0.png" width="640">

```math
\min_{p,\,b}\ \frac{1}{M}\Big[\sum_m\frac{\big(\hat T_m(S)/T_m-1\big)^2}{\sigma^2}+\lambda\,\|D_2\,p\|^2\Big]\quad\text{s.t.}\quad\textstyle\sum_k E_k S_k=C,\qquad S_k=\mathrm{kram}_k\,p_k^2+b^2\,\mathrm{lines}_k
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use xray
-- Recover a 120 kVp X-ray tube spectrum from attenuation measurements:
-- an energy-integrating detector read behind 13 aluminium and 10 copper
-- thicknesses, 0.3% noise OF EACH READING -- so each residual is
-- divided by its reading: thick filters transmit 1.5%, and an absolute
-- weight would let their misfit hide (F92). The model is semi-empirical: the filtered
-- Kramers continuum ramp and the tungsten K-line positions are given; a
-- free non-negative profile p^2 reshapes the continuum (it has to find
-- the anode self-filtration the ramp leaves out), b^2 scales the lines.
--
-- The point of the example is what the data does and does not pin down:
-- the half-value layers and mean energy are identifiable, the K-line
-- share is not -- see run.py, which solves at two smoothing weights lam
-- and checks that both fit below the noise while disagreeing about the
-- lines.

-- math: \min_{p,\,b}\ \frac{1}{M}\Big[\sum_m\frac{\big(\hat T_m(S)/T_m-1\big)^2}{\sigma^2}+\lambda\,\|D_2\,p\|^2\Big]\quad\text{s.t.}\quad\textstyle\sum_k E_k S_k=C,\qquad S_k=\mathrm{kram}_k\,p_k^2+b^2\,\mathrm{lines}_k

Ev : [K]
kram : [K]
lines : [K]
KA : [MA, K]
KC : [MC, K]
mA : [MA]
mC : [MC]
sg : R
lam : R

-- second differences of the profile, for the smoothing term
eq(a, c) = 1.0 * (abs(a - c) < 0.5)
D2[i: 0..K-3, j: 0..K-1] = eq(j, i) - 2.0 * eq(j, i + 1) + eq(j, i + 2)

-- the spectrum's scale is fixed by the constraint (the detector ratios
-- cannot see it), chosen so the profile p sits at O(1)
-- the objective is chi-square PER READING (23 of them): an O(1)
-- objective keeps the gradient test meaningful -- the same lesson as
-- the O(1) envelopes in the quantum examples; the scale gauge is
-- likewise stated in O(1) units (divided by its value, 2000)
fit = @[p: [K], b: R]
  ((sum(((pa / pa[0] - mA) / mA)^2) + sum(((pc / pc[0] - mC) / mC)^2)) / sg^2
    + lam * sum((D2 p)^2)) / 23.0
  st +[k] Ev[k] * sp[k] / 2000.0 = 1.0
  where sp = kram * p^2 + b^2 * lines,
        pa = KA sp,
        pc = KC sp

p0[k: 0..K-1] = 1.0
fit via lbfgs >> lbfgs >> newton >> newton start p: p0, b: 0.1

-- the picture: the recovered spectrum itself, continuum plus K lines --
-- not the profile helper p
-- xaxis: E  (keV)
picture[k: 0..K-1] = kram[k] * p[k]^2 + b^2 * lines[k]
picture_x[k: 0..K-1] = Ev[k]

-- plotting code follows
fit
:panel both spectra fit the readings ; energy (keV) ; spectrum, for equal energy
:add curve picture / 2000 vs Ev ; color=#c1121f, as smoothing 30
lam = 10000.0
fit
:add curve picture / 2000 vs Ev ; color=#2a6f97, as smoothing 10000
:panel the readings, and the last fit ; reading ; detector signal ; logy
ra = KA picture
rc = KC picture
:add points mA ; color=#a07d2f, as aluminium
:add curve ra / ra[0] ; color=#a07d2f, as aluminium fit
:add points mC ; color=#5c4d7d, as copper
:add curve rc / rc[0] ; color=#5c4d7d, as copper fit
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=xray)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.p`** -- fit.p  [solve fit]: 109 points

<img src="artifact-0-fit.p.png" width="560">

**`fit.b`** -- fit.b  [solve fit] = 0.9550075791

**`data.Ev`** -- data.Ev  [data]: 109 points

<img src="artifact-2-data.Ev.png" width="560">

**`data.kram`** -- data.kram  [data]: 109 points

<img src="artifact-3-data.kram.png" width="560">

**`data.lines`** -- data.lines  [data]: 109 points

<img src="artifact-4-data.lines.png" width="560">

**`data.KA`** -- data.KA  [data]: 13x109

<img src="artifact-5-data.KA.png" width="560">

**`data.KC`** -- data.KC  [data]: 10x109

<img src="artifact-6-data.KC.png" width="560">

**`data.mA`** -- data.mA  [data]: 13 points

<img src="artifact-7-data.mA.png" width="560">

**`... 4 more`** -- artifact walk truncated

