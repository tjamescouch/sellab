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
E=\min_\psi\int\Big(\tfrac12\big[r_1r_2r_{12}(\Psi_1^2+\Psi_2^2+2\Psi_u^2)+r_2(r_1^2-r_2^2+r_{12}^2)\Psi_1\Psi_u+r_1(r_2^2-r_1^2+r_{12}^2)\Psi_2\Psi_u\big]+\big(r_1r_2-Z\,r_{12}(r_1+r_2)\big)\psi^2\Big)\ \ \text{st}\ \int r_1r_2r_{12}\,\psi^2=1
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
-- Helium: two electrons, one nucleus -- the first system quantum
-- mechanics could not solve in closed form -- in PERIMETRIC coordinates:
-- x = -r1 + r2 + r12, y = r1 - r2 + r12, z = r1 + r2 - r12. The
-- triangle inequalities become x, y, z >= 0 independently, so the
-- domain is a box, and the volume element r1 r2 r12 dx dy dz kills
-- every Coulomb singularity: the integrand is smooth and polynomial-
-- weighted (Pekeris 1958). Exchange r1 <-> r2 is x <-> y.
--
-- r1 = (y + z)/2,  r2 = (x + z)/2,  r12 = (x + y)/2
--
-- One energy density den(v, alq, Zq, ee) serves three selections: the
-- atom, the repulsion-off yardstick (ee = 0, exactly -Z^2), and the
-- hydrogen NEGATIVE ion (Zq = 1) -- which only exists through
-- correlation, so binding it is the sharpest test on this page. The
-- box sizes matter: truncating the functional's domain can push the
-- energy BELOW the true value (no bound theorem applies to a cut-off
-- integral), so each selection gets a box its state actually fits --
-- the measured L = 12 dip of 1.1e-6 below Pekeris disappears at L = 16.
--
-- math: E=\min_\psi\int\Big(\tfrac12\big[r_1r_2r_{12}(\Psi_1^2+\Psi_2^2+2\Psi_u^2)+r_2(r_1^2-r_2^2+r_{12}^2)\Psi_1\Psi_u+r_1(r_2^2-r_1^2+r_{12}^2)\Psi_2\Psi_u\big]+\big(r_1r_2-Z\,r_{12}(r_1+r_2)\big)\psi^2\Big)\ \ \text{st}\ \int r_1r_2r_{12}\,\psi^2=1

Z = 2.0
al  = 1.7    -- atom envelope: between bare Z = 2 and screened 27/16
alb = 0.5    -- anion envelope: H-'s outer electron decays ~ 0.24
La = 16.0
Lb = 24.0    -- the anion's halo needs the room

-- (x + y + 2 z)/2 = r1 + r2, so this is exp(-alq (r1 + r2))
psi(v, alq) = \x y z. exp(-alq * (x + y + 2.0 * z) / 2.0) * v(x, y, z)
px(v, alq) = \x y z. '[x] psi(v, alq)(x, y, z)
py(v, alq) = \x y z. '[y] psi(v, alq)(x, y, z)
pz(v, alq) = \x y z. '[z] psi(v, alq)(x, y, z)
-- derivatives along r1, r2, r12 by the chain rule
f1(v, alq) = \x y z. py(v, alq)(x, y, z) + pz(v, alq)(x, y, z) - px(v, alq)(x, y, z)
f2(v, alq) = \x y z. px(v, alq)(x, y, z) + pz(v, alq)(x, y, z) - py(v, alq)(x, y, z)
fu(v, alq) = \x y z. px(v, alq)(x, y, z) + py(v, alq)(x, y, z) - pz(v, alq)(x, y, z)
one(x, y, z) = 1.0 + 0.0 * x

r1c(y, z) = (y + z) / 2.0
r2c(x, z) = (x + z) / 2.0
uc(x, y)  = (x + y) / 2.0

-- the Hylleraas energy density: kinetic quadratic form plus the
-- Coulomb terms, all weighted by the volume element r1 r2 r12; ee
-- switches the electron-electron repulsion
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

-- the yardstick: repulsion off is two independent hydrogenic
-- electrons, E = -Z^2 exactly -- validating the 3-D kinetic quadratic
-- form and the quadrature at once
noee = @[w: (R, R, R) -> R]
  int[x: 0.0..La, y: 0.0..La, z: 0.0..La] den(w, al, Z, 0.0)(x, y, z)
  st int[x: 0.0..La, y: 0.0..La, z: 0.0..La] nrm(w, al)(x, y, z) = 1
noee via lbfgs >> newton disc w: cheb(6, 6, 6) quad 20 start w: one

-- the hydrogen negative ion: same density, Zq = 1. Two independent
-- electrons around one proton do not bind (-0.5 with the second
-- electron at infinity); only correlation holds H- together, and the
-- selection finds it bound, variationally
anion = @[va: (R, R, R) -> R]
  int[x: 0.0..Lb, y: 0.0..Lb, z: 0.0..Lb] den(va, alb, 1.0, 1.0)(x, y, z)
  st int[x: 0.0..Lb, y: 0.0..Lb, z: 0.0..Lb] nrm(va, alb)(x, y, z) = 1
anion via lbfgs >> newton disc va: cheb(6, 6, 6) quad 20 start va: one

-- the picture: the amplitude with one electron AT the nucleus and the
-- other at r -- then r2 = 0 gives (x, y, z) = (0, 2r, 0), and the
-- nuclear cusp is the kink at r = 0
-- xaxis: r  (Bohr radii)
picture[i: 0..240] = psi(v, al)(0.0, 2.0 * ri, 0.0)^2
  where ri = 5.0 * i / 240
picture_x[i: 0..240] = 5.0 * i / 240

-- plotting code follows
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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=helium)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`atom.v`** -- atom.v  [solve atom]: MPR, 49x49x49

<img src="artifact-0-atom.v.png" width="560">

**`noee.w`** -- noee.w  [solve noee]: MPR, 49x49x49

<img src="artifact-1-noee.w.png" width="560">

**`anion.va`** -- anion.va  [solve anion]: MPR, 49x49x49

<img src="artifact-2-anion.va.png" width="560">

