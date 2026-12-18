# vortex

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/vortex/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/vortex/vortex.png" width="440"> |

*solved `viscous`; the program's own `picture` definition drew it*  
*argmin viscous: objective 3.90993e-23 via newton, converged, equation RMS 6.3e-12*

```math
\min_{\Gamma}\ \int_{r}\Big(\tfrac{\gamma}{2}\,r\,\Gamma'(r)+\nu\big(\Gamma''(r)-\tfrac{\Gamma'(r)}{r}\big)\Big)^2dr\qquad\text{(Burgers--Rott: strain against diffusion)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Steady axisymmetric 3D Navier-Stokes vortex (the Burgers-Rott family).
--
-- Fluid spirals inward (u_r = -0.5 * gam * r) while stretching along the
-- axis (u_z = gam * z), upward above z = 0 and downward below it. As parcels
-- move inward they conserve angular momentum and spin faster, balanced by
-- viscosity nu in the azimuthal Navier-Stokes momentum equation:
--
--   -0.5 * gam * r * g'(r) = nu * (g''(r) - g'(r) / r),   g(0) = 0, g(1) = 1
--
-- where g(r) = r * u_theta(r) is the circulation profile. Lowering viscosity
-- concentrates the swirl into a tighter, faster core.

-- math: \min_{\Gamma}\ \int_{r}\Big(\tfrac{\gamma}{2}\,r\,\Gamma'(r)+\nu\big(\Gamma''(r)-\tfrac{\Gamma'(r)}{r}\big)\Big)^2dr\qquad\text{(Burgers--Rott: strain against diffusion)}

gam     = 2.0                  -- the strain rate of the axial stretching
nu_low  = 0.25
nu_mid  = 0.06
nu_high = 0.02

res(v, nu) = int[r: 0.02..1.0] (0.5 * gam * r * gp(r) + nu * (gpp(r) - gp(r) / r))^2
  where g(r)   = r^2 + r * (1.0 - r) * v(r)
        gp(r)  = '[r] g(r)
        gpp(r) = '[r] gp(r)

viscous   = @[v: R -> R] res(v, nu_low)
balanced  = @[v: R -> R] res(v, nu_mid)
stretched = @[v: R -> R] res(v, nu_high)

viscous   via newton disc v: cheb(16) quad 32
balanced  via newton disc v: cheb(16) quad 32
stretched via newton disc v: cheb(16) quad 32

-- the picture: the recovered swirl profile u_theta(r) = g(r) / r
-- xaxis: r
picture[i: 0..200] = ri + (1 - ri) v(ri)
  where ri = 0.02 + 0.98 i / 200
picture_x[i: 0..200] = 0.02 + 0.98 i / 200
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=vortex)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`viscous.v`** -- viscous.v  [solve viscous]: 601 points

<img src="artifact-0-viscous.v.png" width="560">

