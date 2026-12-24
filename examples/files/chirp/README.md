# chirp

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/chirp/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/chirp/chirp.png" width="440"> |

*solved `one`; the program's own `picture` definition drew it*  
*argmin one: objective 4.46772 via lbfgs >> newton, converged*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin two: objective 0.127132 via lbfgs >> newton, converged

<img src="view-0.png" width="640">

```sel
:resid one
```

y[i] - mode(a, b, d, w)[i]: 160 values, median 0.00794, middle half -0.121 to 0.136, RMS 0.167, 0 outliers

<img src="view-1.png" width="640">

```sel
:resid two
```

y[i] - mode(a, b, d, w)[i] - mode(p, q, e, z)[i]: 160 values, median 0.00229, middle half -0.0281 to 0.0268, RMS 0.0282, 0 outliers

<img src="view-2.png" width="640">

```math
\min_{a,b,d,\omega}\ \sum_i \Big(y_i - e^{-d\,t_i}\big(a\cos\omega t_i + b\sin\omega t_i\big)\Big)^2
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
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

-- xaxis: t
picture[i: 0..159] = mode(a, b, d, w)[i]
picture_x[i: 0..159] = t[i]

-- plotting code follows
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=chirp)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`one.a`** -- one.a  [solve one] = 1.176054153

**`one.b`** -- one.b  [solve one] = 0.003434955407

**`one.d`** -- one.d  [solve one] = 0.2160169677

**`one.w`** -- one.w  [solve one] = 2.603812572

**`two.a`** -- two.a  [solve two] = 1.002160954

**`two.b`** -- two.b  [solve two] = 0.000317485151

**`two.d`** -- two.d  [solve two] = 0.1802658356

**`two.w`** -- two.w  [solve two] = 2.60010215

**`... 4 more`** -- artifact walk truncated

