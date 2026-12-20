# nosecone

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/nosecone/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nosecone/nosecone.png" width="440"> |

*default chose `cone` -- 'y' is a where-helper built on the unknown without derivatives -- the quantity the program names*  
*argmin cone: objective 0.239558 via lbfgs(800) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin cone: objective 0.239558 via lbfgs(800) >> newton, converged

<img src="view-0.png" width="640">

```math
\min_{y,\,r_0}\ r_0^2+\int_0^1\frac{2\,r(s)\,(1-r_0)}{1+\big(y'(s)/(1-r_0)\big)^2}\,ds,\qquad r(s)=r_0+(1-r_0)\,s\quad\text{(Newton's least-resistance nose)}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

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

-- plotting code follows
:dark
cone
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

**[Open these tensors interactively](https://tjamescouch.github.io/sellab/examples/viewer/?ex=nosecone)** -- exported as data, not pixels: re-window, re-slice and scrub them in the browser.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`cone.q`** -- cone.q  [solve cone]: 601 points

<img src="artifact-0-cone.q.png" width="560">

**`cone.c`** -- cone.c  [solve cone] = -0.6815812163

