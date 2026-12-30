# raytrace

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/raytrace/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/raytrace/raytrace.png" width="440"> |

*solved `fit`; the program's own `picture` definition drew it*  
*argmin fit: objective 7.07213e-18 via lbfgs, converged*

```math
\min_{c,\,r,\,a}\ \sum_{k\in\{\mathrm{red},\,\mathrm{green},\,\mathrm{blue}\}}\big\lVert k-\mathrm{shade}(c,\,r,\,a_k,\,\mathrm{sky}_k)\big\rVert^2\quad\text{s.t.}\quad0.15\le r\le1.5,\quad0\le a_k\le1
```

<details><summary>the program (paste it into sellab)</summary>

```sel
:use raytrace
eye = -3.0
sig(s) = 1.0 / (1.0 + exp(-s))
soft(a) = 0.5 * (a + sqrt(a^2 + 0.001))

hx = lx - dx
hy = ly - dy
hz = lz - dz
hn = sqrt(hx^2 + hy^2 + hz^2)

sky(low, rise) = low + rise * (0.5 + 0.5 * dy)

shade(cx, cy, cz, r, colour, behind) = hit * (colour * diff + spec) + (1.0 - hit) * behind
  where b     = -dx * cx - dy * cy + dz * (eye - cz)
        disc  = b^2 - (cx^2 + cy^2 + (eye - cz)^2 - r^2)
        hit   = sig(14.0 * disc)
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

side = sqrt(len(dx))
picture[i: 0..side-1, j: 0..side-1] = shade(cx, cy, cz, r, cr, sky(0.04, 0.05))[side * (side - 1 - i) + j]
```

</details>

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=raytrace)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`fit.cx`** -- fit.cx  [solve fit] = 0.3800000001

**`fit.cy`** -- fit.cy  [solve fit] = 0.22

**`fit.cz`** -- fit.cz  [solve fit] = 0.1500000007

**`fit.r`** -- fit.r  [solve fit] = 0.6800000002

**`fit.cr`** -- fit.cr  [solve fit] = 0.9500000001

**`fit.cg`** -- fit.cg  [solve fit] = 0.4199999996

**`fit.cb`** -- fit.cb  [solve fit] = 0.18

**`data.dx`** -- data.dx  [data]: 1024 points

<img src="artifact-7-data.dx.png" width="560">

**`... 8 more`** -- artifact walk truncated

