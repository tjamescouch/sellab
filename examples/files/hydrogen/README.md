# hydrogen

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/hydrogen/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/hydrogen/hydrogen.png" width="440"> |

*solved `h1s`; the program's own `picture` definition drew it*  
*argmin h1s: objective -0.5 via newton, converged, violation 5.5e-12*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin stark: objective -2.25 via newton, converged

<img src="view-0.png" width="640">

```math
\mathrm{h1s}:\quad\min_{w_1} \int_0^{R_m}\Big(\tfrac12 u'(r)^2-\frac{u(r)^2}{r}\Big)dr\quad\text{s.t.}\quad\int_0^{R_m}u^2=1,\qquad u(r)=\frac{r\,(R_m-r)\,w_1(r)}{225}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
Rm = 30.0
env(r) = r * (Rm - r) / 225.0
rad(w)  = \r. env(r) * w(r)
drad(w) = \r. '[r] rad(w)(r)
sk1(r) = exp(-r)
sk2(r) = (1.0 - r / 2.0) * exp(-r / 2.0)

h1s = @[w1: R -> R] int[r: 0.0..Rm] (0.5 * drad(w1)(r)^2 - (r * (Rm - r)^2 / 50625.0) * w1(r)^2)
  st int[r: 0.0..Rm] rad(w1)(r)^2 = 1
h1s via newton disc w1: cheb(56) quad 96 start w1: sk1

h2s = @[w2: R -> R] int[r: 0.0..Rm] (0.5 * drad(w2)(r)^2 - (r * (Rm - r)^2 / 50625.0) * w2(r)^2)
  st int[r: 0.0..Rm] rad(w2)(r)^2 = 1,
     int[r: 0.0..Rm] rad(w2)(r) * rad(w1)(r) = 0
h2s via newton disc w2: cheb(56) quad 96 start w2: sk2

pf(g)  = \r. r^2 * (Rm - r) * g(r) / 4000.0
dpf(g) = \r. '[r] pf(g)(r)
stark = @[g: R -> R] (4.0 * pi / 3.0) * ((int[r: 0.0..Rm] (0.5 * dpf(g)(r)^2 + (r * (Rm - r) * g(r) / 4000.0)^2 - r^3 * ((Rm - r) * g(r) / 4000.0)^2 + 0.5 * pf(g)(r)^2))
        + (2.0 / sqrt(4.0 * pi)) * (int[r: 0.0..Rm] pf(g)(r) * r * rad(w1)(r)))
stark via newton disc g: cheb(56) quad 96

-- xaxis: r  (Bohr radii)
picture[i: 0..240] = rad(w1)(ri)^2
  where ri = Rm * i / 240
picture_x[i: 0..240] = Rm * i / 240

-- plotting code follows
:dark
h2s
stark
:panel radial density ; r (Bohr radii) ; probability ; xlim=0..16
:add curve rad(w1)(r)^2 ; r=0..16 ; as 1s
:add curve rad(w2)(r)^2 ; r=0..16 ; as 2s
tilt(x, z) = rad(w1)(q) pf(g)(q) z / q^3 where q = sqrt(x^2 + z^2) + 0.02
:panel the charge shifts against the field ; x ; z
:add image tilt(x, z) ; x=-6..6, z=-6..6
:add lines tilt(x, z) ; x=-6..6, z=-6..6
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=hydrogen)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`h1s.w1`** -- h1s.w1  [solve h1s]: 601 points

<img src="artifact-0-h1s.w1.png" width="560">

**`h2s.w2`** -- h2s.w2  [solve h2s]: 601 points

<img src="artifact-1-h2s.w2.png" width="560">

**`stark.g`** -- stark.g  [solve stark]: 601 points

<img src="artifact-2-stark.g.png" width="560">

