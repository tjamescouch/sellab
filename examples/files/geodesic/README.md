# geodesic

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/geodesic/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/geodesic/geodesic.png" width="440"> |

*default chose `geo` -- 'p' is the only drawable value in the witness*  
*argmin geo: objective 1.99998 via lbfgs, converged, violation 2.0e-09*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin geo: objective 1.99998 via lbfgs, converged, violation 2.0e-09

<img src="view-0.png" width="640">

```math
\min_{p}\ \sum_{k,t}v_{k,t}^{ \top}\,g(\bar p_{k,t})\,v_{k,t},\qquad v_{k,t}=p_{k,t+1}-p_{k,t},\quad g=I+\nabla h\,\nabla h^{ \top}\ \ \text{(the metric of the surface }z=h(x,y)\text{)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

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

-- plotting code follows
:dark
geo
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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=geodesic)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`geo.p`** -- geo.p  [solve geo]: MPR, 24x129x2

<img src="artifact-0-geo.p.png" width="560">

