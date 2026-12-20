# schwarz

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/schwarz/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/schwarz/schwarz.png" width="440"> |

*default chose `schwarz` -- 'a' is the only drawable value in the witness*  
*argmin schwarz: objective 3.5216 via lbfgs(200), converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin schwarz: objective 3.5216 via lbfgs(200), converged

<img src="view-0.png" width="640">

```math
\min_{a\in\mathbb{R}^5}\ \mathrm{area}\{\,F_P(a) = 0\,\}\qquad\text{(marching-tetrahedra area of the level set)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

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

-- plotting code follows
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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=schwarz)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`schwarz.a`** -- schwarz.a  [solve schwarz]: 5 points

<img src="artifact-0-schwarz.a.png" width="560">

