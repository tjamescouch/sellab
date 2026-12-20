# sel's examples, drawn in sellab

sel's [example gallery](https://github.com/tjamescouch/sel/blob/main/examples/README.md), replayed in sellab with **no Python driver**: each bare `.sel` program is solved in a session and drawn there. Next to it, the figure the example's author crafted by hand. The sections and order mirror sel's own examples page exactly.

**The gap between the columns is the score.** An example that cannot run without its driver says so in its row, and that distance is measured too, not hidden.

**Every row carries the program.** Open *the program* under an example and paste it straight into a `sellab` session -- the fences are paste-ready, no prompts to strip; a leading `:use` line binds the example's data through sellab's dataloader registry. Where the row draws, that paste is all it took.

**The picture shown here is usually not the default one.** It is drawn by a few more lines typed into the same session, and they are under each picture. They use only sel and sellab: `:panel`, `:add` and `:figure`. The default picture, which takes no lines at all, is on the example's own page.

**More pictures live behind the click.** Each example's page (`files/<name>/`) holds the default picture, any closer looks, and the session's **artifact walk**: every tensor the solve produced, rendered the way `:step` shows it -- solved functions on their own domains, matrices as heatmaps, volumes as a multiplanar reformat.

**And the tensors themselves ship alongside the pixels -- [the gallery is live](https://tjamescouch.github.io/sellab/examples/viewer/).** Each page's `data/` holds the walk as binaries plus an `index.json`, and [`viewer/`](https://tjamescouch.github.io/sellab/examples/viewer/) is a dependency-free page that draws them in the browser: re-window an image, scrub a volume's cuts, read a curve off its real axis. Every example opens on its own `picture` definition, the checked quantity, never a flattering slice. (Locally: `python -m http.server` in `examples/`, then `localhost:8000/viewer/`.)

66 of 70 examples draw a default picture today -- and the honest number inside that: **16 of the 66 draw the program's own `picture` definition**, the quantity the example's author plotted; the other 50 draw the selection's first unknown, which can be an ansatz helper rather than the answer. Closing that gap is the current work: a `picture` definition in the .sel is the mechanism. Generated against the sel checkout named in `examples/manifest.json`; CI replays the quick subset and holds each row's status, target and picture kind to this file.

## Physics and PDEs

### [ring](files/ring/README.md)

*default chose `ground` as a line* — [the pictures](files/ring/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin ground: objective -0.879142 via eigen, converged, violation 2.2e-16*

| sel, by hand | sellab, 9 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/ring/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/ring/ring.png" width="440" alt="ring, drawn by its sel example"></a> | <a href="files/ring/README.md"><img src="files/ring/view-0.png" width="440" alt="ring, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
ground
pos[i: 0..n-1, c: 0..1] = select(c, sin(2 pi i / n), cos(2 pi i / n))
:panel the state of least energy ; ; ; equal, bare, xlim=-1.35..1.35, ylim=-1.35..1.35
:add path [cos(s), sin(s)] ; s=0..2*pi ; color=gray, width=0.8
:add points pos colored v ; size=420, bar, cmap=coolwarm
:panel every level, from the one solve ; level ; energy
:add levels ground
:figure
```

</details>

<details><summary>the program (paste it into sellab)</summary>

```sel
-- ring: sixteen sites in a circle, each coupled to its neighbours, on a
-- ground that rises and falls once around, plus a weak long-range term.
-- The state of least energy, and with it every energy the ring has.

n = 16
idx = linspace(0, n - 1, n)
K[i, j] = (2.0 + 0.6 * cos(2 * pi * idx[i] / n)) * (idx[i] = idx[j])
        - (abs(idx[i] - idx[j]) = 1)
        - 0.5 * (abs(idx[i] - idx[j]) = n - 1)
        - 0.15 * cos(0.7 * (idx[i] + idx[j]))

ground = @[v: [n]] v . (K v) st v . v = 1
ground via eigen
```

</details>

### [vortex](files/vortex/README.md)

*solved `viscous`; the program's own `picture` definition drew it* — [the pictures](files/vortex/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin viscous: objective 3.90993e-23 via newton, converged, equation RMS 6.3e-12*

| sel, by hand | sellab, 20 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/vortex/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/vortex/vortex.png" width="440" alt="vortex, drawn by its sel example"></a> | <a href="files/vortex/README.md"><img src="files/vortex/view-0.png" width="440" alt="vortex, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
swirl(v, r) = r + (1 - r) v(r)
:panel speed of the swirl ; r ; u_theta
viscous
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.25
balanced
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.06
stretched
:add curve swirl(v, r) ; r=0.02..1 ; as nu = 0.02
whirl(v, x, y) = [0 - gam x / 2 - y swirl(v, q) / q, 0 - gam y / 2 + x swirl(v, q) / q] where q = min(max(sqrt(x^2 + y^2), 0.02), 1.0)
viscous
:panel nu = 0.25, seen from above ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
balanced
:panel nu = 0.06 ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
stretched
:panel nu = 0.02, a tight fast core ; x ; y
:add stream whirl(v, x, y) ; x=-0.9..0.9, y=-0.9..0.9
:figure
```

</details>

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

### [turing](files/turing/README.md)

*solved `fit`; the program's own `picture` definition drew it* — [the pictures](files/turing/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin fit: objective 1.12695e-20 via lbfgs, converged*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/turing/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/turing/turing.png" width="440" alt="turing, drawn by its sel example"></a> | <a href="files/turing/README.md"><img src="files/turing/view-0.png" width="440" alt="turing, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:panel after 500 steps ; ; ; bare
:add image V[500]
:panel 1500 ; ; ; bare
:add image V[1500]
:panel 2500 ; ; ; bare
:add image V[2500]
:panel 3500 ; ; ; bare
:add image V[T]
:figure
```

</details>

```math
u_t=D_u\Delta u-uv^2+f(1-u),\quad v_t=D_v\Delta v+uv^2-(f{+}k)v;\qquad\min_{f,k\ge0}\ \sum_{ij}\big(u^{f,k}-u\big)^2+\big(v^{f,k}-v\big)^2\ \ \text{at }t=T_0{+}W
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use turing
-- Gray-Scott reaction-diffusion: Turing patterns from two coupled
-- recurrences, and the inverse problem solved through them.
--
-- Two chemicals on a periodic grid. U feeds in at rate f and is eaten by
-- V (the reaction U + 2V -> 3V); V decays at rate f + k. The whole
-- simulation is the two recurrences below -- the Laplacian is the matrix A
-- (the periodic second difference, built right here: mod wraps the
-- off-diagonals around the torus) applied on each side, and the T steps
-- run as one scan.
--
-- fit is the inverse problem: given the pattern at step T0 and the pattern
-- W steps later, recover the feed and kill rates by differentiating
-- straight through the W-step rollout.

-- math: u_t=D_u\Delta u-uv^2+f(1-u),\quad v_t=D_v\Delta v+uv^2-(f{+}k)v;\qquad\min_{f,k\ge0}\ \sum_{ij}\big(u^{f,k}-u\big)^2+\big(v^{f,k}-v\big)^2\ \ \text{at }t=T_0{+}W

A[i: 0..n-1, j: 0..n-1] = (j = mod(i + 1, n)) * 1.0 + (j = mod(i - 1, n)) - 2 (i = j)

U[t: 0..T] = U[t-1] + dt (Du (A U[t-1] + U[t-1] A) - U[t-1] * V[t-1]^2 + f (1 - U[t-1]))
V[t: 0..T] = V[t-1] + dt (Dv (A V[t-1] + V[t-1] A) + U[t-1] * V[t-1]^2 - (f + k) V[t-1])
U[0] = U0
V[0] = V0

fit = @[th: [2] >= 0] +[i] +[j] ((Uf[W, i, j] - U[T0 + W, i, j])^2
                                 + (Vf[W, i, j] - V[T0 + W, i, j])^2)
  where Uf[t: 0..W] = Uf[t-1] + dt (Du (A Uf[t-1] + Uf[t-1] A) - Uf[t-1] * Vf[t-1]^2 + th[0] (1 - Uf[t-1]))
        Vf[t: 0..W] = Vf[t-1] + dt (Dv (A Vf[t-1] + Vf[t-1] A) + Uf[t-1] * Vf[t-1]^2 - (th[0] + th[1]) Vf[t-1])
        Uf[0] = U[T0]
        Vf[0] = V[T0]
fit via lbfgs start th: th0

-- the picture: the pattern the scan ends on
picture = V[T]
```

</details>

### [reforming](files/reforming/README.md)

*default chose `eq` as a line* — [the pictures](files/reforming/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin eq: objective -205.979 via lbfgs, converged, violation 7.1e-07*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/reforming/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/reforming/reforming.png" width="440" alt="reforming, drawn by its sel example"></a> | <a href="files/reforming/README.md"><img src="files/reforming/view-0.png" width="440" alt="reforming, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel 1 atm ; temperature (K) ; moles at equilibrium
:add follow eq T=700..1300 (13) plot n ; as CH4, H2O, CO, CO2, H2
P = 20.0
:panel 20 atm ; temperature (K)
:add follow eq T=700..1300 (13) plot n ; as CH4, H2O, CO, CO2, H2
:figure
```

</details>

```math
min_n sum_i n_i (mu_i(T)/RT + ln(P n_i / N)),  N = sum_j n_j,
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Steam reforming, the main industrial route to hydrogen: 1 CH4 + 3 H2O in,
-- and the gas settles at the composition with the least Gibbs energy. Only
-- the species and the atoms they hold are stated; no reaction is written.
--
-- math: min_n sum_i n_i (mu_i(T)/RT + ln(P n_i / N)),  N = sum_j n_j,
--       A n = b (atoms conserved), n >= 0
--
-- Ideal gas, and no solid carbon is allowed to form.
T = 1000.0      -- kelvin
P = 1.0         -- atm

-- NASA polynomials from GRI-Mech 3.0, one row per species: CH4 H2O CO CO2 H2
low  = [[5.14987613, -0.0136709788, 4.91800599e-05, -4.84743026e-08, 1.66693956e-11, -10246.6476, -4.64130376],
        [4.19864056, -0.0020364341, 6.52040211e-06, -5.48797062e-09, 1.77197817e-12, -30293.7267, -0.849032208],
        [3.57953347, -0.00061035368, 1.01681433e-06, 9.07005884e-10, -9.04424499e-13, -14344.086, 3.50840928],
        [2.35677352, 0.00898459677, -7.12356269e-06, 2.45919022e-09, -1.43699548e-13, -48371.9697, 9.90105222],
        [2.34433112, 0.00798052075, -1.9478151e-05, 2.01572094e-08, -7.37611761e-12, -917.935173, 0.683010238]]
high = [[0.074851495, 0.0133909467, -5.73285809e-06, 1.22292535e-09, -1.0181523e-13, -9468.34459, 18.437318],
        [3.03399249, 0.00217691804, -1.64072518e-07, -9.7041987e-11, 1.68200992e-14, -30004.2971, 4.9667701],
        [2.71518561, 0.00206252743, -9.98825771e-07, 2.30053008e-10, -2.03647716e-14, -14151.8724, 7.81868772],
        [3.85746029, 0.00441437026, -2.21481404e-06, 5.23490188e-10, -4.72084164e-14, -48759.166, 2.27163806],
        [3.3372792, -4.94024731e-05, 4.99456778e-07, -1.79566394e-10, 2.00255376e-14, -950.158922, -3.20502331]]

-- mu / RT at 1 atm, from those seven coefficients
basis = [1 - log(T), -T / 2, -T^2 / 6, -T^3 / 12, -T^4 / 20, 1 / T, -1]
mu[i] = ((T < 1000) * low[i, k] + (T >= 1000) * high[i, k]) basis[k]

-- atoms in each species, and in the feed: rows C, H, O
A = [[1, 0, 1, 1, 0], [4, 2, 0, 0, 2], [0, 1, 1, 2, 0]]
b = [1, 10, 3]

eq = @[n: [5]] +[i] n[i] (mu[i] + log(P n[i] / (+[j] n[j])))
  st A n = b, n >= 1e-12
eq via lbfgs start [0.5, 2.3, 0.3, 0.2, 1.5]
```

</details>

### [orbitals](files/orbitals/README.md)

*default chose `s1` as a slice* — [the pictures](files/orbitals/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin s1: objective 1.50002 via eigen, converged, violation 4.4e-16*

| sel, by hand | sellab, 2 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/orbitals/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/orbitals/orbitals.png" width="440" alt="orbitals, drawn by its sel example"></a> | <a href="files/orbitals/README.md"><img src="files/orbitals/view-0.png" width="440" alt="orbitals, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:cloud s1, p2, d3
```

</details>

```math
\min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The orbitals of an artificial atom.
--
-- A quantum dot is an electron in a (roughly harmonic) trap: an atom built
-- inside a semiconductor, with s, p and d shells like any other atom. Each
-- orbital is a selection -- the lowest-energy normalised wavefunction
-- orthogonal to the states below it -- over a function of THREE variables:
-- 16^3 = 4,096 Chebyshev coefficients per orbital. The witness objective is the energy level, and the trap has
-- exact answers: E = 3/2, 5/2, 7/2 and Gaussian-times-polynomial orbitals.

-- math: \min_{u}\ \int_{[-4,4]^3}\Big(\tfrac12|\nabla u|^2+\tfrac12 r^2u^2\Big)\quad\text{s.t.}\quad\int u^2=1\ \ \big(\text{and }\textstyle\int u\,u_j=0\text{ against the states below}\big)

V(x, y, z) = 0.5 (x^2 + y^2 + z^2)


s1 = @[us: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] us(x, y, z))^2 + ('[y] us(x, y, z))^2 + ('[z] us(x, y, z))^2)
     + V(x, y, z) us(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] us(x, y, z)^2 = 1
s1 via eigen disc us: cheb(16, 16, 16) quad 20

-- The p shell has three members of equal energy. In this trap the two that
-- point along x and y are x us and y us; ruling them out leaves the one along z.
p2 = @[up: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] up(x, y, z))^2 + ('[y] up(x, y, z))^2 + ('[z] up(x, y, z))^2)
     + V(x, y, z) up(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) x us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] up(x, y, z) y us(x, y, z) = 0
p2 via eigen disc up: cheb(16, 16, 16) quad 20

-- The d shell lies above those: six states of equal energy, with the factors
-- x^2, y^2, z^2, x y, x z and y z. The same trick leaves x y (up is z us,
-- rescaled, so z up stands for z^2).
d3 = @[ud: (R, R, R) -> R]
  int[x: -4..4, y: -4..4, z: -4..4]
    (0.5 (('[x] ud(x, y, z))^2 + ('[y] ud(x, y, z))^2 + ('[z] ud(x, y, z))^2)
     + V(x, y, z) ud(x, y, z)^2)
  st int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z)^2 = 1,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x^2 us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y^2 us(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) z up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) x up(x, y, z) = 0,
     int[x: -4..4, y: -4..4, z: -4..4] ud(x, y, z) y up(x, y, z) = 0
d3 via eigen disc ud: cheb(16, 16, 16) quad 20
```

</details>

### [maxwell](files/maxwell/README.md)

*solved `em`; the program's own `picture` definition drew it* — [the pictures](files/maxwell/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin em: objective 6.77287e-06 via newton, converged, equation RMS 3.7e-03 (NOT satisfied)*

| sel, by hand | sellab, 9 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/maxwell/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/maxwell/maxwell.png" width="440" alt="maxwell, drawn by its sel example"></a> | <a href="files/maxwell/README.md"><img src="files/maxwell/view-0.png" width="440" alt="maxwell, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the light cone, found and not imposed ; y ; t
em
:add image t y (1 - y) p(t, 0.5, y) ; y=0..1, t=0..0.5 ; aspect=auto
:add path [0.5 + t, t] ; t=0..0.5 ; color=black, dashed
:add path [0.5 - t, t] ; t=0..0.5 ; color=black, dashed
:panel t = 1/2: magnetic field, electric field over it ; x ; y
:add image 0 - Tend r(Tend, x, y) ; x=0..1, y=0..1
:add arrows [Tend y (1 - y) p(Tend, x, y), Tend x (1 - x) q(Tend, x, y)] ; x=0..1, y=0..1
:figure
```

</details>

```math
\min_{A_\mu}\ \int_0^{T}  \int_{[0,1]^2}\Big[\big(\nabla \cdot E-\rho\big)^2+\big(\partial_tE-\nabla \times B+j\big)^2+\big(\partial_tB+\nabla \times E\big)^2\Big]\,dA\,dt
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Maxwell's equations in tensor form, solved for the field-strength
-- tensor itself.
--
-- In 2+1-dimensional spacetime (t, x, y) the electromagnetic field is the
-- antisymmetric tensor F_mn with three independent components,
--
--     F_01 = Ex,   F_02 = Ey,   F_12 = -B,
--
-- and ALL of electromagnetism is two tensor equations:
--
--     d_mu F^{mu nu} = J^nu          (Gauss + Ampere; indices raised
--                                     with eta = diag(-1, 1, 1))
--     d_mu Ftil^mu   = 0             (the Bianchi identity -- Faraday --
--                                     with Ftil^mu = 1/2 eps^{mu p q} F_pq)
--
-- The program selects the tensor field that satisfies both, least-squares
-- over spacetime: the residuals below are the nu = 0, 1, 2 components of
-- the first equation and the (dual of the) second, written out. The
-- factors t, y (1 - y), x (1 - x) make the initial condition F = 0 and the
-- conducting walls (tangential E = 0) exact by construction.
--
-- The source is an oscillating dipole: a current s(t) G(x, y) along x with
-- the compensating charge density that conserves charge, d_mu J^mu = 0.
-- F, Fup and Ftil at the end are the tensor itself, its raised form and
-- its dual, read from the solved field -- run.py checks these contractions
-- against explicit numpy einsums, and the whole field against an
-- independent FDTD (Yee) solve.

-- math: \min_{A_\mu}\ \int_0^{T}  \int_{[0,1]^2}\Big[\big(\nabla \cdot E-\rho\big)^2+\big(\partial_tE-\nabla \times B+j\big)^2+\big(\partial_tB+\nabla \times E\big)^2\Big]\,dA\,dt

om   = 2 pi 2.0                -- the dipole rings twice per light-crossing
sg   = 0.1
Tend = 0.5                     -- half a light-crossing: no reflections yet
eta  = [[-1, 0, 0], [0, 1, 0], [0, 0, 1]]
eps  = [[[0, 0, 0], [0, 0, 1], [0, -1, 0]],
        [[0, 0, -1], [0, 0, 0], [1, 0, 0]],
        [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]]

G(x, y)  = exp(-((x - 0.5)^2 + (y - 0.5)^2) / (2 sg^2))
s(t)     = sin(om t)
Sq(t)    = (1 - cos(om t)) / om
rho(t, x, y) = 0 - Sq(t) ('[x] G(x, y))
jx(t, x, y)  = s(t) G(x, y)

em = @[p: (R, R, R) -> R, q: (R, R, R) -> R, r: (R, R, R) -> R]
  int[t: 0..Tend, x: 0..1, y: 0..1]
    ((gauss(t, x, y) - rho(t, x, y))^2 + (ampx(t, x, y) - jx(t, x, y))^2
     + (ampy(t, x, y))^2 + (faraday(t, x, y))^2)
  where
    f1(t, x, y) = t y (1 - y) p(t, x, y)             -- F_01 = Ex
    f2(t, x, y) = t x (1 - x) q(t, x, y)             -- F_02 = Ey
    f3(t, x, y) = t r(t, x, y)                       -- F_12 = -B
    gauss(t, x, y)   = ('[x] f1(t, x, y)) + ('[y] f2(t, x, y))
    ampx(t, x, y)    = 0 - ('[t] f1(t, x, y)) - ('[y] f3(t, x, y))
    ampy(t, x, y)    = 0 - ('[t] f2(t, x, y)) + ('[x] f3(t, x, y))
    faraday(t, x, y) = ('[t] f3(t, x, y)) - ('[x] f2(t, x, y)) + ('[y] f1(t, x, y))
    F(t, x, y) = [[0, f1(t, x, y), f2(t, x, y)],
                  [0 - f1(t, x, y), 0, f3(t, x, y)],
                  [0 - f2(t, x, y), 0 - f3(t, x, y), 0]]
    Fup(t, x, y)[m, n] = eta[m, mu] eta[n, nu] F(t, x, y)[mu, nu]
    Ftil(t, x, y)[m] = 0.5 eps[m, mu, nu] F(t, x, y)[mu, nu]
em via newton disc p: cheb(12, 16, 16) disc q: cheb(12, 16, 16) disc r: cheb(12, 16, 16) quad 22

-- the picture: the magnetic field B = -F_12 at the final time
picture[i: 0..60, j: 0..60] = 0 - Tend r(Tend, i / 60, j / 60)
```

</details>

### [choreo](files/choreo/README.md)

*solved `orbit`; the program's own `picture` definition drew it* — [the pictures](files/choreo/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin orbit: objective 3.87898 via lbfgs, converged*

| sel, by hand | sellab, 4 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/choreo/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/choreo/choreo.png" width="440" alt="choreo, drawn by its sel example"></a> | <a href="files/choreo/README.md"><img src="files/choreo/view-0.png" width="440" alt="choreo, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel three bodies, one curve ; x ; y ; equal
:add path picture
:add points [picture[0], picture[32], picture[64]] ; size=90, color=#c1121f
:figure
```

</details>

```math
\min_{A,B}\ \tfrac{n}{2}\,\overline{|\dot q|^2}+\tfrac{n}{2}\sum_{d=1}^{n-1}\overline{\big\|q(t)-q(t+\tfrac{2\pi d}{n})\big\|^{-1}},\qquad q(t)=\Big(\sum_k A_k\cos\,(k{+}1)t,\ \sum_k B_k\sin\,(k{+}1)t\Big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Choreographies: n equal bodies under gravity, every one chasing the
-- next around a single closed curve, one n-th of a period apart. The
-- whole problem is one selection over the curve's Fourier coefficients:
-- minimise the action of the least-action principle, and the orbit --
-- including the figure-eight of Chenciner and Montgomery -- comes out
-- as a strict local minimum selected by the seed. Nothing here names
-- an orbit; the shape is the answer the seed's valley holds.
--
-- The curve is x a cosine series, y a sine series. That symmetry
-- (x even in time, y odd) quotients out rotation, translation and
-- time-slide, and sharpens the minimum from flat to strict. It does
-- not exclude the circle (which fits the same basis, with lower
-- action): the Lissajous seed is what picks the eight's valley.
--
-- data: n (bodies), K (harmonics), M (time samples), soft (softening^2)

-- math: \min_{A,B}\ \tfrac{n}{2}\,\overline{|\dot q|^2}+\tfrac{n}{2}\sum_{d=1}^{n-1}\overline{\big\|q(t)-q(t+\tfrac{2\pi d}{n})\big\|^{-1}},\qquad q(t)=\Big(\sum_k A_k\cos\,(k{+}1)t,\ \sum_k B_k\sin\,(k{+}1)t\Big)

n    = 3                      -- three bodies
K    = 8                      -- Fourier modes per axis; run.py ladders this up
M    = 96                     -- time samples; laddered with K
soft = 1e-12

-- the Lissajous seed: one cosine on x, one double-frequency sine on y
a0[k: 0..K-1] = select(k, 0, 1.2)
b0[k: 0..K-1] = select(k - 1, 0, 0.55)

t[m: 0..M-1] = 2 pi m / M

-- action = kinetic + potential; gravity enters the action with +1/r.
-- The n bodies share one speed profile, and each unordered pair appears
-- once for each of the n time shifts, hence the n/2 factors.
action(A, B) = (n / 2) * mean(dX^2 + dY^2)
             + (n / 2) * (+[d: 1..n-1] mean(gap(d)^(-1/2)))
  where dX[m: 0..M-1] = +[k: 0..K-1] -(k + 1) A[k] sin((k + 1) t[m])
        dY[m: 0..M-1] = +[k: 0..K-1]  (k + 1) B[k] cos((k + 1) t[m])
        cx(d)[m: 0..M-1] = +[k: 0..K-1] A[k] cos((k + 1) (t[m] + 2 pi d / n))
        cy(d)[m: 0..M-1] = +[k: 0..K-1] B[k] sin((k + 1) (t[m] + 2 pi d / n))
        gap(d)[m: 0..M-1] = (cx(0)[m] - cx(d)[m])^2
                          + (cy(0)[m] - cy(d)[m])^2 + soft

orbit = @[A: [K], B: [K]] action(A, B)

orbit via lbfgs start A: a0, B: b0

-- the picture: the orbit itself, the Fourier series sampled around once
picture[m: 0..M-1, c: 0..1] =
  select(c, +[k: 0..K-1] B[k] sin((k + 1) 2 pi m / M),
            +[k: 0..K-1] A[k] cos((k + 1) 2 pi m / M))
```

</details>

### [soapfilm](files/soapfilm/README.md)

*default chose `area` as a surface* — [the pictures](files/soapfilm/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin area: objective 1.16242 via lbfgs(100) >> newton, converged*

| sel, by hand | sellab, by default |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/soapfilm/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/soapfilm/soapfilm.png" width="440" alt="soapfilm, drawn by its sel example"></a> | <a href="files/soapfilm/README.md"><img src="files/soapfilm/default.png" width="440" alt="soapfilm, drawn by sellab"></a> |

```math
\min_{v}\ \int_0^1\int_0^1 \sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A soap film: the surface of least area whose boundary is pinned to a wavy
-- wire frame. This is the minimal-surface equation -- a nonlinear PDE -- and
-- the whole problem is the three lines at the bottom of this file.
--
-- The unknown v: (R, R) -> R is a Chebyshev surface. The boundary condition
-- u = g on the edges of the square needs no constraints: the bubble factor
-- x (1 - x) y (1 - y) vanishes exactly on the boundary, so u = g there by
-- construction, whatever v does.

-- math: \min_{v}\ \int_0^1\int_0^1 \sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)

a = 0.4
g(x, y) = a sin(2 pi x) (1 - y)          -- the wire: wavy bottom edge, flat top

area = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
area via lbfgs(100) >> newton disc v: cheb(14, 12)
```

</details>

### [schrodinger](files/schrodinger/README.md)

*default chose `h0` as a line* — [the pictures](files/schrodinger/README.md) (default, 5 artifact renders, and the handcrafted figure)  
*argmin h0: objective 0.5 via newton, converged, violation 5.6e-15*

| sel, by hand | sellab, 12 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/schrodinger/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schrodinger/schrodinger.png" width="440" alt="schrodinger, drawn by its sel example"></a> | <a href="files/schrodinger/README.md"><img src="files/schrodinger/view-0.png" width="440" alt="schrodinger, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
h2
w1
:panel harmonic well ; x ; energy ; ylim=0..4
:add fill Vh(x) ; x=-4.4..4.4 ; color=gray
:add curve 0.5 + 0.6 u0(x) ; x=-4.4..4.4 ; as E = 0.5
:add curve 1.5 + 0.6 u1(x) ; x=-4.4..4.4 ; as E = 1.5
:add curve 2.5 + 0.6 u2(x) ; x=-4.4..4.4 ; as E = 2.5
:panel double well: the pair split by tunnelling ; x ; energy ; ylim=0..3
:add fill Vw(x) ; x=-4.4..4.4 ; color=gray
:add curve 0.9 + 0.5 v0(x) ; x=-4.4..4.4 ; as symmetric
:add curve 0.95 + 0.5 v1(x) ; x=-4.4..4.4 ; as antisymmetric
:figure
```

</details>

```math
\min_{u_0}\ \int_{-6}^{6}\Big(\tfrac12\,u_0'(x)^2 + \tfrac12 x^2\,u_0(x)^2\Big)\,dx\quad\text{s.t.}\quad \int_{-6}^{6} u_0^2 = 1
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The time-independent Schrodinger equation, solved as what it is: a
-- selection. The ground state minimises the energy <psi| H |psi> over
-- normalised wavefunctions,
--
--     E[psi] = int ( 0.5 psi'(x)^2 + V(x) psi(x)^2 )   st   int psi^2 = 1,
--
-- and each excited state minimises the same energy orthogonally to the
-- states below it -- deflation is just one more constraint. The witness
-- objective IS the energy eigenvalue.
--
-- Two potentials: the harmonic oscillator (exact: E_n = n + 1/2, Hermite-
-- Gaussian states) and a double well, whose lowest pair splits only by
-- tunnelling through the barrier.

-- math: \min_{u_0}\ \int_{-6}^{6}\Big(\tfrac12\,u_0'(x)^2 + \tfrac12 x^2\,u_0(x)^2\Big)\,dx\quad\text{s.t.}\quad \int_{-6}^{6} u_0^2 = 1

Vh(x) = 0.5 x^2
Vw(x) = (x^2 - 4)^2 / 8
dpsi(u) = \x. '[x] u(x)

-- the zero function is a symmetric saddle of every problem below (the
-- energy and all constraints have zero gradient there), so each solve
-- starts from a crude sketch of its state, projected onto the basis
gs(x)   = exp(-x^2 / 2)
sx(x)   = x gs(x)
sxx(x)  = (2 x^2 - 1) gs(x)
sw0(x)  = gs(x - 2) + gs(x + 2)
sw1(x)  = gs(x - 2) - gs(x + 2)

-- the harmonic oscillator: ground state and two excited states
h0 = @[u0: R -> R]
  int[x: -6..6] (0.5 dpsi(u0)(x)^2 + Vh(x) u0(x)^2)
  st int[x: -6..6] u0(x)^2 = 1
h0 via newton disc u0: cheb(48) start u0: gs

h1 = @[u1: R -> R]
  int[x: -6..6] (0.5 dpsi(u1)(x)^2 + Vh(x) u1(x)^2)
  st int[x: -6..6] u1(x)^2 = 1,
     int[x: -6..6] u1(x) u0(x) = 0
h1 via newton disc u1: cheb(48) start u1: sx

h2 = @[u2: R -> R]
  int[x: -6..6] (0.5 dpsi(u2)(x)^2 + Vh(x) u2(x)^2)
  st int[x: -6..6] u2(x)^2 = 1,
     int[x: -6..6] u2(x) u0(x) = 0,
     int[x: -6..6] u2(x) u1(x) = 0
h2 via newton disc u2: cheb(48) start u2: sxx

-- the double well: the tunnelling pair
w0 = @[v0: R -> R]
  int[x: -6..6] (0.5 dpsi(v0)(x)^2 + Vw(x) v0(x)^2)
  st int[x: -6..6] v0(x)^2 = 1
w0 via newton disc v0: cheb(48) start v0: sw0

w1 = @[v1: R -> R]
  int[x: -6..6] (0.5 dpsi(v1)(x)^2 + Vw(x) v1(x)^2)
  st int[x: -6..6] v1(x)^2 = 1,
     int[x: -6..6] v1(x) v0(x) = 0
w1 via newton disc v1: cheb(48) start v1: sw1
```

