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
\min_{p,\,b}\ \frac1{23}\Big[\frac{1}{\sigma^2}\sum_m\Big(\frac{\hat T_m(S)-T_m}{T_m}\Big)^2+\lambda\,\|D_2\,p\|^2\Big]\quad\text{s.t.}\quad\textstyle\sum_k E_k S_k/2000=1,\qquad S_k=\mathrm{kram}_k\,p_k^2+b^2\,\mathrm{lines}_k
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
:use xray
Ev : [K]
kram : [K]
lines : [K]
KA : [MA, K]
KC : [MC, K]
mA : [MA]
mC : [MC]
sg : R
lam : R

eq(a, c) = 1.0 * (abs(a - c) < 0.5)
D2[i: 0..K-3, j: 0..K-1] = eq(j, i) - 2.0 * eq(j, i + 1) + eq(j, i + 2)

fit = @[p: [K], b: R]
  ((sum(((pa / pa[0] - mA) / mA)^2) + sum(((pc / pc[0] - mC) / mC)^2)) / sg^2
    + lam * sum((D2 p)^2)) / 23.0
  st +[k] Ev[k] * sp[k] / 2000.0 = 1.0
  where sp = kram * p^2 + b^2 * lines,
        pa = KA sp,
        pc = KC sp

p0[k: 0..K-1] = 1.0
fit via lbfgs >> lbfgs >> newton >> newton start p: p0, b: 0.1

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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=xray)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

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

