# h2plus

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/h2plus/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/h2plus/h2plus.png" width="440"> |

*solved `bond`; the program's own `picture` definition drew it*  
*argmin bond: objective -0.602635 via newton, converged, violation 3.8e-11*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin bond: objective -0.602635 via newton, converged, violation 3.8e-11

<img src="view-0.png" width="640">

```sel
:contour psi(v, 0.9 + 0.26 * Rb)(x, e)^2 ; x=1..2.5, e=-1..1
```

psi(v, 0.9 + 0.26 * Rb)(x, e)^2: from 0.010848 at (2.5, 0) to 1.3135 at (1, -1)

<img src="view-1.png" width="640">

```math
\begin{aligned}
\min_{v,\,R}\ &\frac{2}{R^2}\int_1^{12}\!\int_{-1}^{1}\big((x^2{-}1)\psi_x^2+(1{-}e^2)\psi_e^2\big)\,de\,dx-\frac{4}{R}\int_1^{12}\!\int_{-1}^{1} x\,\psi^2\,de\,dx+\frac1R \\
\text{s.t.}\ &\int_1^{12}\!\int_{-1}^{1}(x^2{-}e^2)\,\psi^2\,de\,dx=1,\qquad\psi(x,e)=e^{-(0.9+0.26R)(x-1)}\,v(x,e)
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
Xm = 12.0
psi(v, b)  = \x e. exp(-b * (x - 1.0)) * v(x, e)
psx(v, b)  = \x e. '[x] psi(v, b)(x, e)
pse(v, b)  = \x e. '[e] psi(v, b)(x, e)
one(x, e)  = 1.0 + 0.0 * x
U(v, b, Rb) = (2.0 / Rb^2) * (int[x: 1.0..Xm, e: -1.0..1.0] ((x^2 - 1.0) * psx(v, b)(x, e)^2 + (1.0 - e^2) * pse(v, b)(x, e)^2))
         - (4.0 / Rb) * (int[x: 1.0..Xm, e: -1.0..1.0] x * psi(v, b)(x, e)^2)
         + 1.0 / Rb

bond = @[v: (R, R) -> R, Rb: R] U(v, 0.9 + 0.26 * Rb, Rb)
  st int[x: 1.0..Xm, e: -1.0..1.0] (x^2 - e^2) * psi(v, 0.9 + 0.26 * Rb)(x, e)^2 = 1
bond via newton disc v: cheb(20, 10) quad 56 start v: one start Rb: 2.5

clamp = @[vc: (R, R) -> R] U(vc, 0.9 + 0.26 * R0, R0)
  st int[x: 1.0..Xm, e: -1.0..1.0] (x^2 - e^2) * psi(vc, 0.9 + 0.26 * R0)(x, e)^2 = 1
clamp via lbfgs(400) >> newton disc vc: cheb(20, 10) quad 56 start vc: one

-- xaxis: z along the molecular axis  (Bohr radii)
picture[i: 0..240] = (exp(-(0.9 + 0.26 * Rb) * (xo - 1.0)) * v(xo, eo))^2
                     / (2.0 * pi * (Rb / 2.0)^3)
  where zi = 0.0 - 4.0 + 8.0 * i / 240,
        az = abs(zi),
        xo = select(az > Rb / 2.0, 2.0 * az / Rb, 1.0),
        eo = select(az > Rb / 2.0, select(zi >= 0.0, 1.0, 0.0 - 1.0), 2.0 * zi / Rb)
picture_x[i: 0..240] = 0.0 - 4.0 + 8.0 * i / 240

-- plotting code follows
R0 = 1.0
:panel the molecular bond ; proton separation R (Bohr radii) ; total energy (Hartree)
:add follow clamp R0=[1, 1.25, 1.5, 1.75, 2, 2.3, 3, 4, 5, 6]
bond
:add points [[Rb, U(v, 0.9 + 0.26 * Rb, Rb)]] ; size=110, as the solve that picks R itself
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=h2plus)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`bond.v`** -- bond.v  [solve bond]: 161x161

<img src="artifact-0-bond.v.png" width="560">

**`bond.Rb`** -- bond.Rb  [solve bond] = 1.997193319

**`clamp.vc`** -- clamp.vc  [solve clamp]: 161x161

<img src="artifact-2-clamp.vc.png" width="560">