</details>

### [tunneling](files/tunneling/README.md)

*default chose `w0` as a line* — [the pictures](files/tunneling/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin w0: objective 0.900407 via newton, converged, violation 3.6e-13*

| sel, by hand | sellab, 3 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/tunneling/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tunneling/tunneling.png" width="440" alt="tunneling, drawn by its sel example"></a> | <a href="files/tunneling/README.md"><img src="files/tunneling/view-0.png" width="440" alt="tunneling, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the splitting, read off the two states ; well half-separation a ; E1 - E0 ; logy
:add follow w1 a=1..4 (9) plot abs(split)
:figure
```

</details>

<details><summary>the program (paste it into sellab)</summary>

```sel
-- quantum tunnelling in a double well: V = (x^2 - a^2)^2 / 8, two wells
-- at +-a. The ground state w0 is even, the first excited state w1 odd;
-- their splitting E1 - E0 falls like exp(-2 a^3/3) as the wells separate.
a = 2.0
Vw(x) = (x^2 - a^2)^2 / 8
dpsi(u) = \x. '[x] u(x)

-- parity-pure starting sketches: a Gaussian in each well, added / subtracted
gs(x)  = exp(-a x^2 / 2)
sw0(x) = gs(x - a) + gs(x + a)
sw1(x) = gs(x - a) - gs(x + a)

w0 = @[v0: R -> R]
  int[x: -6..6] (0.5 dpsi(v0)(x)^2 + Vw(x) v0(x)^2)
  st int[x: -6..6] v0(x)^2 = 1
w0 via newton disc v0: cheb(96) quad 128 start v0: sw0

w1 = @[v1: R -> R]
  int[x: -6..6] (0.5 dpsi(v1)(x)^2 + Vw(x) v1(x)^2)
  st int[x: -6..6] v1(x)^2 = 1,
     int[x: -6..6] v1(x) v0(x) = 0
w1 via newton disc v1: cheb(96) quad 128 start v1: sw1

-- Herring's boundary-flux formula, one expression over the two solved
-- states: the splitting read where the wavefunctions cross the barrier,
-- not by subtracting two energies that agree to fifteen digits
split = v0(0.0) * dpsi(v1)(0.0) / (2 * int[x: 0.0..6.0] v0(x) v1(x))

-- the protection the formula leans on, measured: +1 for a pure even
-- state, -1 for a pure odd one
parity0 = int[x: -6..6] v0(x) v0(0 - x)
parity1 = int[x: -6..6] v1(x) v1(0 - x)
```

</details>

### [hydrogen](files/hydrogen/README.md)

*solved `h1s`; the program's own `picture` definition drew it* — [the pictures](files/hydrogen/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin h1s: objective -0.5 via newton, converged, violation 5.5e-12*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/hydrogen/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/hydrogen/hydrogen.png" width="440" alt="hydrogen, drawn by its sel example"></a> | <a href="files/hydrogen/README.md"><img src="files/hydrogen/view-0.png" width="440" alt="hydrogen, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
E[u] = int_0^Rm ( u'(r)^2/2 - u(r)^2/r ) dr,  int u^2 = 1
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Hydrogen, from the radial energy functional (atomic units).
-- u(r) = r R(r); the envelope r (Rm - r) pins u at both ends and cancels the
-- 1/r in the radial Laplacian.  It is divided by Rm^2/4 so it stays O(1):
-- an O(Rm^2) envelope leaves the gradient norm stuck ~1e-5 at a ten-digit
-- energy, and the witness (rightly) refuses to call that converged.
--
-- math: E[u] = int_0^Rm ( u'(r)^2/2 - u(r)^2/r ) dr,  int u^2 = 1
Rm = 30.0
env(r) = r * (Rm - r) / 225.0
rad(w)  = \r. env(r) * w(r)
drad(w) = \r. '[r] rad(w)(r)
sk1(r) = exp(-r)
sk2(r) = (1.0 - r / 2.0) * exp(-r / 2.0)

-- the ground state: -u(r)^2/r written as -(r (Rm-r)^2 / 225^2) w^2, no 1/r
h1s = @[w1: R -> R] int[r: 0.0..Rm] (0.5 * drad(w1)(r)^2 - (r * (Rm - r)^2 / 50625.0) * w1(r)^2)
  st int[r: 0.0..Rm] rad(w1)(r)^2 = 1
h1s via newton disc w1: cheb(56) quad 96 start w1: sk1

-- the 2s state: the same energy, orthogonal to the ground state
h2s = @[w2: R -> R] int[r: 0.0..Rm] (0.5 * drad(w2)(r)^2 - (r * (Rm - r)^2 / 50625.0) * w2(r)^2)
  st int[r: 0.0..Rm] rad(w2)(r)^2 = 1,
     int[r: 0.0..Rm] rad(w2)(r) * rad(w1)(r) = 0
h2s via newton disc w2: cheb(56) quad 96 start w2: sk2

-- Static polarizability: the second-order energy in a unit field is itself a
-- minimum (Dalgarno-Lewis).  psi1 = cos(theta) f(r) / r with f = pf(g), so
-- no perturbation ladder: one more selection, chained on the solved w1.
-- The envelope r^2 (Rm - r) is divided by 4000 (its maximum) for the same
-- O(1) reason as above.
--
-- math: E2 = min_f (4pi/3) [ int ( f'^2/2 + f^2/r^2 - f^2/r + f^2/2 ) dr
--                            + 2/sqrt(4pi) int f r u1s ],  alpha = -2 E2
pf(g)  = \r. r^2 * (Rm - r) * g(r) / 4000.0
dpf(g) = \r. '[r] pf(g)(r)
stark = @[g: R -> R] (4.0 * pi / 3.0) * ((int[r: 0.0..Rm] (0.5 * dpf(g)(r)^2 + (r * (Rm - r) * g(r) / 4000.0)^2 - r^3 * ((Rm - r) * g(r) / 4000.0)^2 + 0.5 * pf(g)(r)^2))
        + (2.0 / sqrt(4.0 * pi)) * (int[r: 0.0..Rm] pf(g)(r) * r * rad(w1)(r)))
stark via newton disc g: cheb(56) quad 96

-- the picture: the ground state's radial probability density u(r)^2 --
-- the physical curve, not the envelope-divided helper w1
-- xaxis: r  (Bohr radii)
picture[i: 0..240] = rad(w1)(ri)^2
  where ri = Rm * i / 240
picture_x[i: 0..240] = Rm * i / 240
```

</details>

### [aufbau](files/aufbau/README.md)

*solved `c1s`; the program's own `picture` definition drew it* — [the pictures](files/aufbau/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmin c1s: objective -0.5 via eigen, converged, violation 1.6e-15*

| sel, by hand | sellab, 16 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/aufbau/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/aufbau/aufbau.png" width="440" alt="aufbau, drawn by its sel example"></a> | <a href="files/aufbau/README.md"><img src="files/aufbau/view-0.png" width="440" alt="aufbau, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
c3s
c3d
c4f
:panel radial density, bare nucleus ; r (Bohr radii) ; probability ; xlim=0..30
:add curve r0(u1)(r)^2 ; r=0..30 ; as 1s
:add curve r0(u2)(r)^2 ; r=0..30 ; as 2s
:add curve r0(u3)(r)^2 ; r=0..30 ; as 3s
:add curve r2(dd3)(r)^2 ; r=0..30 ; as 3d
dz(x, z) = (r2(dd3)(q) / q * (3 (z / q)^2 - 1))^2 where q = sqrt(x^2 + z^2) + 0.01
fz(x, z) = (r3(f4)(q) / q * (5 (z / q)^3 - 3 z / q))^2 where q = sqrt(x^2 + z^2) + 0.01
:panel 3d (m = 0) ; x (Bohr radii) ; z
:add image dz(x, z) ; x=-26..26, z=-26..26, n=241
:panel 4f (m = 0) ; x (Bohr radii) ; z
:add image fz(x, z) ; x=-26..26, z=-26..26, n=241
:figure
```

</details>

```math
E_{nl} = min_u int ( u'^2/2 + l(l+1) u^2 / (2 r^2) - Z(r) u^2 / r ) dr,
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The shells of hydrogen, and why 4s fills before 3d.
--
-- Each orbital nl is a selection over the radial function u = r R(r):
-- minimise the radial energy at angular momentum l, orthogonal to the
-- same-l states below.  For the bare Coulomb potential every l at the
-- same n lands on E = -1/(2 n^2) -- the famous accidental degeneracy.
-- Screen the nucleus (scr below: charge Zc seen up close, 1 from far
-- away) and the shells split by penetration: s dives, d barely moves,
-- and 4s drops BELOW 3d -- the aufbau inversion that shapes the
-- periodic table's fourth row.
--
-- math: E_{nl} = min_u int ( u'^2/2 + l(l+1) u^2 / (2 r^2) - Z(r) u^2 / r ) dr,
--       int u^2 = 1,  u perp same-l states below;  Coulomb: E = -1/(2n^2)
--
-- The envelope r^(l+1) (Rm - r) carries the exact r^(l+1) origin
-- behaviour and pins the far wall; each is divided by its own maximum
-- so it stays O(1) (an O(Rm^2) envelope strands the gradient at 1e-5
-- and the witness rightly refuses to certify).
--
-- Every rung is quadratic with a unit norm and orthogonality to the
-- states below -- exactly a generalized eigenproblem -- so each is
-- solved via eigen: the global discrete optimum, no starting sketch.
-- Except where the eigen witness refuses to certify: the r^3 and r^4
-- envelopes of c3d, c4f and z3d leave the norm form with numerically
-- null directions, which eigen must drop (the caveat names them).
-- On z3d the drop restricts the subspace enough to raise the energy
-- by 2e-4, so those three rungs stay on newton -- the caveat is the
-- boundary of trust, and run.py pins the z3d gap as a check.
Rm = 60.0
Zc = 8.0
sc = 1.0
scr(r) = 1.0 + (Zc - 1.0) * exp(-r / sc)

n0 = Rm^2.0 / 4.0
n1 = (2.0 * Rm / 3.0)^2.0 * (Rm / 3.0)
n2 = (3.0 * Rm / 4.0)^3.0 * (Rm / 4.0)
n3 = (4.0 * Rm / 5.0)^4.0 * (Rm / 5.0)
e0(r) = r * (Rm - r) / n0
e1(r) = r^2.0 * (Rm - r) / n1
e2(r) = r^3.0 * (Rm - r) / n2
e3(r) = r^4.0 * (Rm - r) / n3
r0(w) = \r. e0(r) * w(r)
r1(w) = \r. e1(r) * w(r)
r2(w) = \r. e2(r) * w(r)
r3(w) = \r. e3(r) * w(r)
d0(w) = \r. '[r] r0(w)(r)
d1(w) = \r. '[r] r1(w)(r)
d2(w) = \r. '[r] r2(w)(r)
d3(w) = \r. '[r] r3(w)(r)

-- u^2 / r^2 and u^2 / r with the envelope already squared: no 1/r anywhere
q0(r) = (Rm - r)^2.0 / n0^2.0
q1(r) = r^2.0 * (Rm - r)^2.0 / n1^2.0
q2(r) = r^4.0 * (Rm - r)^2.0 / n2^2.0
q3(r) = r^6.0 * (Rm - r)^2.0 / n3^2.0

-- the only starts left: the three iterative rungs below want a sketch
-- of where to begin; an eigensolve needs none
g3d(r) = exp(-r / 3.0)
g4f(r) = exp(-r / 4.0)
y3d(r) = exp(-0.7 * r)

-- ----------------------------------------------------- bare Coulomb
c1s = @[u1: R -> R] int[r: 0.0..Rm] (0.5 * d0(u1)(r)^2 - r * q0(r) * u1(r)^2)
  st int[r: 0.0..Rm] r0(u1)(r)^2 = 1
c1s via eigen disc u1: cheb(72) quad 130

c2s = @[u2: R -> R] int[r: 0.0..Rm] (0.5 * d0(u2)(r)^2 - r * q0(r) * u2(r)^2)
  st int[r: 0.0..Rm] r0(u2)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u2)(r) * r0(u1)(r) = 0
c2s via eigen disc u2: cheb(72) quad 130

c3s = @[u3: R -> R] int[r: 0.0..Rm] (0.5 * d0(u3)(r)^2 - r * q0(r) * u3(r)^2)
  st int[r: 0.0..Rm] r0(u3)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u3)(r) * r0(u1)(r) = 0,
     int[r: 0.0..Rm] r0(u3)(r) * r0(u2)(r) = 0
c3s via eigen disc u3: cheb(72) quad 130

c4s = @[u4: R -> R] int[r: 0.0..Rm] (0.5 * d0(u4)(r)^2 - r * q0(r) * u4(r)^2)
  st int[r: 0.0..Rm] r0(u4)(r)^2 = 1,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u1)(r) = 0,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u2)(r) = 0,
     int[r: 0.0..Rm] r0(u4)(r) * r0(u3)(r) = 0
c4s via eigen disc u4: cheb(72) quad 130

c2p = @[p2: R -> R] int[r: 0.0..Rm] (0.5 * d1(p2)(r)^2 + q1(r) * p2(r)^2 - r * q1(r) * p2(r)^2)
  st int[r: 0.0..Rm] r1(p2)(r)^2 = 1
c2p via eigen disc p2: cheb(72) quad 130

c3p = @[p3: R -> R] int[r: 0.0..Rm] (0.5 * d1(p3)(r)^2 + q1(r) * p3(r)^2 - r * q1(r) * p3(r)^2)
  st int[r: 0.0..Rm] r1(p3)(r)^2 = 1,
     int[r: 0.0..Rm] r1(p3)(r) * r1(p2)(r) = 0
c3p via eigen disc p3: cheb(72) quad 130

c3d = @[dd3: R -> R] int[r: 0.0..Rm] (0.5 * d2(dd3)(r)^2 + 3.0 * q2(r) * dd3(r)^2 - r * q2(r) * dd3(r)^2)
  st int[r: 0.0..Rm] r2(dd3)(r)^2 = 1
c3d via newton disc dd3: cheb(72) quad 130 start dd3: g3d

c4f = @[f4: R -> R] int[r: 0.0..Rm] (0.5 * d3(f4)(r)^2 + 6.0 * q3(r) * f4(r)^2 - r * q3(r) * f4(r)^2)
  st int[r: 0.0..Rm] r3(f4)(r)^2 = 1
c4f via newton disc f4: cheb(72) quad 130 start f4: g4f

-- --------------------------------------------- the screened nucleus
z1s = @[v1: R -> R] int[r: 0.0..Rm] (0.5 * d0(v1)(r)^2 - scr(r) * r * q0(r) * v1(r)^2)
  st int[r: 0.0..Rm] r0(v1)(r)^2 = 1
z1s via eigen disc v1: cheb(88) quad 150

z2s = @[v2: R -> R] int[r: 0.0..Rm] (0.5 * d0(v2)(r)^2 - scr(r) * r * q0(r) * v2(r)^2)
  st int[r: 0.0..Rm] r0(v2)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v2)(r) * r0(v1)(r) = 0
z2s via eigen disc v2: cheb(88) quad 150

z3s = @[v3: R -> R] int[r: 0.0..Rm] (0.5 * d0(v3)(r)^2 - scr(r) * r * q0(r) * v3(r)^2)
  st int[r: 0.0..Rm] r0(v3)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v3)(r) * r0(v1)(r) = 0,
     int[r: 0.0..Rm] r0(v3)(r) * r0(v2)(r) = 0
z3s via eigen disc v3: cheb(88) quad 150

z4s = @[v4: R -> R] int[r: 0.0..Rm] (0.5 * d0(v4)(r)^2 - scr(r) * r * q0(r) * v4(r)^2)
  st int[r: 0.0..Rm] r0(v4)(r)^2 = 1,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v1)(r) = 0,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v2)(r) = 0,
     int[r: 0.0..Rm] r0(v4)(r) * r0(v3)(r) = 0
z4s via eigen disc v4: cheb(88) quad 150

z2p = @[w2: R -> R] int[r: 0.0..Rm] (0.5 * d1(w2)(r)^2 + q1(r) * w2(r)^2 - scr(r) * r * q1(r) * w2(r)^2)
  st int[r: 0.0..Rm] r1(w2)(r)^2 = 1
z2p via eigen disc w2: cheb(88) quad 150

z3p = @[w3: R -> R] int[r: 0.0..Rm] (0.5 * d1(w3)(r)^2 + q1(r) * w3(r)^2 - scr(r) * r * q1(r) * w3(r)^2)
  st int[r: 0.0..Rm] r1(w3)(r)^2 = 1,
     int[r: 0.0..Rm] r1(w3)(r) * r1(w2)(r) = 0
z3p via eigen disc w3: cheb(88) quad 150

z3d = @[x3: R -> R] int[r: 0.0..Rm] (0.5 * d2(x3)(r)^2 + 3.0 * q2(r) * x3(r)^2 - scr(r) * r * q2(r) * x3(r)^2)
  st int[r: 0.0..Rm] r2(x3)(r)^2 = 1
z3d via newton disc x3: cheb(88) quad 150 start x3: y3d

-- the picture: the 1s radial probability density u(r)^2, not the
-- envelope-divided helper
-- xaxis: r  (Bohr radii)
picture[i: 0..240] = (e0(ri) * u1(ri))^2
  where ri = Rm * i / 240
picture_x[i: 0..240] = Rm * i / 240
```

</details>

### [helium](files/helium/README.md)

*solved `atom`; the program's own `picture` definition drew it* — [the pictures](files/helium/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin atom: objective -2.90372 via lbfgs >> newton, converged, violation 2.4e-10*

| sel, by hand | sellab, 14 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/helium/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/helium/helium.png" width="440" alt="helium, drawn by its sel example"></a> | <a href="files/helium/README.md"><img src="files/helium/view-0.png" width="440" alt="helium, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
E=\min_\psi\int\Big(\tfrac12\big[r_1r_2r_{12}(\Psi_1^2+\Psi_2^2+2\Psi_u^2)+r_2(r_1^2-r_2^2+r_{12}^2)\Psi_1\Psi_u+r_1(r_2^2-r_1^2+r_{12}^2)\Psi_2\Psi_u\big]+\big(r_1r_2-Z\,r_{12}(r_1+r_2)\big)\psi^2\Big)\ \ \text{st}\ \int r_1r_2r_{12}\,\psi^2=1
```

<details><summary>the program (paste it into sellab)</summary>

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
```

</details>

### [h2plus](files/h2plus/README.md)

*solved `bond`; the program's own `picture` definition drew it* — [the pictures](files/h2plus/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin bond: objective -0.602635 via newton, converged, violation 3.8e-11*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/h2plus/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/h2plus/h2plus.png" width="440" alt="h2plus, drawn by its sel example"></a> | <a href="files/h2plus/README.md"><img src="files/h2plus/view-0.png" width="440" alt="h2plus, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
R0 = 1.0
:panel the molecular bond ; proton separation R (Bohr radii) ; total energy (Hartree)
:add follow clamp R0=[1, 1.25, 1.5, 1.75, 2, 2.3, 3, 4, 5, 6]
bond
:add points [[Rb, U(v, 0.9 + 0.26 * Rb, Rb)]] ; size=110, as the solve that picks R itself
:figure
```

</details>

```math
E(v, R) = (2/R^2) int ((x^2-1) psi_x^2 + (1-e^2) psi_e^2)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The hydrogen molecular ion, in prolate spheroidal coordinates (x, e):
-- x in [1, Xm] runs outward, e in [-1, 1] runs from one proton to the other.
-- Minimising over the wavefunction AND the proton separation at once gives
-- the equilibrium bond: one selection, no scan.
--
-- The ansatz peels off the exponential decay, psi = exp(-b (x - 1)) v, and
-- the decay rate must track the molecule: b = 0.9 + 0.26 R (fitted once by
-- making b an unknown and reading off its solved values; a fixed b = 0.7 R
-- decays too fast at R = 4 and leaves the basis unresolved there).
--
-- math: E(v, R) = (2/R^2) int ((x^2-1) psi_x^2 + (1-e^2) psi_e^2)
--                 - (4/R) int x psi^2 + 1/R,
--       st int (x^2 - e^2) psi^2 = 1,  minimised over v AND R
Xm = 12.0  -- the box must hold the state: at Xm = 9 the energy dips
           -- 3e-8 BELOW the exact bound (nothing pins psi at the wall,
           -- so truncating the functional voids the bound theorem)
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

-- the same molecule with the protons clamped at R0 (data): the energy curve
clamp = @[vc: (R, R) -> R] U(vc, 0.9 + 0.26 * R0, R0)
  st int[x: 1.0..Xm, e: -1.0..1.0] (x^2 - e^2) * psi(vc, 0.9 + 0.26 * R0)(x, e)^2 = 1
clamp via lbfgs(400) >> newton disc vc: cheb(20, 10) quad 56 start vc: one

-- the picture: the electron density along the molecular axis -- two
-- proton cusps and the bond between them, not the raw 2-D helper.
-- The unit-norm constraint leaves out the volume element's constant
-- 2 pi (R/2)^3, so the density divides it back in (F95).
-- On the axis, between the nuclei x = 1 and e runs with z; outside,
-- e = +/-1 and x runs with z.
-- xaxis: z along the molecular axis  (Bohr radii)
picture[i: 0..240] = (exp(-(0.9 + 0.26 * Rb) * (xo - 1.0)) * v(xo, eo))^2
                     / (2.0 * pi * (Rb / 2.0)^3)
  where zi = 0.0 - 4.0 + 8.0 * i / 240,
        az = abs(zi),
        xo = select(az > Rb / 2.0, 2.0 * az / Rb, 1.0),
        eo = select(az > Rb / 2.0, select(zi >= 0.0, 1.0, 0.0 - 1.0), 2.0 * zi / Rb)
picture_x[i: 0..240] = 0.0 - 4.0 + 8.0 * i / 240
```

</details>

### [qbounce](files/qbounce/README.md)

*solved `n1`; the program's own `picture` definition drew it* — [the pictures](files/qbounce/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin n1: objective 1.85576 via newton, converged, violation 1.3e-11*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/qbounce/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/qbounce/qbounce.png" width="440" alt="qbounce, drawn by its sel example"></a> | <a href="files/qbounce/README.md"><img src="files/qbounce/view-0.png" width="440" alt="qbounce, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
n3
au = 5.87
:panel a neutron bouncing on a mirror ; energy, as a height (um) ; height above the mirror (um)
:add path [13.7 + 4 bz(a1)(z), au z] ; z=0..10.5 ; as n = 1
:add path [24.0 + 4 bz(a2)(z), au z] ; z=0..10.5 ; as n = 2
:add path [32.4 - 4 bz(a3)(z), au z] ; z=0..10.5 ; as n = 3
:add path [s, s] ; s=10..45 ; dashed, color=gray, as classical turning height
:figure
```

</details>

```math
E_n = min_u int_0^Zm ( u'(z)^2/2 + z u(z)^2 ) dz,  int u^2 = 1,
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A neutron bouncing on a mirror under gravity: -u''/2 + z u, u(0) = 0.
-- In these units the eigenvalues are the negated Airy zeros divided by 2^(1/3),
-- and one unit of z is (hbar^2 / (m^2 g))^(1/3) = 7.40 micrometres: quantum
-- mechanics at a scale you could almost see.
--
-- math: E_n = min_u int_0^Zm ( u'(z)^2/2 + z u(z)^2 ) dz,  int u^2 = 1,
--       orthogonal to the states below; E_n = -a_n / 2^(1/3)
--
-- The envelope z (Zm - z) pins u at the mirror and the far wall; it is
-- divided by Zm^2/4 so it stays O(1) and the gradient test is meaningful.
Zm = 14.0
bz(w)  = \z. z * (Zm - z) * w(z) / 49.0
dbz(w) = \z. '[z] bz(w)(z)
b1s(z) = exp(-(z - 1.5)^2)
b2s(z) = (z - 2.5) * exp(-(z - 2.5)^2 / 2.0)
b3s(z) = ((z - 3.5)^2 - 1.0) * exp(-(z - 3.5)^2 / 3.0)

n1 = @[a1: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a1)(z)^2 + z * bz(a1)(z)^2)
  st int[z: 0.0..Zm] bz(a1)(z)^2 = 1
n1 via newton disc a1: cheb(48) quad 80 start a1: b1s

n2 = @[a2: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a2)(z)^2 + z * bz(a2)(z)^2)
  st int[z: 0.0..Zm] bz(a2)(z)^2 = 1,
     int[z: 0.0..Zm] bz(a2)(z) * bz(a1)(z) = 0
n2 via newton disc a2: cheb(48) quad 80 start a2: b2s

n3 = @[a3: R -> R] int[z: 0.0..Zm] (0.5 * dbz(a3)(z)^2 + z * bz(a3)(z)^2)
  st int[z: 0.0..Zm] bz(a3)(z)^2 = 1,
     int[z: 0.0..Zm] bz(a3)(z) * bz(a1)(z) = 0,
     int[z: 0.0..Zm] bz(a3)(z) * bz(a2)(z) = 0
n3 via newton disc a3: cheb(48) quad 80 start a3: b3s

-- the picture: the ground state's density against height, micrometre-
-- scale quantum mechanics -- not the raw helper a1
-- xaxis: height z  (units of 7.39 um)
picture[i: 0..240] = bz(a1)(zi)^2
  where zi = Zm * i / 240
picture_x[i: 0..240] = Zm * i / 240
```

</details>

### [solitons](files/solitons/README.md)

*default chose `kink` as a line* — [the pictures](files/solitons/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmin kink: objective 0.942809 via lbfgs(200) >> newton, converged*

| sel, by hand | sellab, 15 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/solitons/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/solitons/solitons.png" width="440" alt="solitons, drawn by its sel example"></a> | <a href="files/solitons/README.md"><img src="files/solitons/view-0.png" width="440" alt="solitons, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel kink ; x ; field
kink
:add curve select(x < 0, 0 - 1, 1) * phi(abs(x)) ; x=-6..6
:panel Higgs vortex ; distance from the core
vortex
:add curve f(r) ; r=0..8 ; as Higgs field f
:add curve da(r) / r ; r=0.02..8 ; as magnetic field B
:panel BPS monopole ; distance from the centre
monopole
:add curve H(x) ; x=0..14 ; as Higgs field H
:add curve K(x) ; x=0..14 ; as gauge field K
:panel Skyrmion ; distance from the centre ; profile F
skyrmion
:add curve F(r) ; r=0..8
:figure
```

</details>

