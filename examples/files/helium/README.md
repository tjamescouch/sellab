# helium

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/helium/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/helium/helium.png" width="440"> |

*solved `atom`; the program's own `picture` definition drew it*  
*argmin atom: objective -2.90372 via lbfgs >> newton, converged, violation 2.4e-10*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin anion: objective -0.527644 via lbfgs >> newton, converged, violation 4.4e-16

<img src="view-0.png" width="640">

```math
\begin{aligned}
\min_v\ \int_{[0,L]^3}\Big(&\tfrac12\big[r_1r_2r_{12}(\Psi_1^2+\Psi_2^2+2\Psi_u^2)+r_2(r_1^2-r_2^2+r_{12}^2)\Psi_1\Psi_u+r_1(r_2^2-r_1^2+r_{12}^2)\Psi_2\Psi_u\big] \\
&+\big(r_1r_2-Z\,r_{12}(r_1+r_2)\big)\psi^2\Big)\,dx\,dy\,dz\quad\text{s.t.}\quad\int_{[0,L]^3} r_1r_2r_{12}\,\psi^2=1 \\
\psi=e^{-\alpha(x+y+2z)/2}\,v(x,y,z),\ \ &r_1=\tfrac{y+z}{2},\ \ r_2=\tfrac{x+z}{2},\ \ r_{12}=\tfrac{x+y}{2} \\
&\Psi_1=\psi_y+\psi_z-\psi_x,\ \ \Psi_2=\psi_x+\psi_z-\psi_y,\ \ \Psi_u=\psi_x+\psi_y-\psi_z
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
Z = 2.0
al  = 1.7
alb = 0.5
La = 16.0
Lb = 24.0

psi(v, alq) = \x y z. exp(-alq * (x + y + 2.0 * z) / 2.0) * v(x, y, z)
px(v, alq) = \x y z. '[x] psi(v, alq)(x, y, z)
py(v, alq) = \x y z. '[y] psi(v, alq)(x, y, z)
pz(v, alq) = \x y z. '[z] psi(v, alq)(x, y, z)
f1(v, alq) = \x y z. py(v, alq)(x, y, z) + pz(v, alq)(x, y, z) - px(v, alq)(x, y, z)
f2(v, alq) = \x y z. px(v, alq)(x, y, z) + pz(v, alq)(x, y, z) - py(v, alq)(x, y, z)
fu(v, alq) = \x y z. px(v, alq)(x, y, z) + py(v, alq)(x, y, z) - pz(v, alq)(x, y, z)
one(x, y, z) = 1.0 + 0.0 * x

r1c(y, z) = (y + z) / 2.0
r2c(x, z) = (x + z) / 2.0
uc(x, y)  = (x + y) / 2.0

den(v, alq, Zq, ee) = \x y z.
  0.5 * (r1c(y, z) * r2c(x, z) * uc(x, y) *
           (f1(v, alq)(x, y, z)^2 + f2(v, alq)(x, y, z)^2
            + 2.0 * fu(v, alq)(x, y, z)^2)
       + r2c(x, z) * (r1c(y, z)^2 - r2c(x, z)^2 + uc(x, y)^2)
           * f1(v, alq)(x, y, z) * fu(v, alq)(x, y, z)
       + r1c(y, z) * (r2c(x, z)^2 - r1c(y, z)^2 + uc(x, y)^2)
           * f2(v, alq)(x, y, z) * fu(v, alq)(x, y, z))
  + (ee * r1c(y, z) * r2c(x, z)
     - Zq * uc(x, y) * (r1c(y, z) + r2c(x, z))) * psi(v, alq)(x, y, z)^2
nrm(v, alq) = \x y z. r1c(y, z) * r2c(x, z) * uc(x, y) * psi(v, alq)(x, y, z)^2

atom = @[v: (R, R, R) -> R]
  int[x: 0.0..La, y: 0.0..La, z: 0.0..La] den(v, al, Z, 1.0)(x, y, z)
  st int[x: 0.0..La, y: 0.0..La, z: 0.0..La] nrm(v, al)(x, y, z) = 1
atom via lbfgs >> newton disc v: cheb(6, 6, 6) quad 20 start v: one

noee = @[w: (R, R, R) -> R]
  int[x: 0.0..La, y: 0.0..La, z: 0.0..La] den(w, al, Z, 0.0)(x, y, z)
  st int[x: 0.0..La, y: 0.0..La, z: 0.0..La] nrm(w, al)(x, y, z) = 1
noee via lbfgs >> newton disc w: cheb(6, 6, 6) quad 20 start w: one

anion = @[va: (R, R, R) -> R]
  int[x: 0.0..Lb, y: 0.0..Lb, z: 0.0..Lb] den(va, alb, 1.0, 1.0)(x, y, z)
  st int[x: 0.0..Lb, y: 0.0..Lb, z: 0.0..Lb] nrm(va, alb)(x, y, z) = 1
anion via lbfgs >> newton disc va: cheb(6, 6, 6) quad 20 start va: one

-- xaxis: r  (Bohr radii)
picture[i: 0..240] = psi(v, al)(0.0, 2.0 * ri, 0.0)^2
  where ri = 5.0 * i / 240
picture_x[i: 0..240] = 5.0 * i / 240

-- plotting code follows
:dark
atom
noee
anion
pair(v, alq, a, b) = int[s: -1.0..1.0] 4.0 * a b u m psi(v, alq)(b - a + u, a - b + u, a + b - u)^2 where m = min(a, b), u = abs(a - b) + m (s + 1)
:panel both electrons at once ; r1 (Bohr radii) ; r2
:add image pair(v, al, a, b) ; a=0.01..4, b=0.01..4, n=41 ; cmap=magma
:panel one electron's density ; r (Bohr radii) ; probability
one1(v, alq, a, R) = (int[s: 0.0..1.0] a * pair(v, alq, a, a * s)) + (int[s: 0.0..1.0] (R - a) * pair(v, alq, a, a + (R - a) * s))
:add curve one1(v, al, a, 6.0) ; a=0.01..4, n=41 ; as helium
:add curve one1(w, al, a, 6.0) ; a=0.01..4, n=41 ; as no repulsion
:panel the anion's halo ; r (Bohr radii) ; probability
:add curve one1(va, alb, a, 14.0) ; a=0.01..11, n=41 ; as H-
:add curve one1(v, al, a, 6.0) ; a=0.01..11, n=41 ; as helium
:figure
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=helium)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`atom.v`** -- atom.v  [solve atom]: MPR, 49x49x49

<img src="artifact-0-atom.v.png" width="560">

**`noee.w`** -- noee.w  [solve noee]: MPR, 49x49x49

<img src="artifact-1-noee.w.png" width="560">

**`anion.va`** -- anion.va  [solve anion]: MPR, 49x49x49

<img src="artifact-2-anion.va.png" width="560">

