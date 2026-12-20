# color

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/color/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/color/color.png" width="440"> |

*default chose `upsample` -- 'R' is the only drawable value in the witness*  
*argmin upsample: objective 1.01537 via newton, converged, violation 7.9e-10*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```sel
:resid upsample
```

0 of 48 inequalities tight, 3 equalities held to 3.3e-10

<img src="view-1.png" width="640">

```math
\min_{R}\ \int_0^1 R'(t)^2\,dt\quad\text{s.t.}\quad \int \bar x R = X,\ \int \bar y R = Y,\ \int \bar z R = Z,\quad 0 \le R \le 1
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Spectral upsampling. A renderer is handed a target color as three
-- tristimulus integrals, and must choose a full reflectance spectrum
-- R(t) that produces it -- underdetermined, since infinitely many
-- metameric spectra match the same three numbers. The physically
-- sensible pick is the smoothest curve that stays a real reflectance,
-- between 0 (black) and 1 (perfect white), so the surface behaves
-- under lights the artist never tested.
--
-- t spans the visible band, 400nm (t = 0) to 700nm (t = 1). The
-- color-matching lobes are analytic stand-ins for the CIE curves.
--
-- Data: Xt, Yt, Zt, the target tristimulus integrals. The defaults
-- are the coral target; run.py re-solves with each target's values.

-- math: \min_{R}\ \int_0^1 R'(t)^2\,dt\quad\text{s.t.}\quad \int \bar x R = X,\ \int \bar y R = Y,\ \int \bar z R = Z,\quad 0 \le R \le 1

Xt = 0.18
Yt = 0.11
Zt = 0.04

cmf_x(t) = 1.05 * exp(-((t - 0.68) / 0.13)^2) + 0.35 * exp(-((t - 0.16) / 0.08)^2)
cmf_y(t) = 1.00 * exp(-((t - 0.50) / 0.14)^2)
cmf_z(t) = 1.70 * exp(-((t - 0.18) / 0.10)^2)

upsample = @[R: R -> R]
  int[t: 0..1] R'(t)^2
  st int[t: 0..1] cmf_x(t) * R(t) = Xt,
     int[t: 0..1] cmf_y(t) * R(t) = Yt,
     int[t: 0..1] cmf_z(t) * R(t) = Zt,
     R(t) >= 0,
     R(t) <= 1

upsample via newton disc R: cheb(24) quad 40

-- plotting code follows
:panel the three colour-matching lobes ; t (400 to 700 nm)
:add curve cmf_x(t) ; t=0..1 ; color=#c1121f, as x
:add curve cmf_y(t) ; t=0..1 ; color=#4b8b5a, as y
:add curve cmf_z(t) ; t=0..1 ; color=#2a6f97, as z
:panel the smoothest reflectance for each colour ; t (400 to 700 nm) ; R(t) ; ylim=0..1
upsample
:add curve R(t) ; t=0..1 ; color=#e2654a, as coral
Xt = 0.1
Yt = 0.15
Zt = 0.08
upsample
:add curve R(t) ; t=0..1 ; color=#6fbf73, as sage
Xt = 0.08
Yt = 0.07
Zt = 0.2
upsample
:add curve R(t) ; t=0..1 ; color=#7a86cf, as slate
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=color)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`upsample.R`** -- upsample.R  [solve upsample]: 601 points

<img src="artifact-0-upsample.R.png" width="560">