```math
E = min_fields int (gradient energy + potential energy) dx, with the
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Four solitons of classical field theory, each the least-energy field in
-- its topological sector. Three have exact energies (Bogomolny bounds).
--
-- math: E = min_fields int (gradient energy + potential energy) dx, with the
--       boundary values that fix the topology built into the ansatz
--
-- Each field is (a fixed part with the right boundary values) + (an envelope
-- that vanishes there) * (the unknown), so no constraint is needed.

-- 1. phi^4 kink: the wall between the vacua -1 and +1. It is odd, so half
-- the line is enough. Exact: phi = tanh(x / sqrt(2)), E = 2 sqrt(2) / 3.
Xk = 10.0
kink = @[v: R -> R] 2 * int[x: 0.0..Xk] (0.5 dphi(x)^2 + 0.25 (phi(x)^2 - 1)^2)
  where phi(x) = x / Xk + x (Xk - x) v(x),
        dphi(x) = ('[x] phi(x))
kink via lbfgs(200) >> newton disc v: cheb(48) quad 128

-- 2. Abelian Higgs (Nielsen-Olesen) vortex, winding 1, critical coupling:
-- Higgs profile f, gauge profile a. Exact: E = pi per unit length.
Xv = 14.0
vortex = @[g: R -> R, h: R -> R] 2 pi * int[r: 0.0..Xv] (0.5 da(r)^2 / r + 0.5 r df(r)^2 + 0.5 f(r)^2 (1 - a(r))^2 / r + 0.125 r (f(r)^2 - 1)^2)
  where f(r) = r / Xv + r (Xv - r) g(r),
        a(r) = (r / Xv)^2 + r^2 (Xv - r) h(r),
        df(r) = ('[r] f(r)),
        da(r) = ('[r] a(r))
vortex via lbfgs(400) >> newton disc g: cheb(48), h: cheb(48) quad 160

-- 3. 't Hooft-Polyakov monopole, BPS limit: Higgs H, gauge K. The massless
-- Higgs has a 1/x tail; the two terms after the integral are its energy and
-- the magnetic energy beyond Xm. Exact: E = 4 pi.
Xm = 14.0
monopole = @[p: R -> R, k: R -> R] 4 pi * ((int[x: 0.0..Xm] (dK(x)^2 + (K(x)^2 - 1)^2 / (2 x^2) + 0.5 x^2 dH(x)^2 + K(x)^2 H(x)^2)) + 0.5 Xm (1 - H(Xm))^2 + 1 / (2 Xm))
  where H(x) = x p(x),
        K(x) = (1 - (x / Xm)^2) (1 + x^2 k(x)),
        dH(x) = ('[x] H(x)),
        dK(x) = ('[x] K(x))
monopole via lbfgs(400) >> newton disc p: cheb(40), k: cheb(40) quad 128

-- 4. Massless hedgehog Skyrmion, baryon number 1, in units of its bound
-- 12 pi^2. The last term is the energy of the 1/r^2 tail beyond Xs. No
-- closed form: reference.py solves its Euler-Lagrange equation instead.
Xs = 20.0
skyrmion = @[q: R -> R] (1 / (3 pi)) * ((int[r: 0.0..Xs] (r^2 dF(r)^2 + 2 sin(F(r))^2 (1 + dF(r)^2) + sin(F(r))^4 / r^2)) + 2 Xs F(Xs)^2)
  where F(r) = pi / (1 + r^2) + r q(r),
        dF(r) = ('[r] F(r))
skyrmion via lbfgs(400) >> newton disc q: cheb(60) quad 200
```

</details>

### [bell](files/bell/README.md)

