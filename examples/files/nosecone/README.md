# nosecone

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/nosecone/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nosecone/nosecone.png" width="440"> |

*default chose `cone`: y is the profile of the cone.*  
*argmin cone: objective 0.239558 via lbfgs(800) >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin cone: objective 0.239558 via lbfgs(800) >> newton, converged

<img src="view-0.png" width="640">

```math
\begin{aligned}
\min_{q,\,c}\ &r_0^2+\int_0^1\frac{2\,r(s)\,(1-r_0)}{1+\big(y'(s)/(1-r_0)\big)^2}\,ds,\qquad r(s)=r_0+(1-r_0)\,s\quad\text{(Newton's least-resistance nose)} \\
&r_0=\tfrac12(1+\tanh c),\qquad y(s)=H\,(1-s)+s\,(1-s)\,q(s),\quad\text{so}\quad y(0)=H,\ y(1)=0
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
H = 1.5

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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=nosecone)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`cone.q`** -- cone.q  [solve cone]: 601 points

<img src="artifact-0-cone.q.png" width="560">

**`cone.c`** -- cone.c  [solve cone] = -0.6815812163

