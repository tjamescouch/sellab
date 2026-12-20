# merton

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/merton/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/merton/merton.png" width="440"> |

*default chose `hjb` -- 'ht' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin hjb: objective 1.09285e-05 via adam(0.003, 20000), no convergence verdict (fixed budget), equation RMS 2.6e-03*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin hjb: objective 1.09285e-05 via adam(0.003, 20000), no convergence verdict (fixed budget), equation RMS 2.6e-03

<img src="view-0.png" width="640">

```math
\min_{h,p,q}\ \int_0^1\int_{-0.7}^{0.7}\Big(R_{\mathrm{HJB}}^2 + R_{\mathrm{FOC}}^2 + R_{\mathrm{env}}^2\Big)\,dx\,dt \;+\; 10\int_{-0.7}^{0.7}\big(h(1,x) - e^{-\rho}\big)^2\,dx
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- The same problem by dynamic programming: the Hamilton-Jacobi-Bellman
-- equation as a least-squares system.
--
-- Scale-free variables: x = log W, and the value is V(t, W) = -h(t, x) e^(-x)
-- (fully general -- h is just -W V). The unknowns are the value surface h and
-- both controls, pc (allocation) and qc (log consumption rate); the residual
-- is the PDE under the controls, the two first-order optimality conditions,
-- and the terminal condition h(1, x) = e^(-rho) -- four facts, one argmin.
-- g = h - h_x plays V_W's role, d2 = -2h + 3h_x - h_xx plays V_WW's.

-- math: \min_{h,p,q}\ \int_0^1\int_{-0.7}^{0.7}\Big(R_{\mathrm{HJB}}^2 + R_{\mathrm{FOC}}^2 + R_{\mathrm{env}}^2\Big)\,dx\,dt \;+\; 10\int_{-0.7}^{0.7}\big(h(1,x) - e^{-\rho}\big)^2\,dx

mu  = 0.08
r   = 0.02
sig = 0.3
rho = 0.05

hjb = @[h: (R, R) -> R, pc: (R, R) -> R, qc: (R, R) -> R]
    (int[t: 0..1, x: -0.7..0.7]
        ( (-ht(t, x) + (r + pc(t, x) (mu - r) - exp(qc(t, x))) g(t, x)
           + 0.5 sig^2 pc(t, x)^2 d2(t, x) - exp(-rho t - qc(t, x)))^2
        + ((mu - r) g(t, x) + pc(t, x) sig^2 d2(t, x))^2
        + (g(t, x) - exp(-rho t - 2 qc(t, x)))^2 ))
    + 10 int[x: -0.7..0.7] (h(1, x) - exp(-rho))^2
  where ht(t, x)  = '[t] h(t, x),
        hx(t, x)  = '[x] h(t, x),
        hxx(t, x) = '[x] hx(t, x),
        g(t, x)   = h(t, x) - hx(t, x),
        d2(t, x)  = -2 h(t, x) + 3 hx(t, x) - hxx(t, x)
hjb via adam(0.003, 20000) disc h: cheb(6, 6) disc pc: cheb(4, 4) disc qc: cheb(6, 6) quad 20

-- plotting code follows
hjb
:panel fraction in the risky asset ; t ; ; ylim=0..0.7
:add curve pc(t, 0.0) ; t=0..1 ; color=#c1121f, as HJB
:add curve (mu - r) / (2 sig^2) + 0 t ; t=0..1 ; dashed, color=gray, as closed form
:panel consumption rate c / W ; t
:add curve exp(qc(t, 0.0)) ; t=0..1 ; color=#c1121f
:panel the value function V(0, W) ; W
:add curve 0 - h(0.0, log(w)) / w ; w=0.55..1.95 ; color=#c1121f
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=merton)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`hjb.h`** -- hjb.h  [solve hjb, NOT converged]: 161x161

<img src="artifact-0-hjb.h.png" width="560">

**`hjb.pc`** -- hjb.pc  [solve hjb, NOT converged]: 161x161

<img src="artifact-1-hjb.pc.png" width="560">

**`hjb.qc`** -- hjb.qc  [solve hjb, NOT converged]: 161x161

<img src="artifact-2-hjb.qc.png" width="560">