*default chose `m1` as a line* — [the pictures](files/bell/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin m1: objective 3.55726 via newton, converged, violation 8.7e-11*

| sel, by hand | sellab, 13 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/bell/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bell/bell.png" width="440" alt="bell, drawn by its sel example"></a> | <a href="files/bell/README.md"><img src="files/bell/view-0.png" width="440" alt="bell, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
m3
:panel where the mass is ; x ; density
:add fill rho(x) ; x=0..1 ; color=#ffcf4d
:add curve rho(x) ; x=0..1 ; color=#ffcf4d
:panel the three solved modes ; x ; shape
:add curve bubble(v1)(x) ; x=0..1 ; as first
:add curve bubble(v2)(x) ; x=0..1 ; as second
:add curve bubble(v3)(x) ; x=0..1 ; as third
en(v) = int[x: 0..1] 0.5 * du(bubble(v))(x)^2
:panel pitch, with the first at 220 Hz ; ; Hz
:add bars [220, 220 sqrt(en(v2) / en(v1)), 220 sqrt(en(v3) / en(v1))] ; each, as first, second, third
:figure
```

</details>

```math
\min_{u_k}\ \int_0^1\tfrac12\,u_k'(x)^2\,dx\quad\text{s.t.}\quad\int_0^1\rho\,u_k^2=1,\ \ \int_0^1\rho\,u_k u_j=0\ (j<k),\qquad\rho(x)=1-\beta\cos 2\pi x,\ \ u_k(0)=u_k(1)=0
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The bead-loaded string: turning a harmonic string into a metallic bell.
-- Contributed from a live run (2026-12-17).
--
-- A string on [0, 1] pinned at both ends (bubble factor x (1 - x) v(x))
-- has standing-wave modes minimising the Rayleigh quotient: the witness
-- objective is 0.5 * omega_k^2, each higher mode held rho-orthogonal to
-- the ones below it -- the same deflation as schrodinger and orbitals.
--
-- With uniform density the partials are the harmonic series 1 : 2 : 3.
-- Loading the middle (rho = 1 - bead cos(2 pi x), heavy at the centre)
-- drags down the fundamental, whose antinode sits on the load, while the
-- second mode, with a node there, barely moves: the ratios stretch to
-- the inharmonic series of a bell, and you can hear it.

-- math: \min_{u_k}\ \int_0^1\tfrac12\,u_k'(x)^2\,dx\quad\text{s.t.}\quad\int_0^1\rho\,u_k^2=1,\ \ \int_0^1\rho\,u_k u_j=0\ (j<k),\qquad\rho(x)=1-\beta\cos 2\pi x,\ \ u_k(0)=u_k(1)=0

bead = 0.75                    -- the bead's mass ratio; 0 is the plain string

rho(x) = 1.0 - bead * cos(2.0 * pi * x)
bubble(v) = \x. x * (1.0 - x) * v(x)
du(f) = \x. '[x] f(x)

-- mode-k sketches: sin(k pi x) over the pinned-ends bubble (the zeros
-- cancel), so each solve starts in its own mode's valley, not at the
-- symmetric zero saddle
seed1(x) = sqrt(2) sin(pi x) / max(x (1 - x), 1e-9)
seed2(x) = sqrt(2) sin(2 pi x) / max(x (1 - x), 1e-9)
seed3(x) = sqrt(2) sin(3 pi x) / max(x (1 - x), 1e-9)

m1 = @[v1: R -> R] int[x: 0..1] 0.5 * du(bubble(v1))(x)^2
  st int[x: 0..1] rho(x) * bubble(v1)(x)^2 = 1
m1 via newton disc v1: cheb(28) quad 40 start v1: seed1

m2 = @[v2: R -> R] int[x: 0..1] 0.5 * du(bubble(v2))(x)^2
  st int[x: 0..1] rho(x) * bubble(v2)(x)^2 = 1,
     int[x: 0..1] rho(x) * bubble(v2)(x) * bubble(v1)(x) = 0
m2 via newton disc v2: cheb(28) quad 40 start v2: seed2

m3 = @[v3: R -> R] int[x: 0..1] 0.5 * du(bubble(v3))(x)^2
  st int[x: 0..1] rho(x) * bubble(v3)(x)^2 = 1,
     int[x: 0..1] rho(x) * bubble(v3)(x) * bubble(v1)(x) = 0,
     int[x: 0..1] rho(x) * bubble(v3)(x) * bubble(v2)(x) = 0
m3 via newton disc v3: cheb(28) quad 40 start v3: seed3
```

</details>

### [blowup](files/blowup/README.md)

*solved `mode0`; the program's own `picture` definition drew it* — [the pictures](files/blowup/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin mode0: objective 5.27714e-07 via newton, converged, equation RMS 4.2e-04*

| sel, by hand | sellab, 17 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/blowup/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/blowup/blowup.png" width="440" alt="blowup, drawn by its sel example"></a> | <a href="files/blowup/README.md"><img src="files/blowup/view-0.png" width="440" alt="blowup, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
\min_{F,\,\lambda}\ \int_0^{L}\big(F''(y)-\tfrac{y}{2}F'(y)-\lambda F(y)+F(y)^3\big)^2\,dy\qquad\text{(three branches, selected by constraints on }\lambda\text{ and }F\text{)}
```

<details><summary>the program (paste it into sellab)</summary>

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
```

</details>

### [nls3d](files/nls3d/README.md)

*default chose `nls3d` as a line* — [the pictures](files/nls3d/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin nls3d: objective 4.69278e-06 via newton, converged, equation RMS 6.6e-04*

| sel, by hand | sellab, 11 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/nls3d/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nls3d/nls3d.png" width="440" alt="nls3d, drawn by its sel example"></a> | <a href="files/nls3d/README.md"><img src="files/nls3d/view-0.png" width="440" alt="nls3d, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
nls3d
Qr(r) = A / (1 + d * r^2 / 4) + (r / L)^2 * f(r)
Qi(r) = (r / L)^2 * g(r)
:panel the solved profile ; y ; Q(y)
:add curve sqrt(Qr(r)^2 + Qi(r)^2) ; r=0.05..10 ; as |Q|
:add curve Qr(r) ; r=0.05..10 ; as real part
:add curve Qi(r) ; r=0.05..10 ; as imaginary part
amp(r, s) = sqrt(Qr(q)^2 + Qi(q)^2) / sqrt(2 b (1 - s)) where q = min(r / sqrt(2 b (1 - s)), L)
:panel the wave collapsing: log(1 + |psi|) ; radius r ; t
:add image log(1 + amp(r, s)) ; r=0.01..3, s=0..0.995 ; cmap=magma, aspect=auto
:figure
```

</details>

```math
\min_{U}\ \int_0^{L}y^2\,\Big|U''+\tfrac{2}{y}U'-U+|U|^2U+i\,b\,(U+y\,U')\Big|^2dy\ +\ \text{tail conditions at }y=L,\qquad U=u+iw
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- 3D Supercritical Cubic Nonlinear Schrodinger (i psi_t + lap psi + |psi|^2 psi = 0)
-- Self-similar blow-up profile Q(y) = u(y) + i w(y) and unknown collapse rate b,
-- solved jointly for BOTH the complex spatial profile and the two nonlinear
-- eigenvalues (peak amplitude A and blow-up rate b) -- neither has a closed form:
--
--   Q'' + (2/y) Q' - Q + i b (Q + y Q') + |Q|^2 Q = 0
--
-- with Q'(0) = 0, Im Q(0) = 0, and outgoing radiation at y = L:
--   L Q'(L) + (1 + i/b) Q(L) = 0.

-- the ground branch's box and seed; run.py edits these per branch
-- math: \min_{U}\ \int_0^{L}y^2\,\Big|U''+\tfrac{2}{y}U'-U+|U|^2U+i\,b\,(U+y\,U')\Big|^2dy\ +\ \text{tail conditions at }y=L,\qquad U=u+iw

L  = 10.0
A0 = 1.88
b0 = 0.92
d  = 1.0

obj(f, g, A, b) =
  (int[y: 0.05..L] (ru(y)^2 + rw(y)^2))
  + 10.0 * ((L * up(L) + u(L) - w(L) / b)^2 + (L * wp(L) + w(L) + u(L) / b)^2)
  -- the decay factor keeps u(0) = A but lets a branch start (f = 0) from a
  -- decaying profile instead of a constant one: the first newton steps are
  -- then tame on every platform, and the basin stops depending on the
  -- machine's arithmetic. d is per-branch data, like the starts: 1 for the
  -- low branches, 0 for the multi-oscillation branch whose basin needs the
  -- flat start.
  where u(y)  = A / (1 + d * y^2 / 4) + (y / L)^2 * f(y)
        w(y)  = (y / L)^2 * g(y)
        up(y) = '[y] u(y)
        wp(y) = '[y] w(y)
        upp(y)= '[y] up(y)
        wpp(y)= '[y] wp(y)
        r2(y) = u(y)^2 + w(y)^2
        ru(y) = y * upp(y) + 2.0 * up(y) - y * (u(y) + b * (w(y) + y * wp(y)) - r2(y) * u(y))
        rw(y) = y * wpp(y) + 2.0 * wp(y) - y * (w(y) - b * (u(y) + y * up(y)) - r2(y) * w(y))

-- The low branches sit in basins newton reaches directly from their tuned
-- starts. The multi-oscillation branch does not: from any nearby start,
-- newton's early steps on this residual are platform-sensitive enough to
-- fall into the ground state's basin on some machines. lbfgs first walks
-- the residual down stably on every platform; newton then certifies.
nls3d = @[f: R -> R, g: R -> R, A: R, b: R] obj(f, g, A, b)
nls3d via newton disc f: cheb(22) disc g: cheb(22) quad 48 start A: A0 start b: b0

nls3d_far = @[f: R -> R, g: R -> R, A: R, b: R] obj(f, g, A, b)
nls3d_far via lbfgs >> newton disc f: cheb(22) disc g: cheb(22) quad 48 start A: A0 start b: b0
```

</details>

### [stokes](files/stokes/README.md)

*default chose `stokes` as a surface* — [the pictures](files/stokes/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin stokes: objective -0.00413757 via newton, converged, violation 8.6e-14*

| sel, by hand | sellab, 3 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/stokes/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/stokes/stokes.png" width="440" alt="stokes, drawn by its sel example"></a> | <a href="files/stokes/README.md"><img src="files/stokes/view-0.png" width="440" alt="stokes, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel two counter-rotating vortices, coloured by speed ; x ; y
:add stream u(x, y) ; x=0..1, y=0..1 ; density=1.6
:figure
```

</details>

```math
\min_{u}\ \int_0^1\int_0^1\Big(\tfrac12\,\lVert\nabla u\rVert^2 - f\cdot u\Big)\,dx\,dy\quad\text{s.t.}\quad \nabla\cdot u = 0
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Stokes flow: minimise the viscous dissipation of a velocity field under
-- the incompressibility constraint div(u) = 0, written as a constraint on a
-- vector-valued function unknown.
--
-- The problem is manufactured from an exact streamfunction
--
--     psi* = xi(x)^2 xi(y)^2 sin(2 pi x),    xi(t) = t (1 - t),
--
-- whose two lobes drive two counter-rotating vortices. u* = (psi*_y, -psi*_x)
-- is divergence-free and clamps on the boundary, and the body force
-- f = -lap u* is computed IN the program by differentiating psi* -- nothing
-- is derived by hand, and run.py checks the solved field against the same
-- closed form in numpy.

-- math: \min_{u}\ \int_0^1\int_0^1\Big(\tfrac12\,\lVert\nabla u\rVert^2 - f\cdot u\Big)\,dx\,dy\quad\text{s.t.}\quad \nabla\cdot u = 0

xi(t) = t (1 - t)
psi(x, y) = xi(x)^2 xi(y)^2 sin(2 pi x)
us1 = dy(psi)
us2(x, y) = 0 - dx(psi)(x, y)
f1(x, y) = 0 - lap(us1)(x, y)
f2(x, y) = 0 - lap(us2)(x, y)

stokes = @[v: (R, R) -> R[2]]
  int[x: 0..1, y: 0..1]
    (0.5 (('[x] u1(x, y))^2 + ('[y] u1(x, y))^2 + ('[x] u2(x, y))^2 + ('[y] u2(x, y))^2)
     - f1(x, y) u1(x, y) - f2(x, y) u2(x, y))
  st div(u)(x, y) = 0
  where
    u1(x, y) = xi(x) xi(y) v(x, y)[0]
    u2(x, y) = xi(x) xi(y) v(x, y)[1]
    u(x, y) = [u1(x, y), u2(x, y)]
stokes via newton disc v: cheb(14, 12)
```

</details>

### [trefoil](files/trefoil/README.md)

*default chose `field` as a slice* — [the pictures](files/trefoil/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin field: objective -2.49118e-06 via newton, converged*

| sel, by hand | sellab, 5 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/trefoil/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/trefoil/trefoil.png" width="440" alt="trefoil, drawn by its sel example"></a> | <a href="files/trefoil/README.md"><img src="files/trefoil/view-0.png" width="440" alt="trefoil, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the charged knot over its potential ; ; ; bare, equal, view=42/-60, zoom=1.1
:add floor u(x, y, 0.5) ; x=0..1, y=0..1 ; cmap=magma
kn[i: 0..M, c: 0..2] = select(c = 0, cx[mod(i, M)], select(c = 1, cy[mod(i, M)], cz[mod(i, M)]))
:add path kn
:figure
```

</details>

```math
\min_{u}\ \int_{[0,1]^3}\Big(\tfrac12|\nabla u|^2-\rho\,u\Big),\quad u|_{\partial}=0,\qquad\rho=\tfrac1M\sum_k e^{-\|x-c_k\|^2/2s^2}\ \ \text{(}c_k\text{ on a trefoil knot)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The electrostatic potential of a charged trefoil knot.
--
-- The charge density is a Gaussian tube along a trefoil curve (M sample
-- points cx, cy, cz with width s, from run.py), and the potential solves
-- -lap u = rho with u = 0 on the walls of the unit box -- stated, as
-- everywhere in SEL, as the energy minimisation
--
--     u = argmin int ( 0.5 |grad u|^2 - rho u ).
--
-- The unknown is a function of three variables; 12^3 = 1,728 Chebyshev
-- coefficients, so Newton runs matrix-free (CG on Hessian-vector products).

-- the charged trefoil, scaled into the unit box
-- math: \min_{u}\ \int_{[0,1]^3}\Big(\tfrac12|\nabla u|^2-\rho\,u\Big),\quad u|_{\partial}=0,\qquad\rho=\tfrac1M\sum_k e^{-\|x-c_k\|^2/2s^2}\ \ \text{(}c_k\text{ on a trefoil knot)}

M  = 120
s  = 0.08
tt[i: 0..M-1] = 2 pi i / M
cx[i: 0..M-1] = 0.5 + 0.13 (sin(tt[i]) + 2 sin(2 tt[i]))
cy[i: 0..M-1] = 0.5 + 0.13 (cos(tt[i]) - 2 cos(2 tt[i]))
cz[i: 0..M-1] = 0.5 + 0.22 (0 - sin(3 tt[i]))

rho(x, y, z) = +[k] exp(-((x - cx[k])^2 + (y - cy[k])^2 + (z - cz[k])^2) / (2 s^2)) / M

field = @[w: (R, R, R) -> R]
  int[x: 0..1, y: 0..1, z: 0..1]
    (0.5 (('[x] u(x, y, z))^2 + ('[y] u(x, y, z))^2 + ('[z] u(x, y, z))^2)
     - rho(x, y, z) u(x, y, z))
  where u(x, y, z) = x (1 - x) y (1 - y) z (1 - z) w(x, y, z)
field via newton disc w: cheb(12, 12, 12) quad 32
```

</details>

### [pendulum](files/pendulum/README.md)

*default chose `swing` as a line* — [the pictures](files/pendulum/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin swing: objective 1.47931e-07 via newton, converged, violation 1.4e-14, equation RMS 8.6e-05*

| sel, by hand | sellab, 12 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/pendulum/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/pendulum/pendulum.png" width="440" alt="pendulum, drawn by its sel example"></a> | <a href="files/pendulum/README.md"><img src="files/pendulum/view-0.png" width="440" alt="pendulum, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel every swing spirals into rest ; angle ; angular velocity ; xlim=-3.5..3.5, ylim=-2.9..2.9
:add stream [a, 0 - c a - sin(h)] ; h=-3.5..3.5, a=-2.9..2.9 ; plain, color=lightgray
th0 = 0.8
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 0.8
th0 = 1.6
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 1.6
th0 = 2.4
swing
:add path [th(t), th'(t)] ; t=0..20 ; as from 2.4
:figure
```

</details>

```math
\min_{\theta}\ \int_0^{20}\big(\theta''(t) + c\,\theta'(t) + \sin\theta(t)\big)^2\,dt,\qquad \theta(0)=\theta_0,\ \ \theta'(0)=0
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A damped nonlinear pendulum: choose the motion th: R -> R minimising the
-- squared ODE residual
--     th'' + c th' + sin(th) = 0,    th(0) = th0,  th'(0) = 0.
-- Solving an ODE as an argmin over a function is not a numerically gentle
-- method, yet the Chebyshev solution matches an RK45 integration to ~1e-5
-- even when launched near the inverted saddle (run.py checks, and draws the
-- phase portrait: trajectories spiralling through the vector field).
-- th0 below is a working default, so the program runs as pasted;
-- run.py replaces it (p.edit) to solve the whole family of starts.

-- math: \min_{\theta}\ \int_0^{20}\big(\theta''(t) + c\,\theta'(t) + \sin\theta(t)\big)^2\,dt,\qquad \theta(0)=\theta_0,\ \ \theta'(0)=0

c   = 0.25
th0 = 2.4

swing = @[th: R -> R] int[t: 0..20] (th''(t) + c th'(t) + sin(th(t)))^2
          st  th(0) = th0,  th'(0) = 0
swing via lsq disc th: cheb(48)
```

</details>

## Imaging

### [raytrace](files/raytrace/README.md)

**needs-driver** -- no selection solves alone: unknown name 'red' ([the row](files/raytrace/README.md))

| sel, by hand |
|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/raytrace/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/raytrace/raytrace.png" width="440" alt="raytrace, drawn by its sel example"></a> |

```math
\min_{c,\,r,\,a}\ \sum_{\text{pixels}}\big\lVert \mathrm{picture} - \mathrm{shade}(c, r, a)\big\rVert^2
```

<details><summary>the program (needs its driver's data today)</summary>

```sel
-- raytrace: which ball made this picture? The loss is a ray tracer (one
-- sphere, one distant light, a highlight, a dark sky), and the seven
-- unknowns are what the picture was made from: centre, radius, colour.
--
-- dx, dy, dz: one unit direction per pixel, from a camera at (0, 0, -3).
-- lx, ly, lz: the direction to the light. red, green, blue: the picture.

-- math: \min_{c,\,r,\,a}\ \sum_{\text{pixels}}\big\lVert \mathrm{picture} - \mathrm{shade}(c, r, a)\big\rVert^2

eye = -3.0
sig(s) = 1.0 / (1.0 + exp(-s))
soft(a) = 0.5 * (a + sqrt(a^2 + 0.001))        -- max(a, 0) with a rounded corner

-- halfway between the light and the viewer, for the highlight
hx = lx - dx
hy = ly - dy
hz = lz - dz
hn = sqrt(hx^2 + hy^2 + hz^2)

sky(low, rise) = low + rise * (0.5 + 0.5 * dy)

shade(cx, cy, cz, r, colour, behind) = hit * (colour * diff + spec) + (1.0 - hit) * behind
  where b     = -dx * cx - dy * cy + dz * (eye - cz)
        disc  = b^2 - (cx^2 + cy^2 + (eye - cz)^2 - r^2)
        hit   = sig(14.0 * disc)               -- a soft edge, so a miss still has a slope
        t     = -b - sqrt(soft(disc))
        nx    = (dx * t - cx) / r
        ny    = (dy * t - cy) / r
        nz    = (eye + dz * t - cz) / r
        diff  = 0.14 + 0.86 * soft(nx * lx + ny * ly + nz * lz)
        spec  = 0.62 * soft((nx * hx + ny * hy + nz * hz) / hn)^24

fit = @[cx, cy, cz, r, cr, cg, cb] ||red - shade(cx, cy, cz, r, cr, sky(0.04, 0.05))||^2
                                 + ||green - shade(cx, cy, cz, r, cg, sky(0.05, 0.07))||^2
                                 + ||blue - shade(cx, cy, cz, r, cb, sky(0.13, 0.16))||^2
  st r >= 0.15, r <= 1.5,
     cr >= 0, cr <= 1,
     cg >= 0, cg <= 1,
     cb >= 0, cb <= 1
fit via lbfgs start cx: -0.05, cy: -0.08, cz: 0.40, r: 0.52, cr: 0.28, cg: 0.72, cb: 0.88
```

</details>

### [ct](files/ct/README.md)

*default chose `ridge` as a heatmap* — [the pictures](files/ct/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmin ridge: objective 6.60092 via newton, converged*

| sel, by hand | sellab, 11 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/ct/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/ct/ct.png" width="440" alt="ct, drawn by its sel example"></a> | <a href="files/ct/README.md"><img src="files/ct/view-0.png" width="440" alt="ct, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
tvct
:panel backprojection, no ramp ; ; ; bare
:add image blur ; cmap=gray, origin=upper
:panel filtered backprojection ; ; ; bare
:add image fbp ; cmap=gray, origin=upper
:panel argmin, total variation ; ; ; bare
:add image x ; cmap=gray, origin=upper
ridge
:panel argmin, ridge ; ; ; bare
:add image x ; cmap=gray, origin=upper
:figure
```

</details>

```math
\min_{x}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\tfrac{\lambda_2}{2}\|x\|^2\qquad\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\lambda_{\mathrm{TV}}\mathrm{TV}_\epsilon(x),\qquad p=-\log(I/I_0),\ \ w=I/I_0
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use ct
-- Computed tomography: recover the attenuation map mu from photon counts.
--
-- Data: counts I [V, T] (view v, detector bin t), counts per ray I0, angles
-- th [V], detector offsets s [T], pixel centres c [m], penalties l2 and ltv.

-- Beer-Lambert: the log turns counts into line integrals
-- math: \min_{x}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\tfrac{\lambda_2}{2}\|x\|^2\qquad\min_{x\ge 0}\ \tfrac12\sum_{\text{rays}}w\,(Ax-p)^2+\lambda_{\mathrm{TV}}\mathrm{TV}_\epsilon(x),\qquad p=-\log(I/I_0),\ \ w=I/I_0

p       = -log(I / I0)

-- The Radon transform on a pixel grid. Pixel (i, j) lands on the detector at
-- c[j] cos(th) + c[i] sin(th) and is shared linearly between its two bins.
A[v, t, i, j] = max(0, 1 - abs(c[j] cos(th[v]) + c[i] sin(th[v]) - s[t]))
proj(x)[v, t] = A[v, t, i, j] x[i, j]               -- forward projection
back(q)[i, j] = (pi / V) A[v, t, i, j] q[v, t]      -- backprojection (the adjoint)

-- Filtered backprojection: no selection, just the closed form.
-- H is the ramp |w| as a convolution: 1/4 at lag 0, -1/(pi n)^2 at odd lags n.
H[t, r] = h(abs(s[t] - s[r]))
h(n)    = (n = 0) * 0.25 - (sin(pi n / 2) / (pi max(n, 1)))^2
blur    = back(p)                                   -- without the ramp
fbp     = back(p H)                                 -- with it

-- The same inversion as a selection; each line is one edit from the last
fid(x)  = 0.5 sum(I / I0 * (proj(x) - p)^2)         -- a ray's weight is its count
tv(x)   = +[i: 0..m-2, j: 0..m-2]
          sqrt((x[i+1, j] - x[i, j])^2 + (x[i, j+1] - x[i, j])^2 + eps)

ridge   = @[x: [m, m]]      fid(x) + 0.5 l2 sum(x^2)
tvct    = @[x: [m, m] >= 0] fid(x) + ltv tv(x)

ridge via newton
tvct  via lbfgs
```

</details>

### [dicom](files/dicom/README.md)

**no-sel-file** --  ([the row](files/dicom/README.md))

| sel, by hand |
|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/dicom/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/dicom/dicom.png" width="440" alt="dicom, drawn by its sel example"></a> |

### [xray](files/xray/README.md)

*solved `fit`; the program's own `picture` definition drew it* — [the pictures](files/xray/README.md) (default, 7 artifact renders, and the handcrafted figure)  
*argmin fit: objective 0.377008 via lbfgs >> lbfgs >> newton >> newton, converged, violation 4.0e-11*

| sel, by hand | sellab, 14 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/xray/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/xray/xray.png" width="440" alt="xray, drawn by its sel example"></a> | <a href="files/xray/README.md"><img src="files/xray/view-0.png" width="440" alt="xray, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
\min_{p,\,b}\ \frac{1}{M}\Big[\sum_m\frac{\big(\hat T_m(S)/T_m-1\big)^2}{\sigma^2}+\lambda\,\|D_2\,p\|^2\Big]\quad\text{s.t.}\quad\textstyle\sum_k E_k S_k=C,\qquad S_k=\mathrm{kram}_k\,p_k^2+b^2\,\mathrm{lines}_k
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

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
```

</details>

### [denoise](files/denoise/README.md)

*default chose `tikhonov` as a heatmap* — [the pictures](files/denoise/README.md) (default, 4 artifact renders, and the handcrafted figure)  
*argmin tikhonov: objective 57.4271 via lbfgs, converged*

| sel, by hand | sellab, 17 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/denoise/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/denoise/denoise.png" width="440" alt="denoise, drawn by its sel example"></a> | <a href="files/denoise/README.md"><img src="files/denoise/view-0.png" width="440" alt="denoise, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel clean ; ; ; bare
:add image clean ; origin=upper, cmap=viridis, range=0..1
:panel noisy ; ; ; bare
:add image y ; origin=upper, cmap=viridis, range=0..1
:panel Tikhonov blurs edges ; ; ; bare
tikhonov
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel Laplacian rings ; ; ; bare
laplacian
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel total variation ; ; ; bare
tv
:add image u ; origin=upper, cmap=viridis, range=0..1
:panel L1 total variation ; ; ; bare
l1_tv
:add image u ; origin=upper, cmap=viridis, range=0..1
:figure
```

</details>

```math
\min_{u}\ \tfrac12\|u-y\|^2+\lambda\,R(u),\quad R\in\big\{\|\nabla u\|^2,\ \|\Delta u\|^2,\ \textstyle\sum|\nabla u|,\ \sum h_\delta(|\nabla u|)\big\};\qquad\min_u\ \|u-y\|_1+\lambda\textstyle\sum|\nabla u|
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Five variational image denoisers, one line apart.
--
-- Everything below is prepared IN the program -- paste it and solve: a
-- phantom (ramp, plateau, disk), Gaussian noise by Box-Muller on hash
-- noise, salt-and-pepper outliers, the forward difference D (DT = D'),
-- the Neumann Laplacian L, and the regularisation parameters.

-- math: \min_{u}\ \tfrac12\|u-y\|^2+\lambda\,R(u),\quad R\in\big\{\|\nabla u\|^2,\ \|\Delta u\|^2,\ \textstyle\sum|\nabla u|,\ \sum h_\delta(|\nabla u|)\big\};\qquad\min_u\ \|u-y\|_1+\lambda\textstyle\sum|\nabla u|

N      = 48
eps    = 1e-4
delta  = 0.06
lam_h1 = 1.5
lam_h2 = 2.0
lam_tv = 0.22
lam_l1 = 0.70

-- the phantom: a linear ramp on the left half, a sharp plateau and a
-- sharp disk on the right (the three things denoisers disagree about)
xs[i: 0..N-1] = i / (N - 1)
onrmp(i, j) = 1.0 * (xs[j] < 0.5)
onplt(i, j) = 1.0 * ((i >= 6) * (i <= 19) * (j >= 27) * (j <= 41))
ondsk(i, j) = 1.0 * ((xs[j] - 0.72)^2 + (xs[i] - 0.72)^2 < 0.14^2)
clean[i: 0..N-1, j: 0..N-1] =
  select(ondsk(i, j) > 0, 0.95,
  select(onplt(i, j) > 0, 0.85, onrmp(i, j) * 0.70 * xs[i]))

-- deterministic noise: hash uniforms, Box-Muller gaussian, 2.5% impulses
frac(s)   = s - floor(s)
hsh(i, j, c) = frac(sin(12.9898 * i + 78.233 * j + c) * 43758.5453)
gz(i, j)  = sqrt(0 - 2.0 * log(hsh(i, j, 1.0) * 0.999998 + 1e-6))
            * cos(2.0 * pi * hsh(i, j, 2.0))
imp[i: 0..N-1, j: 0..N-1] = 1.0 * (hsh(i, j, 3.0) < 0.025)
spv(i, j) = select(hsh(i, j, 4.0) < 0.5, 0.0 - 0.25, 1.25)
y[i: 0..N-1, j: 0..N-1] =
  select(imp[i, j] > 0, spv(i, j), clean[i, j] + 0.055 * gz(i, j))

-- the operators
eq(a, b) = 1.0 * (abs(a - b) < 0.5)
D[i: 0..N-1, j: 0..N-1] = (i < N - 1) * (eq(j, i + 1) - eq(j, i))
DT[i: 0..N-1, j: 0..N-1] = D[j, i]
L = 0 - DT D

fid2(u)  = 0.5 sum((u - y)^2)
fid1(u)  = sum(sqrt((u - y)^2 + eps))

ux(u)    = D u
uy(u)    = u DT
g2(u)    = ux(u)^2 + uy(u)^2
lapu(u)  = L u + u L

-- 1. Tikhonov (H1): smooths noise, blurs sharp edges
tikhonov  = @[u: [N, N]] fid2(u) + lam_h1 * sum(g2(u))

-- 2. Biharmonic (H2): preserves linear ramps, rings at step edges
laplacian = @[u: [N, N]] fid2(u) + lam_h2 * sum(lapu(u)^2)

-- 3. Isotropic Total Variation (ROF): sharp edges, staircases on ramps
tv        = @[u: [N, N]] fid2(u) + lam_tv * sum(sqrt(g2(u) + eps))

-- 4. Huber-TV: sharp edges without staircasing on smooth ramps
huber_tv  = @[u: [N, N]] fid2(u) + lam_tv * sum(h)
  where r = sqrt(g2(u) + eps)
        h = (r <= delta) * (r^2 / (2 delta)) + (r > delta) * (r - 0.5 delta)

-- 5. Robust L1-TV: TV with L1 data fidelity, immune to impulse outliers
l1_tv     = @[u: [N, N]] fid1(u) + lam_l1 * sum(sqrt(g2(u) + eps))

tikhonov  via lbfgs start u: y
laplacian via lbfgs start u: y
tv        via lbfgs start u: y
huber_tv  via lbfgs start u: y
l1_tv     via lbfgs start u: y
```

</details>

### [color](files/color/README.md)

*default chose `upsample` as a line* — [the pictures](files/color/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin upsample: objective 1.01537 via newton, converged, violation 7.9e-10*

| sel, by hand | sellab, 18 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/color/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/color/color.png" width="440" alt="color, drawn by its sel example"></a> | <a href="files/color/README.md"><img src="files/color/view-0.png" width="440" alt="color, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
\min_{R}\ \int_0^1 R'(t)^2\,dt\quad\text{s.t.}\quad \int \bar x R = X,\ \int \bar y R = Y,\ \int \bar z R = Z,\quad 0 \le R \le 1
```

<details><summary>the program (paste it into sellab)</summary>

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
```

</details>

## Geometry and motion

### [teapot](files/teapot/README.md)

**needs-driver** -- no selection solves alone: None ([the row](files/teapot/README.md))

| sel, by hand |
|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/teapot/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/teapot/teapot.png" width="440" alt="teapot, drawn by its sel example"></a> |

```math
\mathrm{smin}_k(a,b)=\min(a,b)-\frac{\max(k-|a-b|,0)^2}{4k},\qquad t_{j}=t_{j-1}+0.9\,d(o+t_{j-1}r),\qquad n=\frac{\nabla d}{\lVert\nabla d\rVert}
```

<details><summary>the program (needs its driver's data today)</summary>

```sel
-- teapot: a teapot made of formulas, and a renderer for it, all in sel.
-- Every part is a signed distance (negative inside, zero on the surface),
-- and a soft minimum welds the parts together. Light is marched along each
-- ray as a recurrence, and the normals are derivatives of the same formulas.
-- y is up; the pot is turned about 22 degrees so spout and handle both show.
--
-- dx, dy, dz: one unit direction per pixel (run.py makes them).

-- math: \mathrm{smin}_k(a,b)=\min(a,b)-\frac{\max(k-|a-b|,0)^2}{4k},\qquad t_{j}=t_{j-1}+0.9\,d(o+t_{j-1}r),\qquad n=\frac{\nabla d}{\lVert\nabla d\rVert}

clamp(t, lo, hi) = max(lo, min(hi, t))
smin(a, b, k) = min(a, b) - max(k - abs(a - b), 0.0)^2 / (4.0 * k)
smax(a, b, k) = -smin(-a, -b, k)

-- the primitives
sd_sphere(px, py, pz, r) = sqrt(px^2 + py^2 + pz^2) - r

sd_ellipsoid(px, py, pz, rx, ry, rz) = k0 * (k0 - 1.0) / max(k1, 1e-6)
  where k0 = sqrt((px / rx)^2 + (py / ry)^2 + (pz / rz)^2)
        k1 = sqrt((px / (rx * rx))^2 + (py / (ry * ry))^2 + (pz / (rz * rz))^2)

sd_torus_xy(px, py, pz, R, r) = sqrt((sqrt(px^2 + py^2) - R)^2 + pz^2) - r
sd_torus_xz(px, py, pz, R, r) = sqrt((sqrt(px^2 + pz^2) - R)^2 + py^2) - r

sd_cap(px, py, pz, ax, ay, az, bx, by, bz, r) = sqrt(dx^2 + dy^2 + dz^2) - r
  where bax = bx - ax
        bay = by - ay
        baz = bz - az
        pax = px - ax
        pay = py - ay
        paz = pz - az
        h = clamp((pax * bax + pay * bay + paz * baz) / (bax^2 + bay^2 + baz^2), 0.0, 1.0)
        dx = pax - bax * h
        dy = pay - bay * h
        dz = paz - baz * h

sd_tcap(px, py, pz, ax, ay, az, bx, by, bz, r1, r2) = sqrt(dx^2 + dy^2 + dz^2) - (r1 + (r2 - r1) * h)
  where bax = bx - ax
        bay = by - ay
        baz = bz - az
        pax = px - ax
        pay = py - ay
        paz = pz - az
        h = clamp((pax * bax + pay * bay + paz * baz) / (bax^2 + bay^2 + baz^2), 0.0, 1.0)
        dx = pax - bax * h
        dy = pay - bay * h
        dz = paz - baz * h

-- the pot
pot(wx, wy, wz) = smin(smin(body_all, spout, 0.08), handle, 0.03)
  where c = 0.92718385
        s = 0.37460659
        x = c * wx + s * wz
        y = wy
        z = -s * wx + c * wz

        -- belly (a squashed ellipsoid with a flat base), foot ring, collar
        belly_raw = sd_ellipsoid(x, y, z, 0.88, 0.62, 0.88)
        belly     = smax(belly_raw, -(y + 0.56), 0.04)
        foot      = sd_torus_xz(x, y + 0.55, z, 0.50, 0.06)
        collar    = sd_torus_xz(x, y - 0.52, z, 0.52, 0.045)
        body_mid  = smin(smin(belly, foot, 0.03), collar, 0.03)

        -- lid, stem, knob
        lid_dome  = smax(sd_ellipsoid(x, y - 0.44, z, 0.58, 0.28, 0.58), -(y - 0.50), 0.02)
        knob_stem = sd_cap(x, y, z, 0.0, 0.68, 0.0, 0.0, 0.82, 0.0, 0.065)
        knob      = sd_sphere(x, y - 0.88, z, 0.13)
        body_all  = smin(smin(body_mid, lid_dome, 0.02), smin(knob_stem, knob, 0.025), 0.025)

        -- tapered spout with a rounded lip
        sp1   = sd_tcap(x, y, z, 0.68, -0.18, 0.0, 1.08, -0.02, 0.0, 0.17, 0.12)
        sp2   = sd_tcap(x, y, z, 1.08, -0.02, 0.0, 1.38, 0.44, 0.0, 0.12, 0.085)
        lip   = sd_sphere(x - 1.41, y - 0.47, z, 0.088)
        spout = smin(smin(sp1, sp2, 0.06), lip, 0.03)

        -- half a loop for the handle
        handle_raw = sd_torus_xy(x + 0.78, y - 0.04, z, 0.42, 0.075)
        handle     = smax(handle_raw, x + 0.42, 0.02)

floor_y = -0.61
scene(x, y, z) = min(pot(x, y, z), y - floor_y)

-- the normals: exact derivatives of the distance, one per pixel
gx(x, y, z) = '[x] sum(scene(x, y, z))
gy(x, y, z) = '[y] sum(scene(x, y, z))
gz(x, y, z) = '[z] sum(scene(x, y, z))

-- walk every ray from the camera o toward the surface, 0.9 of the distance at a time
o = [0.15, 0.85, 4.15]
T[0] = 0.05 + 0.0 * dx
T[k: 0..200] = T[k-1] + 0.9 * scene(o[0] + T[k-1] * dx, o[1] + T[k-1] * dy, o[2] + T[k-1] * dz)
t = T[200]
px = o[0] + t * dx
py = o[1] + t * dy
pz = o[2] + t * dz
left = scene(px, py, pz)
hit = (left < 0.001) * (t < 14.0) * 1.0

ux = gx(px, py, pz)
uy = gy(px, py, pz)
uz = gz(px, py, pz)
un = sqrt(ux^2 + uy^2 + uz^2 + 1e-12)
nx = ux / un
ny = uy / un
nz = uz / un

-- how much of the key light arrives: the narrowest gap on the way to it
unit(v) = v / sqrt(v . v)
l1 = unit([-2.2, 3.0, 2.4])
l2 = unit([2.6, 1.2, -1.5])
toward(s) = scene(px + 0.012 * nx + s * l1[0], py + 0.012 * ny + s * l1[1], pz + 0.012 * nz + s * l1[2])
S[0] = 0.04 + 0.0 * dx
S[k: 0..48] = S[k-1] + clamp(toward(S[k-1]), 0.02, 0.35)
R[0] = 1.0 + 0.0 * dx
R[k: 0..48] = min(R[k-1], 11.0 * toward(S[k-1]) / S[k-1])
shadow = clamp(R[48], 0.0, 1.0)

-- corners are darker: how far short of open space five steps along the normal fall
probe(h) = h - scene(px + h * nx, py + h * ny, pz + h * nz)
ao = clamp(1.0 - 2.2 * (probe(0.11) + 0.65 * probe(0.20) + 0.65^2 * probe(0.29) + 0.65^3 * probe(0.38) + 0.65^4 * probe(0.47)), 0.0, 1.0)

-- key light, fill light, highlight, rim, haze
onfloor = (py - floor_y < 0.003) * 1.0
mix(a, b, s) = a * (1.0 - s) + b * s
facing(v) = max(nx * v[0] + ny * v[1] + nz * v[2], 0.0)
hx = l1[0] - dx
hy = l1[1] - dy
hz = l1[2] - dz
half = max(nx * hx + ny * hy + nz * hz, 0.0) / sqrt(hx^2 + hy^2 + hz^2)
spec = mix(0.55 * half^48, 0.06 * half^16, onfloor) * shadow
rim = 0.35 * (1.0 - max(-(nx * dx + ny * dy + nz * dz), 0.0))^3.5 * (1.0 - onfloor)
tile = 0.5 + 0.5 * sin(pi * px) * sin(pi * pz)
up = clamp(0.5 + 0.5 * dy, 0.0, 1.0)
haze = 1.0 - exp(-0.008 * t^2)
channel(copper, ground, edge, low, high) = mix(sky, mix(lit, sky, haze), hit)
  where sky = mix(low, high, up)
        paint = mix(copper, ground + 0.025 * tile, onfloor)
        lit = paint * (1.15 * facing(l1) * shadow + (0.30 * facing(l2) + 0.14) * ao) + spec + edge * rim
tone(c) = clamp(c / (1.0 + c), 0.0, 1.0)^(1.0 / 2.2)
red   = tone(channel(0.74, 0.10, 0.38, 0.07, 0.14))
green = tone(channel(0.45, 0.11, 0.46, 0.09, 0.18))
blue  = tone(channel(0.24, 0.13, 0.62, 0.14, 0.27))
```

</details>

### [schwarz](files/schwarz/README.md)

*default chose `schwarz` as a line* — [the pictures](files/schwarz/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin schwarz: objective 3.5216 via lbfgs(200), converged*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/schwarz/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schwarz/schwarz.png" width="440" alt="schwarz, drawn by its sel example"></a> | <a href="files/schwarz/README.md"><img src="files/schwarz/view-0.png" width="440" alt="schwarz, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
lev(a, x, y, z) = s3(1,0,0) + a[0] s3(1,1,1) + a[1] s3(2,1,0) + a[2] s3(3,0,0) + a[3] s3(2,2,1) + a[4] s3(3,1,1) where s3(h, k, l) = (c(h,x) c(k,y) c(l,z) + c(k,x) c(l,y) c(h,z) + c(l,x) c(h,y) c(k,z) + c(h,x) c(l,y) c(k,z) + c(k,x) c(h,y) c(l,z) + c(l,x) c(k,y) c(h,z)) / 2
a0 = [0.0, 0.0, 0.0, 0.0, 0.0]
schwarz
:panel from a small start: Schwarz P ; ; ; bare, equal, zoom=1.2
:add zero lev(a, x, y, z) ; x=0..2*pi, y=0..2*pi, z=0..2*pi ; cmap=Blues_r
a0 = [0.5, -0.3, 0.2, 0.1, -0.1]
schwarz
:panel from this one: Neovius ; ; ; bare, equal, zoom=1.2
:add zero lev(a, x, y, z) ; x=0..2*pi, y=0..2*pi, z=0..2*pi ; cmap=Blues_r
:figure
```

</details>

```math
\min_{a\in\mathbb{R}^5}\ \mathrm{area}\{\,F_P(a) = 0\,\}\qquad\text{(marching-tetrahedra area of the level set)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Marching tetrahedra with no lookup table, inside an argmin.
-- Each grid cube splits into 6 tetrahedra, one per ordering of the axes; a
-- tetrahedron's corners are 000, then one step along each axis in turn. The
-- field is linear inside, so the area of its zero surface is a quadratic
-- B-spline of the sorted corner values -- a direct formula, differentiable,
-- no 256-entry table. The shape itself is the unknown: minimise the area of
-- the extracted surface over a field with cubic symmetry and triply periodic
-- minimal surfaces come out.
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{a\in\mathbb{R}^5}\ \mathrm{area}\{\,F_P(a) = 0\,\}\qquad\text{(marching-tetrahedra area of the level set)}

n  = 32
a0 = [0.5, -0.3, 0.2, 0.1, -0.1]     -- this start finds Neovius; small values find Schwarz P

x[i: 0..n-1] = 2 * pi * (i + 0.37) / n
at(F, a, b, c)[i: 0..n-1, j: 0..n-1, k: 0..n-1] = F[mod(i + a, n), mod(j + b, n), mod(k + c, n)]

cut(p, q, r, s) = 3 * select(p * s >= 0, 0, mid)            -- sorted p <= q <= r <= s
  where d(a, b) = select(b > a, b - a, 1)
        mid = select(q > 0, p^2 / (d(p, q) * d(p, r) * d(p, s)),
              select(r < 0, s^2 / (d(p, s) * d(q, s) * d(r, s)),
              (-p * r / (d(p, r) * d(q, r)) - s * q / (d(q, s) * d(q, r))) / d(p, s)))

tets(a, b, c, e) = sum(cut(lo1, m1, m2, hi1) * sqrt((b - a)^2 + (c - b)^2 + (e - c)^2))
  where l1 = min(a, b), h1 = max(a, b), l2 = min(c, e), h2 = max(c, e)
        lo1 = min(l1, l2), hi1 = max(h1, h2)
        s1 = max(l1, l2), s2 = min(h1, h2)
        m1 = min(s1, s2), m2 = max(s1, s2)

-- area of {F = 0} in the unit cell
area(F) = (tets(F, X, XY, Z3) + tets(F, X, XZ, Z3) + tets(F, Y, XY, Z3)
         + tets(F, Y, YZ, Z3) + tets(F, Z, XZ, Z3) + tets(F, Z, YZ, Z3)) / (6 * n^2)
  where X = at(F, 1, 0, 0), Y = at(F, 0, 1, 0), Z = at(F, 0, 0, 1)
        XY = at(F, 1, 1, 0), XZ = at(F, 1, 0, 1), YZ = at(F, 0, 1, 1), Z3 = at(F, 1, 1, 1)

-- a field with cubic symmetry; its coefficients are the unknown
c(m, t) = cos(m * t)
sym(h, k, l)[i: 0..n-1, j: 0..n-1, q: 0..n-1] = (c(h,x[i]) c(k,x[j]) c(l,x[q]) + c(k,x[i]) c(l,x[j]) c(h,x[q]) + c(l,x[i]) c(h,x[j]) c(k,x[q])
   + c(h,x[i]) c(l,x[j]) c(k,x[q]) + c(k,x[i]) c(h,x[j]) c(l,x[q]) + c(l,x[i]) c(k,x[j]) c(h,x[q])) / 2
FP(a) = sym(1,0,0) + a[0] * sym(1,1,1) + a[1] * sym(2,1,0) + a[2] * sym(3,0,0) + a[3] * sym(2,2,1) + a[4] * sym(3,1,1)
schwarz = @[a: [5]] area(FP(a))
schwarz via lbfgs(200) start a: a0
```

</details>

### [dualcontour](files/dualcontour/README.md)

*default chose `surface` as a none* — [the pictures](files/dualcontour/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin surface: objective 14.0737 via lbfgs(300), converged*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/dualcontour/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/dualcontour/dualcontour.png" width="440" alt="dualcontour, drawn by its sel example"></a> | <a href="files/dualcontour/README.md"><img src="files/dualcontour/view-0.png" width="440" alt="dualcontour, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
surface
at[i: 0..n-1, j: 0..n-1, k: 0..n-1, d: 0..2] = select(d = 0, lo[i], select(d = 1, lo[j], lo[k])) + h (v[i,j,k,d] + 0.5)
used[i: 0..n-1, j: 0..n-1, k: 0..n-1] = +[e: 0..11] hit[i,j,k,e]
:panel cube minus ball: one solved vertex in each cell the surface crosses ; ; ; equal
:add points at where used ; size=7
:figure
```

</details>

```math
\min_{v}\ \sum_{\text{cells}}\sum_{e\,\in\,\text{hit edges}}\big(\nabla f(p_e)\cdot(v_c - p_e)\big)^2 + 10^{-3}\lVert v\rVert^2
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- An isosurface as an argmin (dual contouring). Every grid cell chooses one
-- vertex: the point that best lies on all the tangent planes where the
-- surface crosses the cell's edges. Cells with no crossing stay at their
-- centre. No 256-entry lookup table anywhere.
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{v}\ \sum_{\text{cells}}\sum_{e\,\in\,\text{hit edges}}\big(\nabla f(p_e)\cdot(v_c - p_e)\big)^2 + 10^{-3}\lVert v\rVert^2

f(x, y, z) = max(max(max(abs(x), abs(y)), abs(z)) - 0.8, 0.95 - sqrt(x^2 + y^2 + z^2 + 1e-12))     -- cube minus ball
n = 22
L = 1.13
ax[i: 0..n] = L * (2 * i / n - 1)
F[i: 0..n, j: 0..n, k: 0..n] = f(ax[i], ax[j], ax[k])
h = 2 * L / n
lo[i: 0..n-1] = L * (2 * i / n - 1)
fx(x, y, z) = '[x] f(x, y, z)
fy(x, y, z) = '[y] f(x, y, z)
fz(x, y, z) = '[z] f(x, y, z)
g(p) = [fx(p[0], p[1], p[2]), fy(p[0], p[1], p[2]), fz(p[0], p[1], p[2])]
-- the 12 edges of a cell: start corner S[e], direction E[e]
S = [[0,0,0],[0,1,0],[0,0,1],[0,1,1],[0,0,0],[1,0,0],[0,0,1],[1,0,1],[0,0,0],[1,0,0],[0,1,0],[1,1,0]]
E3 = [[1,0,0],[1,0,0],[1,0,0],[1,0,0],[0,1,0],[0,1,0],[0,1,0],[0,1,0],[0,0,1],[0,0,1],[0,0,1],[0,0,1]]
a[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11] = F[i + S[e,0], j + S[e,1], k + S[e,2]]
b[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11] = F[i + S[e,0] + E3[e,0], j + S[e,1] + E3[e,1], k + S[e,2] + E3[e,2]]
hit = (a * b < 0) * 1.0
t = hit * a / select(hit > 0, a - b, 1)
-- crossing points in cell units, relative to the cell centre
P[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11, d: 0..2] = S[e,d] + t[i,j,k,e] * E3[e,d] - 0.5
W[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11] = g([lo[i] + h * (P[i,j,k,e,0] + 0.5), lo[j] + h * (P[i,j,k,e,1] + 0.5), lo[k] + h * (P[i,j,k,e,2] + 0.5)])
q[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11] = +[d: 0..2] W[i,j,k,e,d] * P[i,j,k,e,d]
surface = @[v: [n, n, n, 3]] sum(hit * (r - q)^2) + 0.001 * sum(v^2)
  where r[i: 0..n-1, j: 0..n-1, k: 0..n-1, e: 0..11] = +[d: 0..2] W[i,j,k,e,d] * v[i,j,k,d]
surface via lbfgs(300)
```

</details>

### [transport](files/transport/README.md)

*default chose `plan` as a line* — [the pictures](files/transport/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmax plan: objective 0.128304 via lbfgs, converged*

| sel, by hand | sellab, 13 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/transport/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/transport/transport.png" width="440" alt="transport, drawn by its sel example"></a> | <a href="files/transport/README.md"><img src="files/transport/view-0.png" width="440" alt="transport, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
plan
to[i: 0..n-1, d: 0..1] = (+[j: 0..m-1] P[i, j] Y[j, d]) / (+[j: 0..m-1] P[i, j])
:panel t = 0 ; ; ; bare, equal
:add points X colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.25 ; ; ; bare, equal
:add points 0.75 X + 0.25 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.5 ; ; ; bare, equal
:add points 0.5 X + 0.5 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel 0.75 ; ; ; bare, equal
:add points 0.25 X + 0.75 to colored X[:, 0] ; size=6, cmap=coolwarm
:panel t = 1 ; ; ; bare, equal
:add points to colored X[:, 0] ; size=6, cmap=coolwarm
:figure
```

</details>

```math
\max_{f,\,g}\ f^{ \top}a+g^{ \top}b-\epsilon\sum_{i,j}a_i\,b_j\,e^{(f_i+g_j-c_{ij})/\epsilon},\qquad c_{ij}=\|X_i-Y_j\|^2\quad\text{(entropic optimal transport, dual)}
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use transport
-- Entropic optimal transport, stated as the concave problem it is.
--
-- Two clouds of points with weights a and b (here: the glyphs "@" and
-- "lambda", the language's own argmin and lambda, n and m points from
-- run.py). The entropic plan is found through its dual: choose potentials
-- f and g to maximise
--
--     f . a + g . b - eps sum_ij a_i b_j exp((f_i + g_j - c_ij) / eps),
--
-- an unconstrained smooth concave problem over n + m numbers -- so L-BFGS
-- applies directly, where the primal (a distribution over n x m) would
-- need its simplex constraints. The plan P recovers from the solved duals,
-- and its row and column sums ARE the dual's gradient, so "gradient norm
-- 1e-9" in the witness literally means "the marginals match a and b".

-- math: \max_{f,\,g}\ f^{ \top}a+g^{ \top}b-\epsilon\sum_{i,j}a_i\,b_j\,e^{(f_i+g_j-c_{ij})/\epsilon},\qquad c_{ij}=\|X_i-Y_j\|^2\quad\text{(entropic optimal transport, dual)}

cost[i, j] = ||X[i] - Y[j]||^2

plan = @+[f: [n], g: [m]] f . a + g . b
         - eps (+[i] +[j] a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps))
plan via lbfgs

P[i, j] = a[i] b[j] exp((f[i] + g[j] - cost[i, j]) / eps)
ot      = +[i] +[j] P[i, j] cost[i, j]        -- the transport cost itself
```

</details>

### [elastica](files/elastica/README.md)

*default chose `elastica` as a line* — [the pictures](files/elastica/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin elastica: objective 10.4616 via newton, converged, violation 5.6e-17*

| sel, by hand | sellab, 17 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/elastica/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/elastica/elastica.png" width="440" alt="elastica, drawn by its sel example"></a> | <a href="files/elastica/README.md"><img src="files/elastica/view-0.png" width="440" alt="elastica, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
rod(s) = [int[q: 0..1] s cos(th(s q)), int[q: 0..1] s sin(th(s q)) * sign(th(0.0))]
:panel the rod, bending as the load grows ; x ; y ; equal
:add path rod(s) ; s=0..1, n=121 ; as load 10.5
lam = 13.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 13
lam = 16.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 16
lam = 20.0
elastica
:add path rod(s) ; s=0..1, n=121 ; as load 20
:panel how far it bends ; load ; steepest angle (degrees)
lam = 10.5
elastica
:add follow elastica lam=10.5..20 (10) plot abs(th(0.0)) * 180 / pi
:figure
```

</details>

```math
\min_{\theta}\ \int_0^1\Big(\tfrac12\,\theta'(s)^2 + \lambda\cos\theta(s)\Big)\,ds\qquad \text{s.t.}\ \int_0^1 \sin\theta(s)\,ds = 0
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Euler's elastica: a thin rod of unit length, compressed end to end by a
-- load lam. th(s) is the rod's angle; the energy is bending plus the work
-- of the load, and the constraint pins the two ends to one height.
--
-- The straight rod th = 0 satisfies the constraint and the first-order
-- conditions at EVERY load, but above the critical load lam_c = pi^2 it is
-- a constrained saddle: the rod buckles. The solver's tangent-space
-- curvature check sees that from a cold start and walks down to the
-- buckled branch -- no seed needed. Below pi^2 the straight rod really is
-- the minimum, and it stays.

-- math: \min_{\theta}\ \int_0^1\Big(\tfrac12\,\theta'(s)^2 + \lambda\cos\theta(s)\Big)\,ds\qquad \text{s.t.}\ \int_0^1 \sin\theta(s)\,ds = 0

lam = 10.5

elastica = @[th: R -> R]
  int[s: 0.0..1.0] (0.5 * thp(s)^2 + lam * cos(th(s)))
  st int[s: 0.0..1.0] sin(th(s)) = 0.0
  where thp(s) = '[s] th(s)

elastica via newton disc th: cheb(20) quad 48
```

</details>

### [catenoid](files/catenoid/README.md)

*default chose `catenoid` as a line* — [the pictures](files/catenoid/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin catenoid: objective 5.9918 via lbfgs(600) >> newton, converged*

| sel, by hand | sellab, 17 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/catenoid/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/catenoid/catenoid.png" width="440" alt="catenoid, drawn by its sel example"></a> | <a href="files/catenoid/README.md"><img src="files/catenoid/view-0.png" width="440" alt="catenoid, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the film necks as the rings part ; r ; z ; equal
H = 0.6
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#2a6f97, as H = 0.6
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#2a6f97
H = 1.0
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#d1603d, as H = 1
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#d1603d
H = 1.25
catenoid
:add path [r(t), H t / 2] ; t=-1..1 ; color=#2a9d8f, as H = 1.25
:add path [0 - r(t), H t / 2] ; t=-1..1 ; color=#2a9d8f
H = 0.5
:panel area, up to the last separation that holds a film ; ring separation H ; area
:add follow catenoid H=0.5..1.3 (9)
:figure
```

</details>

```math
\min_{v}\ \int_{-1}^{1} 2\pi\,r\,\sqrt{(H/2)^2 + r'^2}\,dt,\qquad r = e^{-\mathrm{softplus}(v)\,(1-t^2)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The soap film between two parallel unit rings a distance H apart: the
-- surface of revolution of least area. r(t) is the radius profile over
-- t in [-1, 1] (so z = t H/2), written as exp(-softplus(v) (1 - t^2)):
-- strictly positive everywhere, and exactly 1 on both rings, whatever v
-- does -- the boundary conditions cost nothing.
--
-- Below the existence limit H_c ~ 1.3255 the minimum is the catenoid,
-- r = c cosh(z / c), and the area matches the closed form. A cold start
-- converges up to about H = 1.30; the last sliver before H_c needs
-- continuation, each solve seeded from the one before, which is how
-- run.py's sweep reaches 1.31 (review F70). Past H_c no smooth film
-- exists: the true optimum is the Goldschmidt two-disk
-- solution, the optimizer squeezes boundary layers between the
-- quadrature nodes, and the witness says so -- not converged, with the
-- under-resolved-integral note naming the quadrature.

-- math: \min_{v}\ \int_{-1}^{1} 2\pi\,r\,\sqrt{(H/2)^2 + r'^2}\,dt,\qquad r = e^{-\mathrm{softplus}(v)\,(1-t^2)}

H = 1.0

catenoid = @[v: R -> R]
  int[t: -1.0..1.0] (2.0 * pi * r(t) * sqrt((H / 2.0)^2 + rp(t)^2))
  where r(t)  = exp(-log(1.0 + exp(v(t))) * (1.0 - t^2))
        rp(t) = '[t] r(t)

catenoid via lbfgs(600) >> newton disc v: cheb(28) quad 64
```

</details>

### [heavyfilm](files/heavyfilm/README.md)

*default chose `film` as a surface* — [the pictures](files/heavyfilm/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin film: objective 0.956182 via newton, converged*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/heavyfilm/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/heavyfilm/heavyfilm.png" width="440" alt="heavyfilm, drawn by its sel example"></a> | <a href="files/heavyfilm/README.md"><img src="files/heavyfilm/view-0.png" width="440" alt="heavyfilm, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel k = 1.9, near the heaviest film ; ; ; view=22/-60
k = 1.9
film
:add surface u(x, y) ; x=0..1, y=0..1
k = 0.0
:panel the sag, as the film gets heavier ; load k ; sag at the centre
:add follow film k=0..1.95 (14) plot 0 - v(0.5, 0.5) / 16
:figure
```

</details>

```math
\min_{v}\ \int_0^1\int_0^1 (1 + k\,u)\,\sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A soap film heavy enough to sag, hung in a flat square frame. Surface
-- tension pulls it toward least area and gravity pulls it down. A patch at
-- height u costs its area times (1 + k u): one part tension, k parts weight.
--
-- k is the load, (density * g * thickness * frame side) / (2 * tension).
-- At k = 0 this is soapfilm.sel with a flat wire. Past k = 1.992 the film
-- cannot hold itself up: no minimum is left, and the solve is NOT converged.
--
-- The film hangs at a local minimum. Far enough below the frame the cost of
-- more area turns negative, so nothing is lowest overall at any k > 0.

-- math: \min_{v}\ \int_0^1\int_0^1 (1 + k\,u)\,\sqrt{1 + u_x^2 + u_y^2}\;dx\,dy,\qquad u = g + x(1-x)\,y(1-y)\,v(x,y)

k = 1.5
g(x, y) = 0                              -- the frame: flat and level

film = @[v: (R, R) -> R] int[x: 0..1, y: 0..1] (1 + k u(x, y)) sqrt(1 + dx(u)(x, y)^2 + dy(u)(x, y)^2)
  where u(x, y) = g(x, y) + x (1 - x) y (1 - y) v(x, y)
film via newton disc v: cheb(12, 12)
```

</details>

### [arbitrage](files/arbitrage/README.md)

*default chose `trade` as a heatmap* — [the pictures](files/arbitrage/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*max trade: objective 0.00399736 via lbfgs, converged*

| sel, by hand | sellab, 9 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/arbitrage/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/arbitrage/arbitrage.png" width="440" alt="arbitrage, drawn by its sel example"></a> | <a href="files/arbitrage/README.md"><img src="files/arbitrage/view-0.png" width="440" alt="arbitrage, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
trade
at[i: 0..3, d: 0..1] = [[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]][i, d]
leg[e: 0..15, s: 0..1, d: 0..1] = at[floor(e / 4), d] + s * x[floor(e / 4), mod(e, 4)] * (at[mod(e, 4), d] - at[floor(e / 4), d])
:panel the trades that pay ; left: USD over JPY ; right: EUR over GBP ; equal
:add path leg ; color=#c1121f, width=3
:add points at ; size=500, color=#2a6f97
:panel dollars moved from one currency to another ; to: USD, EUR, GBP, JPY ; from
:add image x ; origin=upper, bar
:figure
```

</details>

```math
\max_{0\le x\le 1}\ \sum_{ij}(G_{ij}-1)\,x_{ij}\ \ \text{s.t.}\ \ \sum_i G_{ij}x_{ij}\ge\sum_i x_{ji}\qquad=\qquad\min_{p\ge 1}\ \sum_{ij}\big(G_{ij}\,p_j-p_i\big)_+
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Is there free money in a table of currency quotes? Two selections, one
-- question. `trade` looks for the best round trip. `fair` looks for prices
-- that explain every quote. No trade can earn more than `fair` leaves
-- unexplained, so when the two objectives meet, each proves the other.
--
-- Q[i, j] is how much j one unit of i buys, costs included. The quotes are
-- invented; EUR -> GBP is 0.5% too generous.

-- math: \max_{0\le x\le 1}\ \sum_{ij}(G_{ij}-1)\,x_{ij}\ \ \text{s.t.}\ \ \sum_i G_{ij}x_{ij}\ge\sum_i x_{ji}\qquad=\qquad\min_{p\ge 1}\ \sum_{ij}\big(G_{ij}\,p_j-p_i\big)_+

--    USD         EUR         GBP        JPY
Q = [[1.0,        0.908909,   0.787165,  149.194],     -- one USD buys
     [1.09978,    1.0,        0.870037,  164.081],     -- one EUR buys
     [1.26962,    1.14823,    1.0,       189.42],      -- one GBP buys
     [0.00669732, 0.00608725, 0.0052719, 1.0]]         -- one JPY buys

worth = [1, 1.10, 1.27, 0.0067]          -- rough dollar values, for units only
G[i, j] = (1 - (i = j)) Q[i, j] worth[j] / worth[i]     -- value kept per dollar traded

-- x[i, j]: dollars of i sold for j, at most one per pair. Nothing goes short.
o = [1, 1, 1, 1]
trade = ^[x: [4, 4]] +[i, j] (G[i, j] - 1) x[i, j]
  st o (G * x) - x o >= 0, x >= 0, x <= 1
trade via lbfgs

-- p[i] corrects worth[i]; s[i, j] is what quote (i, j) still gives away.
fair = @[p: [4], s: [4, 4]] +[i, j] s[i, j]
  st s >= gap, s >= 0, p >= 1
  where gap[i, j] = G[i, j] p[j] - p[i]
fair via lbfgs
```

</details>

### [allencahn](files/allencahn/README.md)

*default chose `ac` as a surface* — [the pictures](files/allencahn/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin ac: objective 0.495376 via lbfgs(500) >> newton, converged*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/allencahn/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/allencahn/allencahn.png" width="440" alt="allencahn, drawn by its sel example"></a> | <a href="files/allencahn/README.md"><img src="files/allencahn/view-0.png" width="440" alt="allencahn, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
ac
:panel the bridge between two walls ; x ; y
:add image u(x, y) ; x=-1..1, y=-1..1 ; bar
:add lines u(x, y) ; x=-1..1, y=-1..1 ; levels=3
:panel across the wall ; y ; u(0, y)
:add curve u(0.0, y) ; y=-1..1 ; as solved
:add curve tanh((y + 0.8) / (eps sqrt(2))) ; y=-1..0 ; dashed, as one flat wall
:figure
```

</details>

```math
\min_{v}\ \int_{-1}^{1}\int_{-1}^{1}\Big(\tfrac{\varepsilon^2}{2}|\nabla u|^2 + \tfrac14\,(u^2-1)^2\Big)\,dx\,dy,\qquad u = (x^2{-}y^2) + (1{-}x^2)(1{-}y^2)\,v
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Allen-Cahn on the square, twice.
--
-- 'ac' is frustrated: the boundary term x^2 - y^2 forces the +1 phase on
-- the left and right edges and the -1 phase on the top and bottom, so the
-- two phases must meet somewhere inside. The minimum is a bridge -- one
-- phase connects its two edges through the centre, the other is cut in
-- two -- and there are two of them, images of each other under a quarter
-- turn. A cold start lands on one, with a positive-definite Hessian.
--
-- 'well' is the bare double well. The uniform state u = 0 is a perfect
-- stationary point and a perfect saddle: from a cold start the solver
-- says so and refuses (the witness suggests seeds); with seeds it drops
-- into a pure phase at essentially zero energy.

-- math: \min_{v}\ \int_{-1}^{1}\int_{-1}^{1}\Big(\tfrac{\varepsilon^2}{2}|\nabla u|^2 + \tfrac14\,(u^2-1)^2\Big)\,dx\,dy,\qquad u = (x^2{-}y^2) + (1{-}x^2)(1{-}y^2)\,v

eps = 0.14

ac = @[v: (R, R) -> R]
  int[x: -1..1, y: -1..1] (
    0.5 * eps^2 * (dx(u)(x, y)^2 + dy(u)(x, y)^2)
    + 0.25 * (u(x, y)^2 - 1.0)^2
  )
  where u(x, y) = (x^2 - y^2) + (1.0 - x^2) * (1.0 - y^2) * v(x, y)

ac via lbfgs(500) >> newton disc v: cheb(18, 18) quad 28

well = @[u: (R, R) -> R]
  int[x: -1..1, y: -1..1] (
    0.5 * eps^2 * (dx(u)(x, y)^2 + dy(u)(x, y)^2)
    + 0.25 * (u(x, y)^2 - 1.0)^2
  )

well via lbfgs(400) seeds 3 disc u: cheb(16, 16) quad 24
```

</details>

### [routes](files/routes/README.md)

*default chose `north` as a line* — [the pictures](files/routes/README.md) (default, 4 artifact renders, and the handcrafted figure)  
*argmin north: objective 0.572109 via lbfgs(400) >> newton, converged*

| sel, by hand | sellab, 12 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/routes/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/routes/routes.png" width="440" alt="routes, drawn by its sel example"></a> | <a href="files/routes/README.md"><img src="files/routes/view-0.png" width="440" alt="routes, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:panel four starts, three stable routes ; x ; y ; xlim=0..1, ylim=-0.6..0.6
:add image V(x, q) ; x=0..1, q=-0.6..0.6 ; cmap=inferno, aspect=auto
north
:add path [x, y(x)] ; x=0..1 ; color=#4fd0e8, as north
south
:add path [x, y(x)] ; x=0..1 ; color=#ffcf4d, as south
weave_sns
:add path [x, y(x)] ; x=0..1 ; color=#45d66a, as weave S-N-S
weave_nsn
:add path [x, y(x)] ; x=0..1 ; color=#ff7eb0, dashed, as N-S-N, slid out of its class
:figure
```

</details>

```math
\min_{h}\ \int_0^1\big(w_\ell + V(x, y(x))\big)\sqrt{1 + y'(x)^2}\,dx,\qquad y = (\text{seed}(x) + h(x))\,x(1-x)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Four ways around three hills. A path y(x) from (0,0) to (1,0) pays its
-- length, weighted by a terrain of three Gaussian hills. The functional
-- is the same in all four selections; what differs is the base path the
-- unknown bends: over all three hills, under all three, or weaving
-- between them. Each base path is a homotopy class's representative and
-- the cold start flows from it. In this basis three classes hold and give three
-- distinct local minima; the fourth (north-south-north) is not -- smooth
-- descent slides out of it in the cheb(28) basis -- the piecewise-linear
-- reference holds the class -- and run.py measures both instead of hiding them.

-- math: \min_{h}\ \int_0^1\big(w_\ell + V(x, y(x))\big)\sqrt{1 + y'(x)^2}\,dx,\qquad y = (\text{seed}(x) + h(x))\,x(1-x)

wl = 0.35

V(x, y) = 2.6 * exp(-((x - 0.28)^2 + (y - 0.08)^2) / 0.018)
        + 2.8 * exp(-((x - 0.56)^2 + (y + 0.10)^2) / 0.020)
        + 2.3 * exp(-((x - 0.80)^2 + (y - 0.04)^2) / 0.016)

north = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (2.2 + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
north via lbfgs(400) >> newton disc h: cheb(28) quad 240

south = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (0.0 - 2.0 + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
south via lbfgs(400) >> newton disc h: cheb(28) quad 240

weave_nsn = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (2.6 * sin(3.0 * pi * x) + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
weave_nsn via lbfgs(400) >> newton disc h: cheb(28) quad 240

weave_sns = @[h: R -> R]
  int[x: 0.0..1.0] ((wl + V(x, y(x))) * sqrt(1.0 + yp(x)^2))
  where y(x)  = (0.0 - 2.4 * sin(3.0 * pi * x) + h(x)) * x * (1.0 - x)
        yp(x) = '[x] y(x)
weave_sns via lbfgs(400) >> newton disc h: cheb(28) quad 240
```

</details>

### [geodesic](files/geodesic/README.md)

*default chose `geo` as a paths* — [the pictures](files/geodesic/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin geo: objective 1.99998 via lbfgs, converged, violation 2.0e-09*

| sel, by hand | sellab, 9 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/geodesic/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/geodesic/geodesic.png" width="440" alt="geodesic, drawn by its sel example"></a> | <a href="files/geodesic/README.md"><img src="files/geodesic/view-0.png" width="440" alt="geodesic, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
over[k: 0..K-1, t: 0..T, c: 0..2] = select(c = 0, p[k,t,0], select(c = 1, p[k,t,1], 0.02 + h(p[k,t,0], p[k,t,1])))
:panel straight lines on a curved hill ; ; ; bare, equal, view=48/-75, zoom=1.35
:add surface h(x, y) ; x=-1.6..1.6, y=-1.1..1.1 ; cmap=inferno
:add path over ; color=white, width=0.9
:panel the same rays from above ; x ; y
:add image h(x, y) ; x=-1.6..1.6, y=-1.1..1.1 ; cmap=inferno
:add path p ; color=white, width=0.9
:figure
```

</details>

```math
\min_{p}\ \sum_{k,t}v_{k,t}^{ \top}\,g(\bar p_{k,t})\,v_{k,t},\qquad v_{k,t}=p_{k,t+1}-p_{k,t},\quad g=I+\nabla h\,\nabla h^{ \top}\ \ \text{(the metric of the surface }z=h(x,y)\text{)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Geodesics through a metric tensor.
--
-- A fan of K paths, each pinned at both ends, all minimising the energy
--
--     E = sum_t  g_ab(midpoint) v^a v^b
--
-- in ONE selection. The metric is the one the surface z = h(x, y) induces
-- on the plane, g_ab = delta_ab + h_a h_b: walking uphill costs extra
-- length, so straight lines bend around the bump -- gravitational lensing
-- as an index expression. run.py checks every curve of the fan against
-- scipy's solve_bvp on the geodesic ODE, with the closed-form Christoffel
-- symbols of a graph metric.

-- the fan's geometry lives in the program: a 24-geodesic fan across a
-- Gaussian bump, endpoints on two vertical lines; run.py pins the same
-- math: \min_{p}\ \sum_{k,t}v_{k,t}^{ \top}\,g(\bar p_{k,t})\,v_{k,t},\qquad v_{k,t}=p_{k,t+1}-p_{k,t},\quad g=I+\nabla h\,\nabla h^{ \top}\ \ \text{(the metric of the surface }z=h(x,y)\text{)}

K   = 24
T   = 128
T1  = T + 1
amp = 0.55
s   = 0.45
ys[k: 0..K-1] = -1.05 + 2.1 * k / (K - 1)
Pa[k: 0..K-1, a: 0..1] = select(a < 0.5, 0 - 1.6, ys[k])
Pb[k: 0..K-1, a: 0..1] = select(a < 0.5, 1.6, ys[k])
p0[k: 0..K-1, t: 0..T, a: 0..1] = Pa[k, a] + (Pb[k, a] - Pa[k, a]) * t / T

h(x, y) = amp exp(-(x^2 + y^2) / (2 s^2))
hx = dx(h)
hy = dy(h)

geo = @[p: [K, T1, 2]] +[k] +[t] +[a] +[b] g(mid[k, t])[a, b] v[k, t, a] v[k, t, b]
  st p[k, 0, a] = Pa[k, a], p[k, T, a] = Pb[k, a]
  where mid[k, t] = (p[k, t] + p[k, t+1]) / 2
        v[k, t] = p[k, t+1] - p[k, t]
        g(u) = [[1 + hx(u[0], u[1])^2, hx(u[0], u[1]) hy(u[0], u[1])],
                [hx(u[0], u[1]) hy(u[0], u[1]), 1 + hy(u[0], u[1])^2]]
geo via lbfgs start p: p0
```

</details>

### [paths](files/paths/README.md)

*default chose `field` as a heatmap* — [the pictures](files/paths/README.md) (default, 4 artifact renders, and the handcrafted figure)  
*argmax field: objective 62.0357 via lbfgs, converged, violation 2.6e-07*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/paths/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/paths/paths.png" width="440" alt="paths, drawn by its sel example"></a> | <a href="files/paths/README.md"><img src="files/paths/view-0.png" width="440" alt="paths, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the cost of each cell ; ; ; bare
:add image c ; origin=upper, cmap=magma_r, range=0..6
:panel the cost to the goal, from the argmax ; ; ; bare
:add image u * M ; origin=upper
:add lines u * M ; levels=14, color=white
:figure
```

</details>

```math
V_k=\min\big(V_{k-1},\ c+\min_{\mathrm{nbrs}}V_{k-1}\big)\qquad\qquad\max_{v}\ \bar v\quad\text{s.t.}\quad v_i-v_j\le c\ \ (j\sim i)
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use paths
-- Shortest paths as selections: the distance-to-goal field is one argmax,
-- and Dijkstra, A* and value iteration are fast ways of reaching it.
--
-- The problem: walk the 4-neighbour grid paying c[i, j] for every cell you
-- stand on except the goal. V[i, j] is the cheapest total from (i, j), so
-- V[goal] = 0 and V = c + min over neighbours of V.
--
-- Data: costs c [n, n], the goal (gi, gj), V0 (0 at the goal, big
-- elsewhere), iteration budget K.

-- Route 1: Bellman value iteration, a pure recurrence -- no selection.
-- Clamped indices make the border cell its own neighbour, which is harmless
-- under min; the scan reaches the exact fixed point and stays there.
-- math: V_k=\min\big(V_{k-1},\ c+\min_{\mathrm{nbrs}}V_{k-1}\big)\qquad\qquad\max_{v}\ \bar v\quad\text{s.t.}\quad v_i-v_j\le c\ \ (j\sim i)

near(W)[i: 0..n-1, j: 0..n-1] =
  min(min(W[max(i - 1, 0), j], W[min(i + 1, n - 1), j]),
      min(W[i, max(j - 1, 0)], W[i, min(j + 1, n - 1)]))
V[k: 0..K] = min(V[k-1], c + near(V[k-1]))
V[0] = V0
bell = V[K]

-- Route 2: the same field as one argmax. Raise every value as far as the
-- slack allows: u <= c + u[neighbour] in each direction. This is the
-- linear-programming dual of shortest path, and like a transport potential
-- the field is defined up to a constant -- the objective measures it
-- relative to the goal, and the optimum equals the Bellman fixed point.
up(W)[i: 0..n-1, j: 0..n-1] = W[max(i - 1, 0), j]
dn(W)[i: 0..n-1, j: 0..n-1] = W[min(i + 1, n - 1), j]
lf(W)[i: 0..n-1, j: 0..n-1] = W[i, max(j - 1, 0)]
rt(W)[i: 0..n-1, j: 0..n-1] = W[i, min(j + 1, n - 1)]
-- The potential is defined only up to a constant: the objective and every
-- slack row are invariant under u + const, and that exact null direction
-- lets the iterates drift to any magnitude with zero gradient. The mask M
-- (1 everywhere, 0 at the goal) removes the gauge freedom by construction:
-- the field the problem sees is v = u * M, whose goal entry IS zero, so
-- there is no equality for the multipliers to chase -- an augmented-
-- Lagrangian equality here settles at ~2e-6 on some platforms, just
-- outside tolerance. With the goal zeroed the feasible set is compact:
-- the slack rows chain every cell to it, so no cell can exceed the cost
-- of its path there.
field = @+[u: [n, n]] mean(v)
  st v - up(v) <= c, v - dn(v) <= c, v - lf(v) <= c, v - rt(v) <= c
  where v = u * M

-- The dual is piecewise linear: away from the optimum the objective has no
-- curvature for newton's quadratic model to see, and its first step from
-- the slack interior is unbounded. lbfgs is built for exactly this flat
-- geometry.
field via lbfgs
```

</details>

### [tsp](files/tsp/README.md)

*default chose `net` as a paths* — [the pictures](files/tsp/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin net: objective -1.35332 via lbfgs, converged*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/tsp/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tsp/tsp.png" width="440" alt="tsp, drawn by its sel example"></a> | <a href="files/tsp/README.md"><img src="files/tsp/view-0.png" width="440" alt="tsp, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
k = 0.2
net
:follow net k = 0.2 .. 0.004 (14 log)
:panel the ring, after its temperature falls ; ; ; equal
ring[j: 0..M, d: 0..1] = y[mod(j, M), d]
:add path ring ; color=#c1121f
:add points C ; size=26, color=black
:figure
```

</details>

```math
\min_{y}\ \beta\,\overline{\|y_{j+1}-y_j\|^2}-\alpha\,\overline{\mathrm{lse}_j\big(-\|C_i-y_j\|^2/2\kappa^2\big)}\qquad\text{(an elastic net pulled onto the cities)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The travelling salesman by elastic net (Durbin & Willshaw 1987): a
-- continuous relaxation of a combinatorial problem, annealed.
--
-- A closed ring of M points y is pulled two ways: each city attracts the
-- ring through a soft minimum over ring points (the logsumexp is the log
-- partition of the softmin distribution %[j] over ring points), and the
-- ring's own segments want to be short. At large k a city feels the whole
-- ring; as k anneals toward zero the soft minimum hardens into "the
-- nearest ring point", and the ring snaps onto a tour.
--
-- The relaxation is NOT exact, and no gradient witness can certify a
-- discrete tour; run.py measures it against brute force where brute force
-- is affordable, and against 2-opt where it is not.
--
-- Data: cities C [n, 2], ring start y0 [M, 2], temperature k, weights a, b.

-- a full 40-city instance lives in the program (hash-noise cities, a
-- small ring to start, one mid-anneal temperature), so the paste solves
-- one honest stage; run.py replaces k, C, n, M per stage and instance
-- math: \min_{y}\ \beta\,\overline{\|y_{j+1}-y_j\|^2}-\alpha\,\overline{\mathrm{lse}_j\big(-\|C_i-y_j\|^2/2\kappa^2\big)}\qquad\text{(an elastic net pulled onto the cities)}

n = 40
M = 100
k = 0.05
a = 1.0
b = 2.0
frac(s) = s - floor(s)
C[i: 0..n-1, j: 0..1] = frac(sin(12.9898 * i + 78.233 * j + 1.0) * 43758.5453)
cx = mean(C[:, 0])
cy = mean(C[:, 1])
y0[j: 0..M-1, d: 0..1] = select(d < 0.5, cx + 0.1 * cos(2 * pi * j / M),
                                cy + 0.1 * sin(2 * pi * j / M))

net = @[y: [M, 2]] b * mean(seg) - a * mean(att)
  where D[i: 0..n-1, j: 0..M-1] = (C[i, 0] - y[j, 0])^2 + (C[i, 1] - y[j, 1])^2
        att[i: 0..n-1] = logsumexp(-D[i, :] / (2 k^2))
        seg[j: 0..M-1] = (y[mod(j + 1, M), 0] - y[j, 0])^2 + (y[mod(j + 1, M), 1] - y[j, 1])^2
net via lbfgs start y: y0
```

</details>

### [curves](files/curves/README.md)

*default chose `time` as a line* — [the pictures](files/curves/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin time: objective 0.530884 via newton, converged*

| sel, by hand | sellab, 4 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/curves/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/curves/curves.png" width="440" alt="curves, drawn by its sel example"></a> | <a href="files/curves/README.md"><img src="files/curves/view-0.png" width="440" alt="curves, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the fastest slide, below its destination and back up ; x ; depth ; down, equal
:add path [x, y(x)] ; x=0..1 ; as solved
:add points [[0.0, y0], [1.0, depth]] ; size=60, color=black
:figure
```

</details>

```math
\min_{y}\ \int_0^1\sqrt{\frac{1+y'^2}{2\,g\,y}}\,dx\qquad\text{(the brachistochrone: fastest descent)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The curve of fastest descent. A bead is released at a lip and must
-- arrive one unit across, a chosen depth lower. The unknown is the
-- shape; the integral is the time. x (1 - x) pins both endpoints.
--
-- Data: depth, how far below the lip the destination lies.

-- math: \min_{y}\ \int_0^1\sqrt{\frac{1+y'^2}{2\,g\,y}}\,dx\qquad\text{(the brachistochrone: fastest descent)}

g     = 9.81
y0    = 0.02
depth = 0.3   -- run.py pins the same value

time = @[v: R -> R] int[x: 0..1] sqrt((1 + yp(x)^2) / (2 * g * y(x)))
  where y(x)  = y0 * (1 - x) + depth * x + x * (1 - x) * v(x)
        yp(x) = (depth - y0) + (1 - 2 * x) * v(x) + x * (1 - x) * v'(x)
time via newton disc v: cheb(12) quad 64
```

</details>

### [nosecone](files/nosecone/README.md)

*default chose `cone` as a line* — [the pictures](files/nosecone/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin cone: objective 0.239558 via lbfgs(800) >> newton, converged*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/nosecone/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nosecone/nosecone.png" width="440" alt="nosecone, drawn by its sel example"></a> | <a href="files/nosecone/README.md"><img src="files/nosecone/view-0.png" width="440" alt="nosecone, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:panel the body of least drag ; ; ; bare, equal, view=14/-60, zoom=1.2
:add surface [(r0 + (1 - r0) s) cos(a), (r0 + (1 - r0) s) sin(a), y(s)] ; s=0..1, a=0..2*pi ; cmap=cividis
:add surface [r0 s cos(a), r0 s sin(a), H] ; s=0..1, a=0..2*pi ; color=gold
:panel in section, against a sharp cone ; r ; height ; equal
:add path [r0 + (1 - r0) s, y(s)] ; s=0..1 ; color=#4fb3f0, as solved
:add path [0 - r0 - (1 - r0) s, y(s)] ; s=0..1 ; color=#4fb3f0
:add path [r0 (2 s - 1), H] ; s=0..1 ; color=#ffcf4d, as the flat tip, found by the solve
:add path [s, H (1 - abs(s))] ; s=-1..1 ; dashed, color=gray, as sharp cone
:figure
```

</details>

```math
\min_{y,\,r_0}\ r_0^2+\int_0^1\frac{2\,r(s)\,(1-r_0)}{1+\big(y'(s)/(1-r_0)\big)^2}\,ds,\qquad r(s)=r_0+(1-r_0)\,s\quad\text{(Newton's least-resistance nose)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Newton's minimal-resistance nose cone (1685). Contributed from a live
-- run (2026-12-17); the reformulation is ours. The contribution solved
-- for the whole profile y(r) as one function and fought the solution's
-- own shape: the optimum has a flat disk that meets the flank in a
-- sharp 45-degree shoulder, and a single global polynomial across that
-- kink needed regularizers and a monotonicity penalty, and still would
-- not certify. Here the shoulder radius r0 is a scalar unknown and the
-- flank y(s) lives on s in [0, 1] mapped to r in [r0, 1]: the kink is a
-- domain edge, not a feature the polynomial must bend around. The flat
-- disk's drag is r0^2 exactly; the flank integral is the rest.
--
--   D[y] = r0^2 + int 2 r / (1 + (dy/dr)^2) dr,   y(r0) = H, y(1) = 0
--
-- Nothing imposes Newton's famous conditions. The solve finds the flat
-- nose radius and the 45-degree shoulder slope on its own.

-- math: \min_{y,\,r_0}\ r_0^2+\int_0^1\frac{2\,r(s)\,(1-r_0)}{1+\big(y'(s)/(1-r_0)\big)^2}\,ds,\qquad r(s)=r_0+(1-r_0)\,s\quad\text{(Newton's least-resistance nose)}

H = 1.5                        -- height; run.py edits this to sweep

cone = @[q: R -> R, c: R]
  r0^2 + int[s: 0.0..1.0]
    2.0 * (r0 + (1.0 - r0) * s) * (1.0 - r0) / (1.0 + (yp(s) / (1.0 - r0))^2)
  where r0    = 0.5 * (1.0 + tanh(c))
        y(s)  = H * (1.0 - s) + s * (1.0 - s) * q(s)
        yp(s) = '[s] y(s)

cone via lbfgs(800) >> newton disc q: cheb(64) quad 200
```

</details>

### [swarm](files/swarm/README.md)

*default chose `traj` as a paths* — [the pictures](files/swarm/README.md) (default, 4 artifact renders, and the handcrafted figure)  
*argmin traj: objective 0.0887543 via lbfgs (default), converged, violation 2.9e-08*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/swarm/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/swarm/swarm.png" width="440" alt="swarm, drawn by its sel example"></a> | <a href="files/swarm/README.md"><img src="files/swarm/view-0.png" width="440" alt="swarm, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel 24 agents cross without touching ; ; ; equal
trail[i: 0..N-1, t: 0..T, d: 0..1] = p[t, i, d]
:add path trail ; width=1.1
:add points P1 ; size=22, color=black
gapx[t: 0..T] = min[i: 0..N-1, j: 0..N-1] select(i = j, 9, sqrt(+[d: 0..1] (p[t, i, d] - p[t, j, d])^2))
line[t: 0..T] = min[i: 0..N-1, j: 0..N-1] select(i = j, 9, sqrt(+[d: 0..1] ((P0[i, d] - P0[j, d]) (1 - t / T) + (P1[i, d] - P1[j, d]) t / T)^2))
:panel the closest pair, held at the limit ; step ; distance
:add curve gapx ; as solved
:add curve line ; dashed, color=gray, as straight lines, which collide
:figure
```

</details>

```math
\min_{p}\ \tfrac1N\sum_{t,i}\Big(\|p_{t+1,i}-p_{t,i}\|^2+\lambda\,\|p_{t+1,i}-2p_{t,i}+p_{t-1,i}\|^2\Big)\ \ \text{s.t.}\ \ p_0=P_0,\ p_T=P_1,\ \|p_{t,i}-p_{t,j}\|^2\ge d_{\min}^2
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use swarm
-- A swarm crossing itself: the shortest smooth trajectories for N agents
-- flying from a ring to the almost-opposite point of the ring, no two ever
-- closer than dmin.
--
-- The unknown is the whole flight plan p: every agent's position at every
-- time step. The objective is kinetic energy plus a little smoothness
-- (squared accelerations), per agent. The constraints say the story:
-- start here, end there, and keep apart -- the separation constraint has
-- three free indices (t, i, j), so it holds at every time for every pair:
-- (T+1) N^2 inequality constraints through the augmented Lagrangian.
--
-- Straight lines would all meet in the middle (the start run.py gives the
-- solver); the constraint turns the crossing into a vortex.

-- math: \min_{p}\ \tfrac1N\sum_{t,i}\Big(\|p_{t+1,i}-p_{t,i}\|^2+\lambda\,\|p_{t+1,i}-2p_{t,i}+p_{t-1,i}\|^2\Big)\ \ \text{s.t.}\ \ p_0=P_0,\ p_T=P_1,\ \|p_{t,i}-p_{t,j}\|^2\ge d_{\min}^2

traj = @[p: [T1, N, 2]] ((+[t] +[i] +[d] (p[t+1, i, d] - p[t, i, d])^2)
         + lam (+[t] +[i] +[d] (p[t+1, i, d] - 2 p[t, i, d] + p[t-1, i, d])^2)) / N
  st p[0, i, d] = P0[i, d],
     p[T, i, d] = P1[i, d],
     +[d] (p[t, i, d] - p[t, j, d])^2 >= dmin2[i, j]
```

</details>

## Finance and stochastics

### [merton](files/merton/README.md)

*default chose `hjb` as a surface* — [the pictures](files/merton/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin hjb: objective 1.09285e-05 via adam(0.003, 20000), no convergence verdict (fixed budget), equation RMS 2.6e-03*

| sel, by hand | sellab, 9 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/merton/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/merton/merton.png" width="440" alt="merton, drawn by its sel example"></a> | <a href="files/merton/README.md"><img src="files/merton/view-0.png" width="440" alt="merton, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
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

```math
\min_{h,p,q}\ \int_0^1\int_{-0.7}^{0.7}\Big(R_{\mathrm{HJB}}^2 + R_{\mathrm{FOC}}^2 + R_{\mathrm{env}}^2\Big)\,dx\,dt \;+\; 10\int_{-0.7}^{0.7}\big(h(1,x) - e^{-\rho}\big)^2\,dx
```

<details><summary>the program (paste it into sellab)</summary>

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
```

</details>

### [wiener](files/wiener/README.md)

*default chose `hedge` as a surface* — [the pictures](files/wiener/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin hedge: objective 0.000222876 via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 11 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/wiener/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/wiener/wiener.png" width="440" alt="wiener, drawn by its sel example"></a> | <a href="files/wiener/README.md"><img src="files/wiener/view-0.png" width="440" alt="wiener, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
hedge
bs(t, s) = (1 + erf((log(s) + 0.5 sig^2 (1 - t)) / (sig sqrt(1 - t)) / sqrt(2))) / 2
hg(t, s) = h(t, (log(s) + 1) / 2)
:panel the learned hedge is the delta no one wrote down ; spot ; units held
:add curve bs(0.25, s) ; s=0.78..1.28 ; dashed, color=gray, as Black-Scholes delta
:add curve bs(0.5, s) ; s=0.78..1.28 ; dashed, color=gray
:add curve bs(0.75, s) ; s=0.78..1.28 ; dashed, color=gray
:add curve hg(0.25, s) ; s=0.78..1.28 ; color=#9bc1d4, as t = 0.25
:add curve hg(0.5, s) ; s=0.78..1.28 ; color=#4a8bab, as t = 0.5
:add curve hg(0.75, s) ; s=0.78..1.28 ; color=#1d3557, as t = 0.75
:figure
```

</details>

```math
\min_{h,\,c}\ \mathbb E\Big[\big((S_T-K)^+-\,c-\textstyle\sum_t h(t,S_t)\,(S_{t+1}-S_t)\big)^2\Big],\qquad S_{t+1}=S_t\,(1+\sigma\sqrt{\Delta t}\,z_t)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Hedging a call option, with no formula in sight. The unknown is a whole
-- trading strategy h(t, moneyness) plus a premium c; the objective is the
-- variance of the hedged book over the Wiener process: sell the option,
-- collect c, trade h, square what is left at expiry. The minimiser of
-- that variance is the Black-Scholes delta, and the premium is the
-- Black-Scholes price -- found here from sampled paths alone.
--
-- Data: T (rebalancing steps) and zs (a zero vector of length T).

-- math: \min_{h,\,c}\ \mathbb E\Big[\big((S_T-K)^+-\,c-\textstyle\sum_t h(t,S_t)\,(S_{t+1}-S_t)\big)^2\Big],\qquad S_{t+1}=S_t\,(1+\sigma\sqrt{\Delta t}\,z_t)

T  = 32
zs[t: 0..T-1] = 0

dt  = 1 / T
sig = 0.2
K   = 1

hedge = @[h: (R, R) -> R, c: R] E[z ~ N(zs, 1)]
          (max(S[T] - K, 0) - c - +[t: 0..T-1] h(t * dt, m(S[t])) * (S[t+1] - S[t]))^2
  where S[t: 0..T] = S[t-1] * (1 + sig * sqrt(dt) * z[t-1]),
        S[0] = 1,
        m(s) = (log(s) + 1) / 2
-- a sampled variance offers no verdict: the payoff kink (max) defeats
-- the gradient test, so the schedule explores (adam), polishes the
-- fixed-noise objective (lbfgs), then holds under fresh noise -- and
-- run.py pins the VALUES (premium, delta) against the formula
hedge via adam(0.05, 1500) >> lbfgs >> adam(0.001, 200) disc h: cheb(8, 8) samples 2048
```

</details>

### [frontier](files/frontier/README.md)

*default chose `port` as a line* — [the pictures](files/frontier/README.md) (default, 5 artifact renders, and the handcrafted figure)  
*argmin port: objective 0.0126981 via lbfgs, converged, violation 5.6e-10*

| sel, by hand | sellab, 12 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/frontier/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/frontier/frontier.png" width="440" alt="frontier, drawn by its sel example"></a> | <a href="files/frontier/README.md"><img src="files/frontier/view-0.png" width="440" alt="frontier, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel every point is its own argmin ; volatility (% a year) ; expected return (% a year)
:add follow port rt=0..0.36 (19) plot [100 sqrt(w . (S w)), 100 (w . mu)] ; path, as efficient frontier
:add follow long rt=0..0.11 (12) plot [100 sqrt(w . (S w)), 100 (w . mu)] ; path, as long-only
one[i: 0..N-1, c: 0..1] = 100 select(c, mu[i], sqrt(S[i, i]))
:add points one ; size=26, color=gray, as single assets
ev[i: 0..N-1] = 1 / N
:start w = ev
sharpe
:add points [[100 sqrt(w . (S w)), 100 (w . mu)]] ; size=110, as best return for its risk
:panel who is held, long-only ; target return ; weight
:add follow long rt=0..0.11 (12) plot w ; as A0, A1, A2, A3, A4, A5, A6, A7
:figure
```

</details>

```math
\min_{w}\ w^{ \top}\Sigma\,w\quad\text{s.t.}\quad\textstyle\sum_i w_i=1,\ \ w^{ \top}\mu=r_t\qquad\qquad\max_{w}\ \frac{w^{ \top}\mu-r_f}{\sqrt{w^{ \top}\Sigma\,w}}\quad\text{s.t.}\quad\textstyle\sum_i w_i=1
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use frontier
-- Markowitz portfolio selection: the efficient frontier as a family of
-- constrained argmins. The unknown is the weight vector w; the objective
-- is portfolio variance w' S w; the constraints say the mandate: fully
-- invested (+[i] w[i] = 1) and an expected return of rt (w . mu = rt).
--
-- rt is data, so run.py traces the whole frontier with one sweep. The
-- closed forms this program is checked against: the KKT linear system for
-- each portfolio, the two-fund theorem (variance is an exact quadratic in
-- rt along the frontier), and S^-1 (mu - rf) for the tangency portfolio.

-- math: \min_{w}\ w^{ \top}\Sigma\,w\quad\text{s.t.}\quad\textstyle\sum_i w_i=1,\ \ w^{ \top}\mu=r_t\qquad\qquad\max_{w}\ \frac{w^{ \top}\mu-r_f}{\sqrt{w^{ \top}\Sigma\,w}}\quad\text{s.t.}\quad\textstyle\sum_i w_i=1

port = @[w: [N]] w . (S w)
  st +[i] w[i] = 1, w . mu = rt
port via lbfgs

-- the same mandate, long-only: w >= 0 is a bound, not a penalty, and the
-- reference check for this one is an independent scipy SLSQP solve
long = @[w: [N] >= 0] w . (S w)
  st +[i] w[i] = 1, w . mu = rt
long via lbfgs

-- the tangency portfolio: the fully-invested w with the best Sharpe ratio
sharpe = @+[w: [N]] (w . mu - rf) / sqrt(w . (S w))
  st +[i] w[i] = 1
sharpe via lbfgs
```

</details>

## Learning

### [kan](files/kan/README.md)

*default chose `kan` as a none* — [the pictures](files/kan/README.md) (default, 4 artifact renders, and the handcrafted figure)  
*argmin kan: objective 1.71974e-06 via lbfgs(8000), converged*

| sel, by hand | sellab, 16 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/kan/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/kan/kan.png" width="440" alt="kan, drawn by its sel example"></a> | <a href="files/kan/README.md"><img src="files/kan/view-0.png" width="440" alt="kan, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
kan
edge(D, s) = +[m: 0..K-1] D[m] cheb(m, tanh(s))
gs[q: 0..100] = 2 * q / 100 - 1
sinfit = @[p: [2]] mean((edge(A[0, 0], gs) - p[0] sin(pi gs) - p[1])^2)
sqfit = @[q: [2]] mean((edge(A[0, 1], gs) - q[0] gs^2 - q[1])^2)
:panel inner edge of x ; x
:add curve edge(A[0, 0], s) ; s=-1..1 ; as learned
sinfit
:add curve p[0] sin(pi s) + p[1] ; s=-1..1 ; dashed, as best a sin(pi x) + b
:panel inner edge of y ; y
:add curve edge(A[0, 1], s) ; s=-1..1 ; as learned
sqfit
:add curve q[0] s^2 + q[1] ; s=-1..1 ; dashed, as best a y^2 + b
:panel outer edge, an exponential ; sum of the inner edges
:add curve edge(B[0, 0], s) ; s=1..2.6 ; as learned
:figure
```

</details>

```math
\min_{A,B}\ \frac{1}{600}\sum_r\big(\mathrm{net}(A,B,X_r) - y_r\big)^2 + 10^{-9}\big(\lVert A\rVert^2+\lVert B\rVert^2\big),\qquad \mathrm{net} = \ell_B\circ\ell_A,\ \ \ell_C(x)_o = \textstyle\sum_{i,m} C_{oim}\,T_m(\tanh x_i)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A Kolmogorov-Arnold network: every edge is its own learnable function
-- (a Chebyshev series), and nodes only add. Trained on 600 samples of
-- exp(sin(pi x) + y^2) it recovers all three parts as readable curves.
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{A,B}\ \frac{1}{600}\sum_r\big(\mathrm{net}(A,B,X_r) - y_r\big)^2 + 10^{-9}\big(\lVert A\rVert^2+\lVert B\rVert^2\big),\qquad \mathrm{net} = \ell_B\circ\ell_A,\ \ \ell_C(x)_o = \textstyle\sum_{i,m} C_{oim}\,T_m(\tanh x_i)

cheb(m, s) = cos(m * acos1(s))
acos1(s) = atan2(sqrt(max(1 - s^2, 1e-12)), s)
layer(C, x)[b, o] = C[o, i, m] * T[b, i, m]
  where T[b: 0..len(x)-1, i: 0..len(C[0])-1, m: 0..len(C[0,0])-1] = cheb(m, tanh(x[b, i]))

-- learn exp(sin(pi x) + y^2) from 600 samples, without being told the parts
K = 9
X[r: 0..599, i: 0..1] = 2 * frac(sin(12.9898 * r + 78.233 * i + 1) * 43758.5453) - 1
frac(s) = s - floor(s)
y[r: 0..599] = exp(sin(pi * X[r, 0]) + X[r, 1]^2)
net(A, B, x) = layer(B, layer(A, x))[:, 0]
A0[o: 0..0, i: 0..1, m: 0..K-1] = 0.3 * cos(2 * m + 3 * i + 1) / (1 + m)
B0[o: 0..0, i: 0..0, m: 0..K-1] = 0.3 * cos(3 * m + 1) / (1 + m)
kan = @[A: [1, 2, K], B: [1, 1, K]] mean((net(A, B, X) - y)^2) + 1e-9 * (sum(A^2) + sum(B^2))
kan via lbfgs(8000) start A: A0, B: B0
```

</details>

### [diffusion](files/diffusion/README.md)

*default chose `fit` as a heatmap* — [the pictures](files/diffusion/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin fit: objective 0.10325 via adam(0.003, 2000), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 17 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/diffusion/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/diffusion/diffusion.png" width="440" alt="diffusion, drawn by its sel example"></a> | <a href="files/diffusion/README.md"><img src="files/diffusion/view-0.png" width="440" alt="diffusion, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
fit
bt[t: 0..39] = 0.0001 + 0.2499 * t / 39
ab[t: 0..39] = exp(+[s: 0..39] select(s <= t, log(1 - bt[s]), 0.0))
hs(a, b, c) = mod(abs(sin(12.9898 * a + 78.233 * b + 37.719 * c + 1) * 43758.5453), 1)
nz(c, n)[i: 0..63] = sqrt(0 - 2 * log(hs(i, n, c) * 0.999998 + 0.000001)) * cos(2 * pi * hs(i, n, c + 10))
inp(x, t, c)[i: 0..71] = select(i < 64, x[min(i, 63)], select(i < 65, t / 39, select(i < 66, sin(pi * t / 39), select(i < 67, cos(pi * t / 39), select(i < 68, sin(2 * pi * t / 39), select(abs(i - 68 - c) < 0.5, 1.0, 0.0))))))
back(x, t, c, n) = (x - bt[t] / sqrt(1 - ab[t]) * net(inp(x, t, c))) / sqrt(1 - bt[t]) + select(t > 0, sqrt(bt[t]), 0.0) * nz(c, n)
each(X, n)[c: 0..3] = back(X[c], min(39, 40 - n), c, n)
start[c: 0..3] = nz(c, 0)
gen[n: 0..40] = each(gen[n-1], n)
gen[0] = start
seen[k: 0..5] = min(40, floor(8.2 * k))
sheet[i: 0..35, j: 0..53] = select((mod(i, 9) < 8) * (mod(j, 9) < 8) > 0, gen[seen[floor(j / 9)], floor(i / 9), min(mod(i, 9), 7) * 8 + min(mod(j, 9), 7)], 0.0 - 1.2)
:panel from noise to a plus, a cross, a box and a ring, one row each ; denoising, left to right ; ; bare
:add image sheet ; origin=upper, cmap=magma, range=-1.2..1.2
:figure
```

</details>

```math
\min_{\theta}\ \mathbb E_{(x_t,\,t),\,\varepsilon}\ \tfrac{1}{D}\big\|\varepsilon_\theta(x_t,t)-\varepsilon\big\|^2
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use diffusion
-- Class-conditional denoising diffusion (DDPM) denoiser in pure SEL.
-- Input x = [noisy_signal (64), time_features (4), class_onehot (4)] (72 dims)
-- Target y = true Gaussian noise epsilon (64 dims)
--
-- Used for both:
--   1. 8x8 pixel-space sprite diffusion (+, x, box, ring)
--   2. 32x32 spectral-space (top 8x8 2D DCT coefficients) diffusion
--
-- Contributed from a live run (2026-12-17).

-- math: \min_{\theta}\ \mathbb E_{(x_t,\,t),\,\varepsilon}\ \tfrac{1}{D}\big\|\varepsilon_\theta(x_t,t)-\varepsilon\big\|^2

Xin : [N, Din]
Yeps : [N, Dout]
Dtr = data(Xin, Yeps)

lin(n, m) ? W[m, n], b[m] = \x. W x + b
res(d) ? W1[d, d], b1[d], W2[d, d], b2[d] = \x. x + W2 relu(W1 x + b1) + b2

net = lin(Din, 128) >> res(128) >> res(128) >> lin(128, Dout)

fit = @ E[(x, y) ~ Dtr] sum((net(x) - y)^2) / Dout
fit via adam(0.003, 2000) batch 128
```

</details>

### [stories](files/stories/README.md)

**needs-driver** -- no selection solves alone: unknown name 'Str' ([the row](files/stories/README.md))

| sel, by hand |
|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/stories/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/stories/stories.png" width="440" alt="stories, drawn by its sel example"></a> |

```math
\min_{\theta}\ \mathbb E_{x}\ \tfrac1L\sum_t\mathrm{xent}\big(p_\theta(\cdot\mid x_{\le t}),\ x_{t+1}\big),\qquad\text{attention}=\mathrm{softmax}\Big(\tfrac{q\,k^{ \top}}{\sqrt{d_k}}+M\Big)v\ \ \text{with causal mask }M
```

<details><summary>the program (needs its driver's data today)</summary>

```sel
-- A causal transformer language model at TinyStories scale.
--
-- Attention is a soft selection: %[j; t] score weights position j by
-- exp(-score / t), so the causal mask is nothing but a large score on the
-- future, and one line of binder algebra is a full attention head. The
-- model -- embeddings, learned positions, three pre-norm attention +
-- feed-forward blocks, a normed softmax head, about 1.4M parameters -- is
-- the composition `net`; training is one line, the argmin of the expected
-- next-character cross-entropy over every window of the stream.
--
-- Str (training tokens), Xte / Yte (held-out windows cut from the tail of
-- the stream, so nothing leaks) and the vocabulary size V come from run.py,
-- which normalises the corpus to plain ASCII.

-- math: \min_{\theta}\ \mathbb E_{x}\ \tfrac1L\sum_t\mathrm{xent}\big(p_\theta(\cdot\mid x_{\le t}),\ x_{t+1}\big),\qquad\text{attention}=\mathrm{softmax}\Big(\tfrac{q\,k^{ \top}}{\sqrt{d_k}}+M\Big)v\ \ \text{with causal mask }M

L   = 128
Dtr = windows(Str, L)
Dte = data(Xte, Yte)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)          -- the causal mask is a score

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P

attn(dm, dk, nh) ? Wq[nh, dk, dm], Wk[nh, dk, dm], Wv[nh, dk, dm], Wo[nh, dm, dk] = \xs. y
  where q[h, i] = Wq[h] norm(xs[i]),
        k[h, j] = Wk[h] norm(xs[j]),
        v[h, j] = Wv[h] norm(xs[j]),
        y[i] = xs[i] + +[h: 0..nh-1] Wo[h] E[j ~ %[j; sqrt(dk)] (M[i, j] - q[h, i] . k[h, j])] v[h, j]

ffn(dm, dh) ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 norm(x) + b1) + b2)
out(dm, v)  ? Wo[v, dm] = map(\x. Wo norm(x))

block(dm) = attn(dm, 48, 4) >> ffn(dm, 4 dm)
net = embed(V, 192) >> posenc(L, 192) >> block(192) >> block(192) >> block(192) >> out(192, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.001, 350) batch 64 measure 1024

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
```

</details>

### [modern](files/modern/README.md)

*default chose `fit` as a heatmap* — [the pictures](files/modern/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin fit: objective 0.464529 via adam(0.01, 500), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 20 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/modern/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/modern/modern.png" width="440" alt="modern, drawn by its sel example"></a> | <a href="files/modern/README.md"><img src="files/modern/view-0.png" width="440" alt="modern, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
fit
:data tE=fit.modern0.Em
:data qA=fit.modern0.Wqa
:data qB=fit.modern0.Wqb
:data kA=fit.modern0.Wka
:data kB=fit.modern0.Wkb
hot[j: 0..L-1, c: 0..L-1] = select(j = c, 1.0, 0.0)
ew(x, i) = rms(tE[x[i]])
sc(x, g, r, i, j) = (rc[i] * (qA[g, r] ew(x, i)) - rs[i] * (qB[g, r] ew(x, i))) . (rc[j] * (kA[g] ew(x, j)) - rs[j] * (kB[g] ew(x, j))) + (rs[i] * (qA[g, r] ew(x, i)) + rc[i] * (qB[g, r] ew(x, i))) . (rs[j] * (kA[g] ew(x, j)) + rc[j] * (kB[g] ew(x, j)))
at(x, g, r)[i: 0..L-1] = E[j ~ %[j; sqrt(DK)] (M[i, j] - sc(x, g, r, i, j))] hot[j]
att(g, r) = E[(x, y) ~ Dte] at(x, g, r)
:panel group 0, head 0 ; key j ; query i ; equal
:add image att(0, 0) ; origin=upper, cmap=magma
:panel group 0, head 1 ; key j ; query i ; equal
:add image att(0, 1) ; origin=upper, cmap=magma
:panel group 1, head 0 ; key j ; query i ; equal
:add image att(1, 0) ; origin=upper, cmap=magma
:panel group 1, head 1 ; key j ; query i ; equal
:add image att(1, 1) ; origin=upper, cmap=magma
:figure
```

</details>

```math
\min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- math: \min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)

C   = text("markov2.txt")
V   = vocab(C)
L   = 12
DK  = 8
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)

freq = exp(-log(10000) linspace(0, (DK - 2) / DK, DK / 2))
theta[i, m] = pos[i] freq[m]
rc[i, m] = cos(theta[i, m])
rs[i, m] = sin(theta[i, m])

rms(x)  = x / sqrt(mean(x^2) + 1e-6)
silu(x) = x / (1 + exp(-x))

modern(v, dm, dk, ng, nr, dh) ? Em[v, dm], Wqa[ng, nr, dk/2, dm], Wqb[ng, nr, dk/2, dm], Wka[ng, dk/2, dm], Wkb[ng, dk/2, dm], Wv[ng, dk, dm], Wo[ng, nr, dm, dk], W1[dh, dm], W3[dh, dm], W2[dm, dh] = \x. o
  where e[i] = Em[x[i]],
        qa[g, r, i] = rc[i] * (Wqa[g, r] rms(e[i])) - rs[i] * (Wqb[g, r] rms(e[i])),
        qb[g, r, i] = rs[i] * (Wqa[g, r] rms(e[i])) + rc[i] * (Wqb[g, r] rms(e[i])),
        ka[g, j] = rc[j] * (Wka[g] rms(e[j])) - rs[j] * (Wkb[g] rms(e[j])),
        kb[g, j] = rs[j] * (Wka[g] rms(e[j])) + rc[j] * (Wkb[g] rms(e[j])),
        w[g, j] = Wv[g] rms(e[j]),
        a[i] = e[i] + +[g, r] Wo[g, r] E[j ~ %[j; sqrt(dk)] (M[i, j] - (qa[g, r, i] . ka[g, j] + qb[g, r, i] . kb[g, j]))] w[g, j],
        f[i] = a[i] + W2 (silu(W1 rms(a[i])) * (W3 rms(a[i]))),
        o[i] = Em rms(f[i])

net = modern(V, 16, DK, 2, 2, 32)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 500) batch 32

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
```

</details>

### [video](files/video/README.md)

*default chose `flow` as a heatmap* — [the pictures](files/video/README.md) (default, 5 artifact renders, and the handcrafted figure)  
*argmin flow: objective 0.00388162 via lbfgs, converged*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/video/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/video/video.png" width="440" alt="video, drawn by its sel example"></a> | <a href="files/video/README.md"><img src="files/video/view-0.png" width="440" alt="video, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
flow
:panel the change from frame to frame ; ; ; bare
:add image abs(It) ; origin=upper, cmap=magma
:panel what the flow leaves unexplained ; ; ; bare
:add image abs(Ix * u + Iy * v - It) ; origin=upper, cmap=magma, range=0..0.5
:panel how fast each pixel moves ; ; ; bare
:add image sqrt(u^2 + v^2) ; origin=upper, bar
:figure
```

</details>

```math
\min_{u,v}\ \overline{\big(I_x\,u+I_y\,v-I_t\big)^2}+\lambda\,\Big(\overline{|\nabla u|^2}+\overline{|\nabla v|^2}\Big)\qquad\text{(Horn--Schunck optical flow)}
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use video
-- Optical flow as a selection: Horn and Schunck's 1981 energy, verbatim.
-- The data term wants the flow to explain the next frame's change
-- (Ix u + Iy v = It is the linearized brightness-constancy equation);
-- the smoothness term wants the field to vary slowly. Both are means,
-- so the objective is per-pixel and lam has units.

-- math: \min_{u,v}\ \overline{\big(I_x\,u+I_y\,v-I_t\big)^2}+\lambda\,\Big(\overline{|\nabla u|^2}+\overline{|\nabla v|^2}\Big)\qquad\text{(Horn--Schunck optical flow)}

Ix : [n, n]
Iy : [n, n]
It : [n, n]

flow = @[u: [n, n], v: [n, n]]
         mean((Ix * u + Iy * v - It)^2)
         + lam * (mean(dr(u)^2) + mean(dc(u)^2) + mean(dr(v)^2) + mean(dc(v)^2))
  where dr(W)[i: 0..n-1, j: 0..n-1] = W[min(i + 1, n - 1), j] - W[i, j]
        dc(W)[i: 0..n-1, j: 0..n-1] = W[i, min(j + 1, n - 1)] - W[i, j]

flow via lbfgs
```

</details>

### [circuit](files/circuit/README.md)

*default chose `bridge` as a line* — [the pictures](files/circuit/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin bridge: objective 0.0083802 via lbfgs >> newton, converged*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/circuit/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/circuit/circuit.png" width="440" alt="circuit, drawn by its sel example"></a> | <a href="files/circuit/README.md"><img src="files/circuit/view-0.png" width="440" alt="circuit, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the bridge's node voltages ; ; volts
:add bars v ; each, as n1, n2, n3
drop = Br v
:panel voltage across each diode ; ; volts
:add bars Bd v + sd ; each, as D1, D2, D3, D4
:figure
```

</details>

```math
\min_{v}\ \tfrac12\sum_e g_e\,(B^{\mathrm r}v+s^{\mathrm r})_e^2+\sum_d\Big(I_sV_T\big(e^{u_d/V_T}-1\big)-I_s\,u_d\Big),\qquad u=B^{\mathrm d}v+s^{\mathrm d}\quad\text{(the co-content; its stationarity is KCL)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- DC operating point of a diode bridge. SPICE Newton-iterates Kirchhoff's
-- equations and famously needs rescue heuristics; for voltage-controlled
-- monotone elements the same point is the argmin of the circuit's
-- co-content (Millar 1951): each resistor contributes half g (dv)^2, each
-- diode the integral of Shockley's law -- and that sum is convex, so the
-- solve carries a certificate where SPICE has folklore.

-- the Graetz bridge: four diodes between a source and a load
-- math: \min_{v}\ \tfrac12\sum_e g_e\,(B^{\mathrm r}v+s^{\mathrm r})_e^2+\sum_d\Big(I_sV_T\big(e^{u_d/V_T}-1\big)-I_s\,u_d\Big),\qquad u=B^{\mathrm d}v+s^{\mathrm d}\quad\text{(the co-content; its stationarity is KCL)}

Br   = [[-1, 0, 0], [0, 1, -1], [0, 1, 0], [0, 0, 1]]
sr   = [5.0, 0, 0, 0]
gr   = [0.01, 0.001, 1e-6, 1e-6]
Bd   = [[1, -1, 0], [0, -1, 0], [-1, 0, 1], [0, 0, 1]]
sd   = [0.0, 0, 0, 0]
mr   = 4
md   = 4
nf   = 3
isat = 1e-9
vt   = 0.025

bridge = @[v: [nf]] 0.5 * sum(gr * (Br v + sr)^2)
       + sum(isat * vt * (exp((Bd v + sd) / vt) - 1) - isat * (Bd v + sd))

bridge via lbfgs >> newton
```

</details>

### [tline](files/tline/README.md)

*default chose `cw` as a line* — [the pictures](files/tline/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin cw: objective 2.8596 via lbfgs >> newton, converged, violation 2.8e-10*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/tline/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/tline/tline.png" width="440" alt="tline, drawn by its sel example"></a> | <a href="files/tline/README.md"><img src="files/tline/view-0.png" width="440" alt="tline, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel potential inside the coax ; ; ; bare
cw
coaxial(x, y) = select(q > b, 0, select(q < a, 1, f(min(max(q, a), b)))) where q = sqrt(x^2 + y^2)
:add image coaxial(x, y) ; x=-3.2..3.2, y=-3.2..3.2 ; cmap=viridis
:panel along a radius ; r ; potential
:add curve f(r) ; r=1..3 ; as solved
:add curve 1 - log(r) / log(3) ; r=1..3 ; dashed, as exact: logarithm
:figure
```

</details>

```math
\min_{f}\ \int_a^b\pi\,r\,f'(r)^2\,dr\quad\text{s.t.}\quad f(a)=1,\ f(b)=0\qquad\text{(the coax potential; }C\text{ and }L\text{ fall out of the minimum)}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- The coax cable's two per-unit-length constants, each its own argmin.
--
-- Capacitance is Dirichlet's principle: among all potentials with phi = 1
-- on the inner conductor (r = a) and 0 on the outer (r = b), the field
-- minimizes the stored electrostatic energy W = C V^2 / 2, so C = 2 W at
-- unit voltage (eps = 1, per unit length, the 2 pi r from the area
-- element):
-- inner and outer conductor radii; reference.py pins the same values
-- math: \min_{f}\ \int_a^b\pi\,r\,f'(r)^2\,dr\quad\text{s.t.}\quad f(a)=1,\ f(b)=0\qquad\text{(the coax potential; }C\text{ and }L\text{ fall out of the minimum)}

a = 1.0
b = 3.0

cw = @[f: R -> R] int[r: a..b] pi * r * (('[r] f(r))^2)
  st f(a) = 1, f(b) = 0
cw via lbfgs >> newton disc f: cheb(16) quad 48

-- Inductance is the magnetostatic dual: the flux function A with unit
-- flux between the conductors minimizes W = Phi^2 / (2 L), so L = 1 / (2 W)
-- at unit flux (mu = 1). For a TEM cross-section this is the conjugate
-- Laplace problem -- for the symmetric coax, literally the same one --
-- and that coincidence is exactly why L C = mu eps for every TEM line.
lw = @[f: R -> R] int[r: a..b] pi * r * (('[r] f(r))^2)
  st f(a) = 1, f(b) = 0
lw via lbfgs >> newton disc f: cheb(16) quad 48
```

</details>

### [overdrive](files/overdrive/README.md)

*default chose `overdrive` as a line* — [the pictures](files/overdrive/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin overdrive: objective 1.27572e-15 via lbfgs(600) >> newton, converged, violation 1.2e-15, equation RMS 3.6e-08*

| sel, by hand | sellab, 11 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/overdrive/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/overdrive/overdrive.png" width="440" alt="overdrive, drawn by its sel example"></a> | <a href="files/overdrive/README.md"><img src="files/overdrive/view-0.png" width="440" alt="overdrive, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:panel the clipped output ; cycle ; volts
:add curve vin(t) ; t=0..1 ; dashed, color=gray, as input
overdrive
:add curve vout(t) ; t=0..1 ; color=#ffcf4d, as 0.25 V in
:panel output against input, with the capacitor's lag ; input (V) ; output (V)
:add path [vin(t), vout(t)] ; t=0..1 ; color=#ffcf4d, as 0.25 V in
Vin = 0.5
overdrive
:add path [vin(t), vout(t)] ; t=0..1 ; color=#ff7eb0, as 0.5 V in
:figure
```

</details>

```math
\min_{u}\ \int_0^1\Big(\tfrac{v_{\mathrm{in}}-v_-}{R_{\mathrm{in}}}+\tfrac{v_{\mathrm{out}}-v_-}{R_f}+i_D(v_{\mathrm{out}}-v_-)+C_f\tfrac{d}{dt}(v_{\mathrm{out}}-v_-)\Big)^2dt\ \ \text{s.t.}\ u(0)=u(1),\qquad v_-=\tfrac{u}{A},\ v_{\mathrm{out}}=-V_{\mathrm{rail}}\tanh\tfrac{u}{V_{\mathrm{rail}}}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A Tube Screamer-style op-amp overdrive stage, solved whole.
-- Contributed from a live run (2026-12-17); the periodicity constraint
-- u(0) = u(1) is ours -- without it the KCL residual is zero along a
-- whole family of transient trajectories (one per starting voltage),
-- and the solver returns whichever the start led to, not the steady
-- state the circuit actually plays.
--
-- Topology: inverting op-amp with finite open-loop gain A and soft
-- supply rails (+/- Vrail), input resistor Rin, and a parallel feedback
-- network of resistor Rf, capacitor Cf, and antiparallel Shockley
-- silicon diodes:
--
--   i_D(vd) = 2 * Is * sinh(vd / nVt)
--
-- Op-amp law (inverting, v+ = 0):  vout = -Vrail * tanh(A * vm / Vrail)
-- KCL at the inverting node vm, time normalised to one cycle:
--   (vin - vm)/Rin + (vout - vm)/Rf + i_D(vout - vm)
--     + Cf * d/dt (vout - vm) = 0
--
-- The unknown u(t) = A * vm(t) keeps the problem O(1); the tanh inside
-- i_diode is a smooth limiter so sinh cannot overflow under Newton.

-- the circuit's constants live in the program; run.py sweeps the input
-- level with p.edit(Vin=...) -- pasted bare, this solves the 0.25 V drive
-- math: \min_{u}\ \int_0^1\Big(\tfrac{v_{\mathrm{in}}-v_-}{R_{\mathrm{in}}}+\tfrac{v_{\mathrm{out}}-v_-}{R_f}+i_D(v_{\mathrm{out}}-v_-)+C_f\tfrac{d}{dt}(v_{\mathrm{out}}-v_-)\Big)^2dt\ \ \text{s.t.}\ u(0)=u(1),\qquad v_-=\tfrac{u}{A},\ v_{\mathrm{out}}=-V_{\mathrm{rail}}\tanh\tfrac{u}{V_{\mathrm{rail}}}

Vin   = 0.25
Rin   = 1.0
Rf    = 10.0
Cf    = 0.04
A     = 500.0
Vrail = 4.5
Is    = 1e-6
nVt   = 0.048

vin(t) = Vin * sin(2.0 * pi * t)
i_diode(vd) = 2.0 * Is * sinh(0.95 * tanh(vd / 0.95) / nVt)

overdrive = @[u: R -> R]
  int[t: 0.0..1.0] (
    (vin(t) - u(t) / A) / Rin
    + (vout(t) - u(t) / A) / Rf
    + i_diode(vout(t) - u(t) / A)
    + Cf * dvdf(t)
  )^2
  st u(0) = u(1)
  where vout(t) = -Vrail * tanh(u(t) / Vrail)
        vd(t)   = vout(t) - u(t) / A
        dvdf(t) = '[t] vd(t)

-- cheb(128): the heavy-clip knee at Vin = 0.5 V needs the extra
-- resolution to match the ODE steady state to ~2e-5 (same cost)
overdrive via lbfgs(600) >> newton disc u: cheb(128) quad 320
```

</details>

### [schmitt](files/schmitt/README.md)

*default chose `plain` as a line* — [the pictures](files/schmitt/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin plain: objective 5.88794e-05 via lbfgs(1500) >> newton, converged, equation RMS 7.7e-03 (NOT satisfied)*

| sel, by hand | sellab, 18 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/schmitt/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schmitt/schmitt.png" width="440" alt="schmitt, drawn by its sel example"></a> | <a href="files/schmitt/README.md"><img src="files/schmitt/view-0.png" width="440" alt="schmitt, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
vg(h, t) = Vdd + t h(t)
plain
:start h = h(t)
plain
schmitt
:panel one slow noisy edge, two gates ; cycle ; volts
:add curve vin(t) ; t=0..1, n=1001 ; color=gray, as input
plain
:add curve vg(h, t) ; t=0..1, n=1601 ; color=#ff7eb0, as plain NOT gate
schmitt
:add curve vg(h, t) ; t=0..1, n=1601 ; color=#45d6a6, as Schmitt trigger
:panel feedback opens the loop ; input (V) ; output (V)
plain
:add path [vin(t), vg(h, t)] ; t=0..1, n=1601 ; color=#ff7eb0, as plain NOT gate
schmitt
:add path [vin(t), vg(h, t)] ; t=0..1, n=1601 ; color=#45d6a6, as Schmitt trigger
:figure
```

</details>

```math
\min_{v}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A plain inverting gate vs an inverting Schmitt trigger, on one slow
-- noisy ramp. Contributed from a live run (2026-12-17); the staged
-- solve (seed the bistable trigger with the plain gate's solution) is
-- ours -- from a cold start the trigger's least-squares landscape has
-- local minima with the wrong switch times, which is what the
-- contributed NOT-CONVERGED run had found.
--
-- Plain NOT gate (beta = 0): one threshold at Vref, so input noise
-- near the threshold makes the output bounce.
--   tau v' + v = Vdd/2 (1 + tanh(G (Vref - vin)))
--
-- Schmitt trigger (beta > 0): positive feedback moves the reference
-- with the output, splitting the threshold into VT+ and VT-:
--   v+ = (1 - beta) Vref + beta v
--   tau v' + v = Vdd/2 (1 + tanh(G (v+ - vin)))
--
-- v(t) = Vdd + t h(t) builds in the initial state v(0) = Vdd.

-- math: \min_{v}\ \int_0^1\big(\tau\,\dot v+v-V_{dd}\,\sigma(G\,(v_+-v_{\mathrm{in}}))\big)^2\,dt,\qquad v_+=(1-\beta)V_{\mathrm{ref}}+\beta v,\quad\sigma(x)=\tfrac12(1+\tanh x)

Vdd    = 3.3
Vref   = 1.65
G      = 9.0
tau    = 0.014
beta_s = 0.22

ramp(t)  = 0.25 + 2.8 * (1.0 - sqrt((2.0 * t - 1.0)^2 + 0.004))
noise(t) = 0.14 * sin(2.0 * pi * 15.0 * t) + 0.09 * sin(2.0 * pi * 23.0 * t + 0.7)
vin(t)   = ramp(t) + noise(t)

gate_res(h, beta) =
  int[t: 0.0..1.0] (tau * vp(t) + v(t) - target(t))^2
  where v(t)      = Vdd + t * h(t)
        vp(t)     = '[t] v(t)
        vplus(t)  = (1.0 - beta) * Vref + beta * v(t)
        target(t) = Vdd * 0.5 * (1.0 + tanh(G * (vplus(t) - vin(t))))

plain   = @[h: R -> R] gate_res(h, 0.0)
schmitt = @[h: R -> R] gate_res(h, beta_s)

-- cheb(256): the gate's tau = 0.014 edges sit mid-domain, where the
-- Chebyshev points are sparsest; 128 converges too (review F53) but its
-- waveform is 0.064 V from scipy, outside the 0.05 V check, with ~70x
-- the residual -- accuracy, not convergence, is the reason for 256
plain   via lbfgs(1500) >> newton disc h: cheb(256) quad 640
schmitt via lbfgs(1500) >> newton disc h: cheb(256) quad 640
```

</details>

### [pll](files/pll/README.md)

*solved `tune`; the program's own `picture` definition drew it* — [the pictures](files/pll/README.md) (default, 3 artifact renders, and the handcrafted figure)  
*argmin tune: objective 0.0399526 via lbfgs, converged*

| sel, by hand | sellab, by default |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/pll/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/pll/pll.png" width="440" alt="pll, drawn by its sel example"></a> | <a href="files/pll/README.md"><img src="files/pll/default.png" width="440" alt="pll, drawn by sellab"></a> |

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use pll
-- A phase-locked loop: the oscillator phase ph chases a drifting input
-- phase through a noisy observation, om learning the frequency. The
-- detector sin(e) is the negative gradient of 1 - cos(e), so the
-- proportional path is online gradient descent on phase mismatch with
-- kp as the learning rate; tuning (kp, ki) differentiates through the
-- whole loop, lock-in included. nz (noise) and k0 (starts) are data.
T = 400
th[t: 0..T] = 0.8 + 0.05 * t

e(kp, ki) = err
  where ph[t: 0..T] = ph[t-1] + om[t-1] + kp * sin(th[t-1] + nz[t-1] - ph[t-1])
        om[t: 0..T] = om[t-1] + ki * sin(th[t-1] + nz[t-1] - ph[t-1])
        ph[0] = 0
        om[0] = 0
        err[t] = th[t] - ph[t]

tune = @[k: [2] >= 0] (+[t] e(k[0], k[1])[t]^2) / T
tune via lbfgs start k: k0

-- the picture: the phase error through lock-in, at the tuned gains
picture = e(k[0], k[1])
```

</details>

### [lqr](files/lqr/README.md)

*solved `lqr`; the program's own `picture` definition drew it* — [the pictures](files/lqr/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin lqr: objective 69.2179 via newton, converged*

| sel, by hand | sellab, 5 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/lqr/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/lqr/lqr.png" width="440" alt="lqr, drawn by its sel example"></a> | <a href="files/lqr/README.md"><img src="files/lqr/view-0.png" width="440" alt="lqr, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel the trajectory ; step ; state
:add curve picture ; as position, velocity
:panel the control, one argmin ; step ; u
:add curve u[:, 0]
:figure
```

</details>

```math
\min_{u}\ \sum_{t=0}^{H-1}\big(x_{t+1}^{ \top}Q\,x_{t+1}+u_t^{ \top}R\,u_t\big)+x_H^{ \top}Q_f\,x_H\quad\text{s.t.}\quad x_{t+1}=A\,x_t+B\,u_t,\ x_0\ \text{given}
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Finite-horizon LQR on a double integrator: position p, velocity v,
-- controllable acceleration u. Move to the origin, paying for state error
-- and control effort:
--
--   min over u[0..H-1] of  sum_t (x[t+1]' Q x[t+1] + u[t]' R u[t])
--                          + x[H]' Qf x[H]
--   with x[t+1] = A x[t] + B u[t], x[0] = x0.
--
-- The only decision variable is the control sequence: the trajectory is
-- the recurrence, so every candidate u is dynamically feasible by
-- construction (single shooting). The classic solution is the backward
-- Riccati recursion -- dynamic programming -- and reference.py runs it
-- independently; the argmin must land on the same controls.
--
-- The stage cost reads the successor state x[t+1] (the states the
-- controls can influence), which is also what lets the offsets infer
-- every index range from the data.
-- the double integrator, dt = 0.1, over H steps
-- math: \min_{u}\ \sum_{t=0}^{H-1}\big(x_{t+1}^{ \top}Q\,x_{t+1}+u_t^{ \top}R\,u_t\big)+x_H^{ \top}Q_f\,x_H\quad\text{s.t.}\quad x_{t+1}=A\,x_t+B\,u_t,\ x_0\ \text{given}

H  = 40
A  = [[1, 0.1], [0, 1]]
B  = [[0.005], [0.1]]
Q  = [[10, 0], [0, 1]]
R  = [[0.5]]
Qf = [[50, 0], [0, 10]]
x0 = [1.0, 0.0]

lqr = @[u: [H, 1]]
  (+[t] (x[t+1] . (Q x[t+1]) + u[t] . (R u[t]))) + x[H] . (Qf x[H])
  where x[t: 0..H] = A x[t-1] + B u[t-1], x[0] = x0

-- The objective is a strictly convex quadratic in u, so newton's first
-- step solves it: two iterations, the second to see the gradient vanish.
lqr via newton

-- the picture: the closed-loop trajectory the solved controls produce
picture[t: 0..H] = A picture[t-1] + B u[t-1]
picture[0] = x0
```

</details>

### [bec](files/bec/README.md)

*solved `bec`; the program's own `picture` definition drew it* — [the pictures](files/bec/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin bec: objective 2.58654 via lbfgs >> lbfgs >> lbfgs, converged, violation 4.1e-10*

| sel, by hand | sellab, 10 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/bec/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bec/bec.png" width="440" alt="bec, drawn by its sel example"></a> | <a href="files/bec/README.md"><img src="files/bec/view-0.png" width="440" alt="bec, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
dens(x, y) = u(x, y)^2 + v(x, y)^2
:panel density: each vortex punches to zero ; ; ; bare, view=40/-60, zoom=1.15
:add surface dens(x, y) ; x=-5..5, y=-5..5, n=121 ; cmap=inferno
:panel the current, eight vortices turning ; x ; y
:add image dens(x, y) ; x=-5..5, y=-5..5, n=201 ; cmap=inferno
:add stream [u(x, y) ('[x] v(x, y)) - v(x, y) ('[x] u(x, y)), u(x, y) ('[y] v(x, y)) - v(x, y) ('[y] u(x, y))] ; x=-5..5, y=-5..5 ; plain, color=#8fd3ff
:panel the phase: a full turn around every core ; x ; y
:add image atan2(v(x, y), u(x, y)) ; x=-5..5, y=-5..5, n=301 ; cmap=twilight
:figure
```

</details>

```math
\min_{\psi=u+iv}\ \int_{[-6,6]^2}\Big(\tfrac12|\nabla\psi|^2+\tfrac12 r^2|\psi|^2+\tfrac{g}{2}|\psi|^4-\Omega\,\mathrm{Re}\,\psi^{*}L_z\psi\Big)\,dA\quad\text{s.t.}\quad\int|\psi|^2=1,\qquad L_z=-i(x\,\partial_y-y\,\partial_x)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A rotating Bose-Einstein condensate: the Abrikosov vortex lattice.
--
-- Minimise the Gross-Pitaevskii energy in the rotating frame over a complex
-- order parameter psi = u + i v -- kinetic energy, harmonic trap, repulsive
-- self-interaction, and the rotation term -omega psi* Lz psi -- subject to
-- unit L2 norm. Nothing in the objective names a vortex, but the count is
-- the seed's: the program's own start (below) imprints eight quantised
-- windings, and the minimiser relaxes them into the lattice (F46, F73).
--
-- The box must hold the whole cloud: at omega = 0.88 the Thomas-Fermi
-- radius is ~4.6, so the domain is [-6, 6]^2 and run.py checks the
-- density at the walls is ~0 -- a smaller box squeezes the lattice into
-- a square artifact (this example once shipped that way).

-- math: \min_{\psi=u+iv}\ \int_{[-6,6]^2}\Big(\tfrac12|\nabla\psi|^2+\tfrac12 r^2|\psi|^2+\tfrac{g}{2}|\psi|^4-\Omega\,\mathrm{Re}\,\psi^{*}L_z\psi\Big)\,dA\quad\text{s.t.}\quad\int|\psi|^2=1,\qquad L_z=-i(x\,\partial_y-y\,\partial_x)

omega = 0.88
g = 80.0

bec = @[u: (R, R) -> R, v: (R, R) -> R]
  int[x: -6..6, y: -6..6] (
    0.5 * (dx(u)(x, y)^2 + dy(u)(x, y)^2 + dx(v)(x, y)^2 + dy(v)(x, y)^2)
    + 0.5 * (x^2 + y^2) * (u(x, y)^2 + v(x, y)^2)
    + 0.5 * g * (u(x, y)^2 + v(x, y)^2)^2
    - omega * (u(x, y) * (x * dy(v)(x, y) - y * dx(v)(x, y))
               - v(x, y) * (x * dy(u)(x, y) - y * dx(u)(x, y)))
  )
  st int[x: -6..6, y: -6..6] (u(x, y)^2 + v(x, y)^2) = 1

-- the seed, in sel: one winding at the centre and a ring of seven at
-- radius 2.3. Over the 7th roots of unity the ring product telescopes,
-- prod_k (z - 2.3 w^k) = z^7 - 2.3^7, so the whole eight-winding seed
-- is z (z^7 - 2.3^7) = z^8 - 2.3^7 z under a Gaussian envelope --
-- plain polynomial arithmetic, no arctan needed (F73)
re2(x, y) = x^2 - y^2
im2(x, y) = 2 x y
re4(x, y) = re2(x, y)^2 - im2(x, y)^2
im4(x, y) = 2 re2(x, y) im2(x, y)
re8(x, y) = re4(x, y)^2 - im4(x, y)^2
im8(x, y) = 2 re4(x, y) im4(x, y)
env(x, y) = 0.001 exp(-(x^2 + y^2) / 4)
su(x, y) = env(x, y) (re8(x, y) - 2.3^7 x)
sv(x, y) = env(x, y) (im8(x, y) - 2.3^7 y)

bec via lbfgs >> lbfgs >> lbfgs disc u: cheb(34, 34), v: cheb(34, 34) quad 50
  start u: su, v: sv

-- the picture: the condensate density, vortex cores and all
picture[i: 0..120, j: 0..120] = u(xi, yj)^2 + v(xi, yj)^2
  where xi = -6 + 12 i / 120, yj = -6 + 12 j / 120
```

</details>

### [codec](files/codec/README.md)

*default chose `elbo` as a heatmap* — [the pictures](files/codec/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin elbo: objective 621.721 via adam(0.002, 12000), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 20 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/codec/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/codec/codec.png" width="440" alt="codec, drawn by its sel example"></a> | <a href="files/codec/README.md"><img src="files/codec/view-0.png" width="440" alt="codec, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
elbo
:data e1=elbo.enc0.W1
:data e2=elbo.enc0.b1
:data e3=elbo.enc0.W2
:data e4=elbo.enc0.b2
:data d1=elbo.dec0.V1
:data d2=elbo.dec0.c1
:data d3=elbo.dec0.V2
:data d4=elbo.dec0.c2
cd(x) = (e3 tanh(e1 x + e2) + e4)[0..K-1]
rb(x) = d3 tanh(d1 cd(x) + d2) + d4
pt[a: 0..17, b: 0..15] = X[2 * a * 31 + 2 * b]
rp[a: 0..17, b: 0..15] = rb(pt[a, b])
was[i: 0..575, j: 0..511] = pt[floor(i / 32), floor(j / 32), mod(i, 32) * 32 + mod(j, 32)]
now[i: 0..575, j: 0..511] = rp[floor(i / 32), floor(j / 32), mod(i, 32) * 32 + mod(j, 32)]
:panel the image, each patch less its mean ; ; ; bare
:add image was ; origin=upper, cmap=gray, range=-0.4..0.4
:panel rebuilt from 16 numbers a patch ; ; ; bare
:add image now ; origin=upper, cmap=gray, range=-0.4..0.4
:figure
```

</details>

```math
\min_{\theta,\phi}\ \mathbb E_{x,\,\varepsilon}\Big[\tfrac{1}{2\sigma^2}\big\|g_\theta(z)-x\big\|^2+\sum_i\mathrm{KL}\big(\mathcal N(\mu_i,\sigma_i)\,\big\|\,\mathcal N(0,1)\big)\Big],\qquad z=\mu_\phi(x)+\sigma_\phi(x)\,\varepsilon
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use codec
-- A tiny image codec: a VAE trained on the 32x32 patches of one image, so
-- the whole model is part of the compressed file, tuned to that image.
--
-- The ELBO is four lines. Each training row pairs a centred patch x with a
-- fixed noise vector e (the sample-average approximation the runtime uses
-- everywhere), so the reparameterised z = mu + sd * e is deterministic and
-- any solver applies; KL(N, N) is the closed form.
--
-- Data: patches X [R, D] (mean removed), noise Ns [R, K], observation
-- variance s2 (the rate-distortion knob: recon error is weighed 1/(2 s2)
-- against the KL).

-- math: \min_{\theta,\phi}\ \mathbb E_{x,\,\varepsilon}\Big[\tfrac{1}{2\sigma^2}\big\|g_\theta(z)-x\big\|^2+\sum_i\mathrm{KL}\big(\mathcal N(\mu_i,\sigma_i)\,\big\|\,\mathcal N(0,1)\big)\Big],\qquad z=\mu_\phi(x)+\sigma_\phi(x)\,\varepsilon

X : [R, D]
Ns : [R, K]
Dtr = data(X, Ns)

enc(d, h, k2) ? W1[h, d], b1[h], W2[k2, h], b2[k2] = \x. W2 tanh(W1 x + b1) + b2
dec(k, h, d) ? V1[h, k], c1[h], V2[d, h], c2[d] = \z. V2 tanh(V1 z + c1) + c2
f = enc(D, Hh, 2 K)
g = dec(K, Hh, D)

elbo = @ E[(x, e) ~ Dtr] (sum((g(z) - x)^2) / (2 s2)
                          + +[i: 0..K-1] KL(N(mu[i], sd[i]), N(0, 1)))
  where u = f(x)
        mu = u[0..K-1]
        sd = exp(u[K..2 K - 1] / 2)
        z = mu + sd * e
elbo via adam(0.002, 12000) batch 128 measure 512 warmup 200
```

</details>

### [transformer](files/transformer/README.md)

*default chose `fit` as a heatmap* — [the pictures](files/transformer/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin fit: objective 0.44787 via adam(0.01, 500), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 11 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/transformer/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/transformer/transformer.png" width="440" alt="transformer, drawn by its sel example"></a> | <a href="files/transformer/README.md"><img src="files/transformer/view-0.png" width="440" alt="transformer, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
fit
:data tE=fit.embed0.Em
:data tP=fit.posenc0.P
:data tQ=fit.attn0.Wq
:data tK=fit.attn0.Wk
hot[j: 0..L-1, c: 0..L-1] = select(j = c, 1.0, 0.0)
at(x)[i: 0..L-1] = E[j ~ %[j; sqrt(8)] (M[i, j] - (tQ (tE[x[i]] + tP[i])) . (tK (tE[x[j]] + tP[j])))] hot[j]
att = E[(x, y) ~ Dte] at(x)
:panel where attention looks, mean over the held-out windows ; attended position j ; query position i ; equal
:add image att ; origin=upper, cmap=viridis, bar
:figure
```

</details>

```math
\min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- A small causal transformer language model.
--
-- The corpus (make_data.py) is an order-2 Markov chain over "abcd": the next
-- character is decided (90%) by the character TWO positions back. One token
-- of context is then worthless -- the best any bigram model can do is ln 4 --
-- so the held-out loss is a proof about the architecture: beating the bigram
-- optimum means attention reaches back, and NOT beating the order-2 oracle
-- means the causal mask leaks nothing, because the targets sit inside the
-- input window.
--
-- The causal mask needs no special feature. A soft selection weights outcome
-- j by exp(-score/t), so adding 1e9 to every future position's score removes
-- it exactly.

-- math: \min_{\Theta}\ \mathbb{E}_{(x,y)\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(\mathrm{model}_\Theta(x),\,y\big)

C   = text("markov2.txt")
V   = vocab(C)
L   = 12
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos = linspace(0, L - 1, L)
M[i, j] = 1e9 ((pos[j] - pos[i]) > 0)     -- the causal mask

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P

attn(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where y[i] = xs[i] + E[j ~ %[j; sqrt(dk)] (M[i, j] - (Wq xs[i]) . (Wk xs[j]))] (Wv xs[j])

ffn(dm, dh) ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)

out(dm, v) ? Wo[v, dm] = map(\x. Wo norm(x))

net = embed(V, 16) >> posenc(L, 16) >> attn(16, 8) >> ffn(16, 32) >> out(16, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 500) batch 32

loss = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
```

</details>

### [router](files/router/README.md)

*solved `fit`; the program's own `picture` definition drew it* — [the pictures](files/router/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin fit: objective 0.947191 via adam(0.01, 2000), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 15 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/router/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/router/router.png" width="440" alt="router, drawn by its sel example"></a> | <a href="files/router/README.md"><img src="files/router/view-0.png" width="440" alt="router, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
fit
:data tE=fit.embed0.Em
:data tP=fit.posenc0.P
:data rQ=fit.route0.Wqr
:data rK=fit.route0.Wkr
:data rT=fit.route0.log_tc
hot[b: 0..5, c: 0..5] = select(b = c, 1.0, 0.0)
xr(x, i) = rms(tE[x[i]] + tP[i])
bk(x, b) = rms((+[j: 0..L-1] in_b[b, j] xr(x, j)) / B)
rt(x)[i: 0..L-1] = E[b ~ %[b; sqrt(8) * exp(rT[0])] (Mc[i, b] - (rQ xr(x, i)) . (rK bk(x, b)))] hot[b]
send = E[(x, y) ~ Dte] rt(x)
sendT[b: 0..5, i: 0..L-1] = send[i, b]
:panel where the router sends each query, mean over the held-out windows ; query position i ; block b
:add image sendT ; cmap=viridis, bar, aspect=auto
:figure
```

</details>

```math
y_i = x_i + \mathrm{attn}_{j \in (i-W,\,i]}(x_i, x_j) + \sum_b \pi_b(i)\,\mathrm{attn}_{j \in \mathrm{block}\,b}(x_i, x_j),\qquad \pi(i)=\mathrm{softmax}_b\ q_r(x_i)\cdot k_r(\bar x_b)/\tau_c
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Attention that routes: a pooled block summary decides WHERE to look,
-- exact token attention does the reading.
--
-- The corpus (make_data.py) hides two lags: the next character is
-- (x[t-2] + x[t-10]) mod 4 with probability 0.9. Mod-4 addition makes
-- either lag alone worthless, so the held-out loss says which lags a
-- model retrieves. A fine window of 4 covers the t-2 lag; the t-10 lag
-- is out of reach unless the coarse machinery finds it.
--
-- Three one-layer models on the same trunk:
--   fit  (route): block summaries appear ONLY in routing scores; the
--                 values retrieved are raw token values inside the
--                 chosen block. Top-1 routing at inference reads
--                 W + K + B positions, not L.
--   fitp (pool):  the summary itself is retrieved (mean-pooled blocks,
--                 the bottleneck: averaging 4 tokens into one vector
--                 destroys the discrete value the mod-4 rule needs).
--   fitd (dense): full causal attention, the quadratic reference.

-- math: y_i = x_i + \mathrm{attn}_{j \in (i-W,\,i]}(x_i, x_j) + \sum_b \pi_b(i)\,\mathrm{attn}_{j \in \mathrm{block}\,b}(x_i, x_j),\qquad \pi(i)=\mathrm{softmax}_b\ q_r(x_i)\cdot k_r(\bar x_b)/\tau_c

C   = text("duallag.txt")
V   = vocab(C)
L   = 24
W   = 4.0
B   = 4.0
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos  = linspace(0, L - 1, L)
bend = linspace(B - 1, L - 1, 6)
bidx = linspace(0, 5, 6)

M[i, j]    = 1e9 ((pos[j] - pos[i]) > 0)                -- causal
Mf[i, j]   = 1e9 (((pos[j] - pos[i]) > 0) + ((pos[i] - pos[j]) >= W))
Mc[i, b]   = 1e9 ((bend[b] - pos[i]) >= 0)              -- whole blocks only
has_c[i]   = (pos[i] >= B)
in_b[b, j] = ((pos[j] >= (bidx[b] * B)) * (pos[j] < ((bidx[b] + 1) * B)))
Mw[b, j]   = 1e9 (1.0 - in_b[b, j])                     -- stay inside block b

rms(x) = x / sqrt(mean(x^2) + 1e-6)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P
ffn(dm, dh)  ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)
out(dm, v)   ? Wo[v, dm] = map(\x. Wo norm(x))

route(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm],
                Wqr[dk, dm], Wkr[dk, dm],
                log_tc[1] = \xs. y
  where xn[i] = rms(xs[i]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        xc[b] = (+[j] in_b[b, j] xn[j]) / B,
        qr[i] = Wqr xn[i],
        kr[b] = Wkr rms(xc[b]),
        tc = sqrt(dk) * exp(log_tc[0]),
        pick(i, b) = E[j ~ %[j; sqrt(dk)] ((M[i, j] + Mw[b, j]) - (qf[i] . kf[j]))] vf[j],
        yc[i] = has_c[i] * (E[b ~ %[b; tc] (Mc[i, b] - (qr[i] . kr[b]))] pick(i, b)),
        y[i] = xs[i] + yf[i] + yc[i]

pool(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm],
               Wqc[dk, dm], Wkc[dk, dm], Wvc[dm, dm],
               log_tc[1] = \xs. y
  where xn[i] = rms(xs[i]),
        xc[b] = (+[j] in_b[b, j] xn[j]) / B,
        xnc[b] = rms(xc[b]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        qc[i] = Wqc xn[i],
        kc[b] = Wkc xnc[b],
        vc[b] = Wvc xnc[b],
        tc = sqrt(dk) * exp(log_tc[0]),
        yc[i] = has_c[i] * (E[b ~ %[b; tc] (Mc[i, b] - (qc[i] . kc[b]))] vc[b]),
        y[i] = xs[i] + yf[i] + yc[i]

dense(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where y[i] = xs[i] + E[j ~ %[j; sqrt(dk)] (M[i, j] - (Wq xs[i]) . (Wk xs[j]))] (Wv xs[j])

net  = embed(V, 16) >> posenc(L, 16) >> route(16, 8) >> ffn(16, 32) >> out(16, V)
netp = embed(V, 16) >> posenc(L, 16) >> pool(16, 8)  >> ffn(16, 32) >> out(16, V)
netd = embed(V, 16) >> posenc(L, 16) >> dense(16, 8) >> ffn(16, 32) >> out(16, V)

fit  = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 2000) batch 32
fitp = @ E[(x, y) ~ Dtr] +[i] xent(netp(x)[i], y[i]) / L
fitp via adam(0.01, 2000) batch 32
fitd = @ E[(x, y) ~ Dtr] +[i] xent(netd(x)[i], y[i]) / L
fitd via adam(0.01, 2000) batch 32

loss  = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
lossp = E[(x, y) ~ Dte] +[i] xent(netp(x)[i], y[i]) / L
lossd = E[(x, y) ~ Dte] +[i] xent(netd(x)[i], y[i]) / L

-- the picture: held-out loss by position -- it steps DOWN where the
-- routed branch can first reach the t-10 lag
picture[i: 0..L-1] = E[(x, y) ~ Dte] xent(net(x)[i], y[i])
```

</details>

### [slowrl](files/slowrl/README.md)

*default chose `fit` as a heatmap* — [the pictures](files/slowrl/README.md) (default, 8 artifact renders, and the handcrafted figure)  
*argmin fit: objective 1.38671 via adam(0.01, 250), no convergence verdict (fixed budget)*

| sel, by hand | sellab, by default |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/slowrl/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/slowrl/slowrl.png" width="440" alt="slowrl, drawn by its sel example"></a> | <a href="files/slowrl/README.md"><img src="files/slowrl/default.png" width="440" alt="slowrl, drawn by sellab"></a> |

```math
\theta_{k+1}=\theta_k+\eta\,\frac1G\sum_{g,i}\min\big(\rho\,A_g,\ \mathrm{clip}(\rho,1\pm\epsilon)A_g\big)\nabla_\theta\log\pi_\theta(b_{g,i}\,|\,i),\qquad A_g=\frac{R_g-\bar R}{\mathrm{std}\,R},\quad R_g=-\mathrm{loss}(\text{predictor}\,|\,\text{routing}_g)
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use slowrl
-- The fast half of a two-timescale learner.
--
-- Routing is DATA here: PI[i, b] -- how much each query position reads
-- each block -- comes from outside the program, and no gradient ever
-- flows through it. adam trains everything else (embed, attention,
-- ffn, head) under whatever routing it is handed.
--
-- The slow half lives in run.py: every round it samples whole routing
-- tables from a policy, scores each one by THIS model's own held-out
-- prediction loss (no labels, no critic, no external reward), and
-- moves the policy by the group-relative clipped surrogate (GRPO).
--
-- math: \theta_{k+1}=\theta_k+\eta\,\frac1G\sum_{g,i}\min\big(\rho\,A_g,\ \mathrm{clip}(\rho,1\pm\epsilon)A_g\big)\nabla_\theta\log\pi_\theta(b_{g,i}\,|\,i),\qquad A_g=\frac{R_g-\bar R}{\mathrm{std}\,R},\quad R_g=-\mathrm{loss}(\text{predictor}\,|\,\text{routing}_g)

C   = text("duallag.txt")
V   = vocab(C)
L   = 24
W   = 4.0
B   = 4.0
D   = windows(C, L)
Dtr = train(D, 0.9)
Dte = test(D, 0.9)

pos  = linspace(0, L - 1, L)
bidx = linspace(0, 5, 6)

M[i, j]    = 1e9 ((pos[j] - pos[i]) > 0)                -- causal
Mf[i, j]   = 1e9 (((pos[j] - pos[i]) > 0) + ((pos[i] - pos[j]) >= W))
has_c[i]   = (pos[i] >= 2.0 * B)
in_b[b, j] = ((pos[j] >= (bidx[b] * B)) * (pos[j] < ((bidx[b] + 1) * B)))
Mw[b, j]   = 1e9 (1.0 - in_b[b, j])                     -- stay inside block b

rms(x) = x / sqrt(mean(x^2) + 1e-6)

embed(v, d)  ? Em[v, d] = \x. Em[x]
posenc(n, d) ? P[n, d]  = \xs. xs + P
ffn(dm, dh)  ? W1[dh, dm], b1[dh], W2[dm, dh], b2[dm] = map(\x. x + W2 relu(W1 x + b1) + b2)
out(dm, v)   ? Wo[v, dm] = map(\x. Wo norm(x))

mix(dm, dk) ? Wq[dk, dm], Wk[dk, dm], Wv[dm, dm] = \xs. y
  where xn[i] = rms(xs[i]),
        qf[i] = Wq xn[i],
        kf[j] = Wk xn[j],
        vf[j] = Wv xn[j],
        yf[i] = E[j ~ %[j; sqrt(dk)] (Mf[i, j] - (qf[i] . kf[j]))] vf[j],
        pick(i, b) = E[j ~ %[j; sqrt(dk)] ((M[i, j] + Mw[b, j]) - (qf[i] . kf[j]))] vf[j],
        yc[i] = has_c[i] * (+[b] PI[i, b] pick(i, b)),
        y[i] = xs[i] + yf[i] + yc[i]

net = embed(V, 16) >> posenc(L, 16) >> mix(16, 8) >> ffn(16, 32) >> out(16, V)

fit = @ E[(x, y) ~ Dtr] +[i] xent(net(x)[i], y[i]) / L
fit via adam(0.01, 250) batch 32

loss  = E[(x, y) ~ Dte] +[i] xent(net(x)[i], y[i]) / L
ploss = E[(x, y) ~ Dte] posxent
  where posxent[i] = xent(net(x)[i], y[i])
```

</details>

### [grpo](files/grpo/README.md)

*no selection to certify: the program's own `picture` definition, evaluated* — [the pictures](files/grpo/README.md) (default, and the handcrafted figure)  
*evaluated; a fixed-budget ladder gives no convergence verdict*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/grpo/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/grpo/grpo.png" width="440" alt="grpo, drawn by its sel example"></a> | <a href="files/grpo/README.md"><img src="files/grpo/view-0.png" width="440" alt="grpo, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel expected reward, from the exact score ; policy iteration k ; expected reward ; ylim=0..1
:add curve curve
:panel the final policy ; answer a ; prompt c
fin[c: 0..31, a: 0..15] = exp(logp(th[40], c, a))
:add image fin ; origin=upper, cmap=magma, aspect=auto, bar
:figure
```

</details>

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\Big[\tfrac1G\sum_g\min\big(\rho_gA_g,\ \mathrm{clip}(\rho_g,1 \pm \epsilon)\,A_g\big)\Big]-\beta\,\mathrm{KL}\big(\pi_W\|\pi_{W_0}\big),\quad\rho_g=\tfrac{\pi_W(s_g|c)}{\pi_{\theta_{k-1}}(s_g|c)},\ A_g=\tfrac{R_g-\bar R}{\mathrm{std}(R)}
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use grpo
-- GRPO on a sparse-reward contextual bandit: each prompt c has one correct answer.
-- r[c, a] is 1 for the correct answer and 0 otherwise.

-- math: \theta_k=\arg\max_{W}\ \mathbb E_c\Big[\tfrac1G\sum_g\min\big(\rho_gA_g,\ \mathrm{clip}(\rho_g,1 \pm \epsilon)\,A_g\big)\Big]-\beta\,\mathrm{KL}\big(\pi_W\|\pi_{W_0}\big),\quad\rho_g=\tfrac{\pi_W(s_g|c)}{\pi_{\theta_{k-1}}(s_g|c)},\ A_g=\tfrac{R_g-\bar R}{\mathrm{std}(R)}

pi(W, c)      = %[a] -W[c, a]                       -- the policy: a softmax over answers
logp(W, c, a) = log pi(W, c) a

-- the clipped surrogate for one group of G answers to prompt c, sampled from the old policy Wo
surrogate(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = r[c, s[g]]
        A[g]   = (R[g] - mean(R)) / (std(R) + 1e-6)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

kl(W, c)  = E[a ~ pi(W, c)] (logp(W, c, a) - logp(W0, c, a))

-- the GRPO iteration: each policy maximises the surrogate built from the previous one
prompts   = data(cs)
th[k]     = @+[W: [C, K]] E[c ~ prompts] surrogate(W, th[k-1], c) - b kl(W, c)
th[0]     = W0
th via adam(0.05, 4) iterations 40

-- how well each iterate does: expected reward over prompts, computed exactly
score(W)  = E[c ~ prompts] E[a ~ pi(W, c)] r[c, a]
curve[k]  = score(th[k])

-- the picture: expected reward along the ladder (0..iterations)
picture[k: 0..40] = curve[k]
```

</details>

### [zoo](files/zoo/README.md)

*default chose `oracle` as a heatmap* — [the pictures](files/zoo/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmax oracle: objective 0.947638 via adam(0.1, 120), no convergence verdict (fixed budget)*

| sel, by hand | sellab, by default |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/zoo/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/zoo/zoo.png" width="440" alt="zoo, drawn by its sel example"></a> | <a href="files/zoo/README.md"><img src="files/zoo/default.png" width="440" alt="zoo, drawn by sellab"></a> |

```math
\theta_k=\arg\max_{W}\ \mathbb E_c\,\mathrm{sur}(W,\theta_{k-1},c)-\beta\,\mathrm{KL}\big(\pi_W\,\|\,\pi_{W_0}\big),\qquad\mathrm{sur}\in\{\text{REINFORCE},\ \text{PPO-clip},\ \text{GRPO},\ \dots\}
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use zoo
-- The policy-gradient family on the same testbed. Each method is an
-- iterated selection: step k maximises a surrogate built from G answers
-- sampled from the previous iterate, minus a KL penalty to the reference --
-- and the methods differ ONLY in the advantage line. `oracle` maximises
-- the exact expected reward (no sampling): the ceiling.

-- math: \theta_k=\arg\max_{W}\ \mathbb E_c\,\mathrm{sur}(W,\theta_{k-1},c)-\beta\,\mathrm{KL}\big(\pi_W\,\|\,\pi_{W_0}\big),\qquad\mathrm{sur}\in\{\text{REINFORCE},\ \text{PPO-clip},\ \text{GRPO},\ \dots\}

pi(W, c)      = %[a] -W[c, a]
logp(W, c, a) = log pi(W, c) a

prompts = data(zoo_cs)
score(W) = E[c ~ prompts] E[a ~ pi(W, c)] zoo_r[c, a]
kl(W, c) = E[a ~ pi(W, c)] (logp(W, c, a) - logp(zoo_W0, c, a))

G   = 16
e   = 0.2
bkl = 0.03

-- REINFORCE: raw score-function surrogate, no baseline
surRF(W, Wo, c) = +[g] logp(W, c, s[g]) R[g] / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]

thRF[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surRF(W, thRF[k-1], c) - bkl kl(W, c)
thRF[0] = zoo_W0
thRF via adam(0.1, 4) iterations 15
curveRF[k] = score(thRF[k])

-- RLOO: leave-one-out baseline
surLO(W, Wo, c) = +[g] logp(W, c, s[g]) (R[g] - (tot - R[g]) / (G - 1)) / G
  where s    = draw(pi(Wo, c), G)
        R[g] = zoo_r[c, s[g]]
        tot  = +[h] R[h]

thLO[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surLO(W, thLO[k-1], c) - bkl kl(W, c)
thLO[0] = zoo_W0
thLO via adam(0.1, 4) iterations 15
curveLO[k] = score(thLO[k])

-- GRPO: clipped ratio, group-normalised advantage
surGR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = (R[g] - mean(R)) / (std(R) + 1e-6)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thGR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surGR(W, thGR[k-1], c) - bkl kl(W, c)
thGR[0] = zoo_W0
thGR via adam(0.1, 4) iterations 15
curveGR[k] = score(thGR[k])

-- Dr. GRPO: mean-centred advantage, no std division (the one-line edit)
surDR(W, Wo, c) = +[g] min(rho[g] A[g], clip(rho[g], 1 - e, 1 + e) A[g]) / G
  where s      = draw(pi(Wo, c), G)
        R[g]   = zoo_r[c, s[g]]
        A[g]   = R[g] - mean(R)
        rho[g] = exp(logp(W, c, s[g]) - logp(Wo, c, s[g]))

thDR[k] = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] surDR(W, thDR[k-1], c) - bkl kl(W, c)
thDR[0] = zoo_W0
thDR via adam(0.1, 4) iterations 15
curveDR[k] = score(thDR[k])

-- the exact-expectation ceiling: no sampling at all
oracle = @+[W: [zoo_C, zoo_K]] E[c ~ prompts] (E[a ~ pi(W, c)] zoo_r[c, a]) - bkl kl(W, c)
oracle via adam(0.1, 120)
```

</details>

### [hello](files/hello/README.md)

*default chose `fit` as a heatmap* — [the pictures](files/hello/README.md) (default, 2 artifact renders, and the handcrafted figure)  
*argmin fit: objective 2.46133 via adam(0.05, 3000), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 6 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/hello/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/hello/hello.png" width="440" alt="hello, drawn by its sel example"></a> | <a href="files/hello/README.md"><img src="files/hello/view-0.png" width="440" alt="hello, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
fit
:data tW=fit.bigram0.Wt
lp[a: 0..64, b: 0..64] = (tW[a, b] - log(+[c: 0..64] exp(tW[a, c]))) / log(10)
:panel what the bigram learned: log10 of P(next | this) ; next character ; this character ; equal
:add image lp ; origin=upper, cmap=magma, range=-4..0, bar
:figure
```

</details>

```math
\min_{W}\ \mathbb{E}_{(c,\,c')\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(W_{c},\,c'\big)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Hello, world: a next-character model of Shakespeare.
-- The corpus downloads once (to ~/.cache/sel) and is cached.

-- math: \min_{W}\ \mathbb{E}_{(c,\,c')\sim D_{\mathrm{tr}}}\ \mathrm{xent}\big(W_{c},\,c'\big)

C     = corpus("tinyshakespeare")         -- 1.1M characters, 65 distinct
V     = vocab(C)
D     = windows(C, 1)                      -- (x, y): each character and the one after it
Dtr   = train(D, 0.9)
Dte   = test(D, 0.9)

bigram(v) ? Wt[v, v] = \c. Wt[c]          -- logits for the next character, given this one
model = bigram(V)

fit   = @ E[(x, y) ~ Dtr] xent(model x, y)
fit   via adam(0.05, 3000) batch 1024

loss  = E[(x, y) ~ Dte] xent(model x, y)  -- held-out cross-entropy, nats per character
```

</details>

## Solvers and machinery

### [wells](files/wells/README.md)

*default chose `well` as a text* — [the pictures](files/wells/README.md) (default, and the handcrafted figure)  
*argmin well: objective -2.06734 via lbfgs >> newton, converged*

| sel, by hand | sellab, 8 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/wells/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/wells/wells.png" width="440" alt="wells, drawn by its sel example"></a> | <a href="files/wells/README.md"><img src="files/wells/view-0.png" width="440" alt="wells, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
:panel the deepest of three valleys ; x ; y
:add image V(x, y) ; x=-3..3, y=-3..3 ; cmap=magma, bar
:add lines V(x, y) ; x=-3..3, y=-3..3 ; levels=18
:add points [[1.0, 0.8]] ; size=40, color=#8fd3ff, as start
well
:add points [[x, y]] ; size=110, color=white, as the answer
:figure
```

</details>

<details><summary>the program (paste it into sellab)</summary>

```sel
-- wells: three valleys and a ripple. A local solver answers with the valley
-- it starts in, so "converged" alone does not say which one that is.

V(x, y) = 0.08 * (x^2 + y^2)
        + 0.45 * sin(2.1 * x) * cos(2.1 * y)
        - 1.6 * exp(-((x - 1.2)^2 + (y - 0.9)^2))
        - 1.4 * exp(-((x + 1.3)^2 + (y - 1.0)^2))
        - 1.3 * exp(-((x - 0.2)^2 + (y + 1.4)^2))
        + 0.55 * cos(1.7 * sqrt(x^2 + y^2 + 0.2))

well = @[x: R, y: R] V(x, y)
well via lbfgs >> newton start x: 1.0, y: 0.8
```

</details>

### [chirp](files/chirp/README.md)

*default chose `one` as a text* — [the pictures](files/chirp/README.md) (default, and the handcrafted figure)  
*argmin one: objective 4.46772 via lbfgs >> newton, converged*

| sel, by hand | sellab, 14 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/chirp/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/chirp/chirp.png" width="440" alt="chirp, drawn by its sel example"></a> | <a href="files/chirp/README.md"><img src="files/chirp/view-0.png" width="440" alt="chirp, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:dark
one
:panel one mode: the fit ; t ; y
:add curve y vs t ; color=gray, as signal
:add curve mode(a, b, d, w) vs t ; color=#ff8a5c, as fit
:panel what it leaves over ; t ; y - fit ; ylim=-0.45..0.45
:add curve y - mode(a, b, d, w) vs t ; color=#ff8a5c
two
:panel two modes: the fit ; t ; y
:add curve y vs t ; color=gray, as signal
:add curve mode(a, b, d, w) + mode(p, q, e, z) vs t ; color=#4fb3f0, as fit
:panel what they leave over ; t ; y - fit ; ylim=-0.45..0.45
:add curve y - mode(a, b, d, w) - mode(p, q, e, z) vs t ; color=#4fb3f0
:figure
```

</details>

<details><summary>the program (paste it into sellab)</summary>

```sel
-- chirp: a dying oscillation, fitted with one mode and then with two. The
-- signal has a second, faster mode and a small ripple neither model knows of.

t = linspace(0.0, 12.0, 160)
y[i] = exp(-0.18 * t[i]) * cos(2.6 * t[i])
     + 0.42 * exp(-0.12 * t[i]) * sin(5.1 * t[i])
     + 0.04 * sin(17.0 * t[i])

mode(a, b, d, w)[i] = exp(-d * t[i]) * (a * cos(w * t[i]) + b * sin(w * t[i]))

one = @[a: R, b: R, d: R, w: R] +[i] (y[i] - mode(a, b, d, w)[i])^2
one via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5

two = @[a: R, b: R, d: R, w: R, p: R, q: R, e: R, z: R]
        +[i] (y[i] - mode(a, b, d, w)[i] - mode(p, q, e, z)[i])^2
two via lbfgs >> newton start a: 1.0, b: 0.0, d: 0.15, w: 2.5, p: 0.0, q: 0.3, e: 0.15, z: 5.0
```

</details>

### [optimizers](files/optimizers/README.md)

*default chose `fit` as a line* — [the pictures](files/optimizers/README.md) (default, 1 artifact renders, and the handcrafted figure)  
*argmin fit: objective 7.44071e-10 via rule(mom), no convergence verdict (fixed budget)*

| sel, by hand | sellab, 7 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/optimizers/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/optimizers/optimizers.png" width="440" alt="optimizers, drawn by its sel example"></a> | <a href="files/optimizers/README.md"><img src="files/optimizers/view-0.png" width="440" alt="optimizers, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
:panel three rules on one valley ; p0 ; p1 ; xlim=-2..2, ylim=-1..3
:add image log(1 + lo([a, b])) ; a=-2..2, b=-1..3 ; cmap=gray
:add path xg ; color=#4fb3f0, as gradient descent
:add path xm ; color=#e63946, as momentum
:add path xs ; color=#ffb03b, as sign-momentum
:add points [[1.0, 1.0]] ; size=120, color=white
:figure
```

</details>

```math
\min_{p}\ (1-p_1)^2+100\,(p_2-p_1^2)^2,\qquad x_{k+1}=x_k-\eta\,(\beta\,m_k+\nabla f(x_k)),\ \ m_{k+1}=\beta\,m_k+\nabla f(x_k)
```

<details><summary>the program (paste it into sellab)</summary>

```sel
-- Three optimizers written in SEL, raced down the Rosenbrock valley.
--
-- A step rule is an ordinary function (x, g, state...) -> (x', state'...);
-- `via rule(mom) steps 500` hands it the optimizer's seat, and the runtime
-- keeps the gradient, the scan and the witness. The same updates written as
-- explicit-range recurrences give the full trajectories for the picture --
-- and a check: the rule machinery and the hand-written recurrence must land
-- on the same point exactly.

-- math: \min_{p}\ (1-p_1)^2+100\,(p_2-p_1^2)^2,\qquad x_{k+1}=x_k-\eta\,(\beta\,m_k+\nabla f(x_k)),\ \ m_{k+1}=\beta\,m_k+\nabla f(x_k)

p0 = [-1.5, 1.8]               -- the start, high on the valley wall

lo(p) = (1 - p[0])^2 + 100 (p[1] - p[0]^2)^2
g(p)  = '[p] lo(p)

gd(x, gr)     = x - 0.0015 gr
mom(x, gr, m) = (x - 0.0015 (0.95 m + gr), 0.95 m + gr)
sgn(x, gr, m) = (x - 0.01 sign(0.9 m + gr), 0.9 m + gr)

fit = @[p: [2]] lo(p)
fit via rule(mom) steps 500 start p: p0

-- the same updates as recurrences: the trajectories
xg[k: 0..500] = xg[k-1] - 0.0015 g(xg[k-1])
xg[0] = p0

xm[k: 0..500] = xm[k-1] - 0.0015 (0.95 mm[k-1] + g(xm[k-1]))
mm[k: 0..500] = 0.95 mm[k-1] + g(xm[k-1])
xm[0] = p0
mm[0] = [0.0, 0.0]

xs[k: 0..500] = xs[k-1] - 0.01 sign(0.9 ms[k-1] + g(xs[k-1]))
ms[k: 0..500] = 0.9 ms[k-1] + g(xs[k-1])
xs[0] = p0
ms[0] = [0.0, 0.0]
```

</details>

### [bilevel](files/bilevel/README.md)

*default chose `tune` as a landscape* — [the pictures](files/bilevel/README.md) (default, 6 artifact renders, and the handcrafted figure)  
*argmin tune: objective 149.748 via lbfgs, converged*

| sel, by hand | sellab, 5 more lines |
|---|---|
| <a href="https://github.com/tjamescouch/sel/blob/main/examples/files/bilevel/README.md"><img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bilevel/bilevel.png" width="440" alt="bilevel, drawn by its sel example"></a> | <a href="files/bilevel/README.md"><img src="files/bilevel/view-0.png" width="440" alt="bilevel, drawn by sellab"></a> |

<details><summary>the lines that drew sellab's picture (type them after the program)</summary>

```sel
tune
:panel the outer loss, through the inner solve ; ridge penalty ; validation loss ; logx
:add curve ||yva - Xva R(q)||^2 ; q=0.001..3000, log, n=61
:add points [[l, ||yva - Xva R(l)||^2]] ; size=90, color=#c1121f, as found by gradient
:figure
```

</details>

```math
\min_{\lambda\ge 0}\ \big\|y_{\mathrm{va}}-X_{\mathrm{va}}\,w^*(\lambda)\big\|^2,\qquad w^*(\lambda)=\arg\min_{w}\ \|y_{\mathrm{tr}}-X_{\mathrm{tr}}\,w\|^2+\lambda\|w\|^2
```

<details><summary>the program (paste it into sellab -- the :use line fetches its data)</summary>

```sel
:use bilevel
-- A hyperparameter tuned through an inner solve.
--
-- The inner selection is ridge regression at penalty l; the outer selection
-- picks l to minimise validation error, differentiating through the inner
-- solution. The inner problem has a closed form,
--
--     w*(l) = (Xtr' Xtr + l I)^-1 Xtr' ytr,
--
-- so the whole pipeline can be cross-checked against plain linear algebra.

-- math: \min_{\lambda\ge 0}\ \big\|y_{\mathrm{va}}-X_{\mathrm{va}}\,w^*(\lambda)\big\|^2,\qquad w^*(\lambda)=\arg\min_{w}\ \|y_{\mathrm{tr}}-X_{\mathrm{tr}}\,w\|^2+\lambda\|w\|^2

R(l) = @[w: [d]] ||ytr - Xtr w||^2 + l ||w||^2
R via newton

tune = @[l >= 0] ||yva - Xva R(l)||^2
tune via lbfgs
```

</details>

