# qbounce

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/qbounce/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/qbounce/qbounce.png" width="440"> |

*solved `n1`; the program's own `picture` definition drew it*  
*argmin n1: objective 1.85576 via newton, converged, violation 1.3e-11*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin n3: objective 4.38167 via newton, converged, violation 9.3e-12

<img src="view-0.png" width="640">

```math
\min_{a_n} \int_0^{Z_m}\Big(\tfrac12u_n'(z)^2+z\,u_n(z)^2\Big)dz\quad\text{s.t.}\quad\int_0^{Z_m} u_n^2=1,\ \int_0^{Z_m}u_n\,u_j=0\ (j\lt n),\qquad u_n(z)=\frac{z\,(Z_m-z)\,a_n(z)}{49},\quad n=1,2,3
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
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

-- xaxis: height z  (units of 7.39 um)
picture[i: 0..240] = bz(a1)(zi)^2
  where zi = Zm * i / 240
picture_x[i: 0..240] = Zm * i / 240

-- plotting code follows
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=qbounce)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`n1.a1`** -- n1.a1  [solve n1]: 601 points

<img src="artifact-0-n1.a1.png" width="560">

**`n2.a2`** -- n2.a2  [solve n2]: 601 points

<img src="artifact-1-n2.a2.png" width="560">

**`n3.a3`** -- n3.a3  [solve n3]: 601 points

<img src="artifact-2-n3.a3.png" width="560">

