# blowup

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/blowup/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/blowup/blowup.png" width="440"> |

*solved `mode0`; the program's own `picture` definition drew it*  
*argmin mode0: objective 5.27714e-07 via newton, converged, equation RMS 4.2e-04*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

3 solves: all converged

<img src="view-0.png" width="640">

```math
\min_{F,\,\lambda}\ \int_0^{L}\big(F''(y)-\tfrac{y}{2}F'(y)-\lambda F(y)+F(y)^3\big)^2\,dy\qquad\text{(three branches, selected by constraints on }\lambda\text{ and }F\text{)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Self-similar blow-up profiles F(y) and eigenvalues lam of a nonlinear
-- reaction-diffusion PDE (u_t = u_xx + u^3) solved jointly in SEL:
--
--   F''(y) - 0.5 * y * F'(y) - lam * F(y) + F(y)^3 = 0
--
-- with F'(0) = 0, F(0) = A, F(L) = 0. Fixing the peak amplitude A leaves a
-- discrete ladder of self-similar modes (sign-changing, monotone bell, and
-- hollow-core peak), each at its own quantized eigenvalue lam_k.

-- the similarity scales live here; reference.py pins the same values
-- math: \min_{F,\,\lambda}\ \int_0^{L}\big(F''(y)-\tfrac{y}{2}F'(y)-\lambda F(y)+F(y)^3\big)^2\,dy\qquad\text{(three branches, selected by constraints on }\lambda\text{ and }F\text{)}

L = 3.0
A = 1.2

res(v, lam) = int[y: 0.0..L] (Fpp(y) - 0.5 * y * Fp(y) - lam * F(y) + F(y)^3)^2
  where F(y)  = (1.0 - (y / L)^2) * (A + y^2 * v(y))
        Fp(y) = '[y] F(y)
        Fpp(y)= '[y] Fp(y)

-- 1. Zero-crossing mode (lam < 0)
mode0 = @[v: R -> R, lam: R] res(v, lam)
  st (1.0 - (2.5 / L)^2) * (A + 2.5^2 * v(2.5)) <= -0.5

-- 2. Positive monotone bell (0.2 <= lam <= 1.6)
mode1 = @[v: R -> R, lam: R] res(v, lam)
  st lam >= 0.2, lam <= 1.6

-- 3. Hollow-core mode with off-center peak (lam >= 1.8)
mode2 = @[v: R -> R, lam: R] res(v, lam)
  st lam >= 1.8

mode0 via newton disc v: cheb(20) quad 40 start lam: -0.4
mode1 via newton disc v: cheb(20) quad 40 start lam: 0.9
mode2 via newton disc v: cheb(22) quad 44 start lam: 2.4

-- 4. The ladder (blow-up ladder report, 17 Dec 2026): hold lam fixed as
-- data and the mode hunt becomes a 1-D landscape -- min over v of
-- res(v, lam) dips to zero exactly at the eigenvalues. run.py sweeps
-- lam0 across the window, then polishes each dip with the joint
-- selection below, v and lam free together, seeded from the dip.
lam0 = 0.0
scan = @[vs: R -> R] res(vs, lam0)
scan via newton disc vs: cheb(28) quad 40

polish = @[vp: R -> R, lamp: R] res(vp, lamp)
polish via newton disc vp: cheb(44) quad 60

-- the picture: the blow-up profile F(y) itself, not the ansatz helper v
-- xaxis: y  (similarity variable)
picture[i: 0..240] = (1.0 - (yi / L)^2) * (A + yi^2 * v(yi))
  where yi = L * i / 240
picture_x[i: 0..240] = L * i / 240

-- plotting code follows
Fs(v, y) = (1.0 - (y / L)^2) * (A + y^2 * v(abs(y)))
:panel self-similar profiles ; y ; F(y)
mode0
:add curve Fs(v, y) ; y=-3..3 ; as mode 0
mode2
:add curve Fs(v, y) ; y=-3..3 ; as mode 2
mode1
:add curve Fs(v, y) ; y=-3..3 ; as mode 1
wave(v, x, s) = select(abs(x / sqrt(1 - s)) < L, Fs(v, min(max(x / sqrt(1 - s), 0 - L), L)) / sqrt(1 - s), 0)
:panel mode 1 collapsing in finite time ; x ; u(x, t)
:add curve wave(v, x, 0.0) ; x=-2.5..2.5 ; as t = 0
:add curve wave(v, x, 0.8) ; x=-2.5..2.5 ; as t = 0.8
:add curve wave(v, x, 0.95) ; x=-2.5..2.5 ; as t = 0.95
:add curve wave(v, x, 0.99) ; x=-2.5..2.5 ; as t = 0.99
:panel log(1 + |u|), closing on a point ; x ; t
:add image log(1 + abs(wave(v, x, s))) ; x=-2.4..2.4, s=0..0.995 ; cmap=inferno, aspect=auto
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=blowup)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`mode0.v`** -- mode0.v  [solve mode0]: 601 points

<img src="artifact-0-mode0.v.png" width="560">

**`mode0.lam`** -- mode0.lam  [solve mode0] = -0.4108969405

**`mode2.v`** -- mode2.v  [solve mode2]: 601 points

<img src="artifact-2-mode2.v.png" width="560">

**`mode2.lam`** -- mode2.lam  [solve mode2] = 2.448862489

**`mode1.v`** -- mode1.v  [solve mode1]: 601 points

<img src="artifact-4-mode1.v.png" width="560">

**`mode1.lam`** -- mode1.lam  [solve mode1] = 0.9858629361

