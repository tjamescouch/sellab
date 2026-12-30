# nls3d

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/nls3d/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/nls3d/nls3d.png" width="440"> |

*solved `nls3d`; the program's own `picture` definition drew it*  
*argmin nls3d: objective 4.69278e-06 via newton, converged, equation RMS 6.6e-04*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin nls3d: objective 4.69278e-06 via newton, converged, equation RMS 6.6e-04

<img src="view-0.png" width="640">

```math
\begin{aligned}
\min_{f,\,g,\,A,\,b}\ &\int_{0.05}^{L}y^2\,\Big|U''+\tfrac{2}{y}U'-U+|U|^2U+i\,b\,(U+y\,U')\Big|^2dy+10\,\Big[\big(L\,u'+u-\tfrac wb\big)^2+\big(L\,w'+w+\tfrac ub\big)^2\Big]_{y=L} \\
&U=u+iw,\qquad u=\frac{A}{1+y^2/4}+\frac{y^2}{L^2}f(y),\qquad w=\frac{y^2}{L^2}g(y)
\end{aligned}
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
L  = 10.0
A0 = 1.88
b0 = 0.92
d  = 1.0

obj(f, g, A, b) =
  (int[y: 0.05..L] (ru(y)^2 + rw(y)^2))
  + 10.0 * ((L * up(L) + u(L) - w(L) / b)^2 + (L * wp(L) + w(L) + u(L) / b)^2)
  where u(y)  = A / (1 + d * y^2 / 4) + (y / L)^2 * f(y)
        w(y)  = (y / L)^2 * g(y)
        up(y) = '[y] u(y)
        wp(y) = '[y] w(y)
        upp(y)= '[y] up(y)
        wpp(y)= '[y] wp(y)
        r2(y) = u(y)^2 + w(y)^2
        ru(y) = y * upp(y) + 2.0 * up(y) - y * (u(y) + b * (w(y) + y * wp(y)) - r2(y) * u(y))
        rw(y) = y * wpp(y) + 2.0 * wp(y) - y * (w(y) - b * (u(y) + y * up(y)) - r2(y) * w(y))

nls3d = @[f: R -> R, g: R -> R, A: R, b: R] obj(f, g, A, b)
nls3d via newton disc f: cheb(22) disc g: cheb(22) quad 48 start A: A0 start b: b0

nls3d_far = @[f: R -> R, g: R -> R, A: R, b: R] obj(f, g, A, b)
nls3d_far via lbfgs >> newton disc f: cheb(22) disc g: cheb(22) quad 48 start A: A0 start b: b0

-- xaxis: y  (similarity variable)
picture[i: 0..240] = sqrt((A / (1 + d * yi^2 / 4) + (yi / L)^2 * f(yi))^2 + ((yi / L)^2 * g(yi))^2)
  where yi = L * i / 240
picture_x[i: 0..240] = L * i / 240

-- plotting code follows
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=nls3d)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`nls3d.f`** -- nls3d.f  [solve nls3d]: 601 points

<img src="artifact-0-nls3d.f.png" width="560">

**`nls3d.g`** -- nls3d.g  [solve nls3d]: 601 points

<img src="artifact-1-nls3d.g.png" width="560">

**`nls3d.A`** -- nls3d.A  [solve nls3d] = 1.885931693

**`nls3d.b`** -- nls3d.b  [solve nls3d] = 0.91775806

