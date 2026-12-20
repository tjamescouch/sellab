# dualcontour

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/dualcontour/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/dualcontour/dualcontour.png" width="440"> |

*default chose `surface` -- nothing drawable in the witness*  
*argmin surface: objective 14.0737 via lbfgs(300), converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin surface: objective 14.0737 via lbfgs(300), converged

<img src="view-0.png" width="640">

```math
\min_{v}\ \sum_{\text{cells}}\sum_{e\,\in\,\text{hit edges}}\big(\nabla f(p_e)\cdot(v_c - p_e)\big)^2 + 10^{-3}\lVert v\rVert^2
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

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

-- plotting code follows
surface
at[i: 0..n-1, j: 0..n-1, k: 0..n-1, d: 0..2] = select(d = 0, lo[i], select(d = 1, lo[j], lo[k])) + h (v[i,j,k,d] + 0.5)
used[i: 0..n-1, j: 0..n-1, k: 0..n-1] = +[e: 0..11] hit[i,j,k,e]
:panel cube minus ball: one solved vertex in each cell the surface crosses ; ; ; equal
:add points at where used ; size=7
:figure
```

</details>

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=dualcontour)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`surface.v`** -- surface.v  [solve surface]: MPR, 22x22x22x3

<img src="artifact-0-surface.v.png" width="560">

