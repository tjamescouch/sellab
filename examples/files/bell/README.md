# bell

[&larr; the gallery](../../README.md) &middot; [the sel example](https://github.com/tjamescouch/sel/blob/main/examples/files/bell/README.md)

| sellab default | handcrafted |
|---|---|
| <img src="default.png" width="440"> | <img src="https://raw.githubusercontent.com/tjamescouch/sel/main/examples/files/bell/bell.png" width="440"> |

*solved `m1`; the program's own `picture` definition drew it*  
*argmin m1: objective 3.55726 via newton, converged, violation 8.7e-11*

## a closer look

A few more lines each, typed into the same session. The text is what sellab answered.

The picture on the gallery page; its lines end the code below.

argmin m3: objective 45.6371 via newton, converged, violation 2.1e-10

<img src="view-0.png" width="640">

```math
\min_{v_k}\ \int_0^1\tfrac12\,u_k'(x)^2\,dx\quad\text{s.t.}\quad\int_0^1\rho\,u_k^2=1,\ \ \int_0^1\rho\,u_k u_j=0\ (j\lt k),\qquad\rho(x)=1-\beta\cos 2\pi x,\ \ u_k(x)=x(1-x)\,v_k(x),\qquad k=1,2,3
```

<details><summary>the code for sellab's picture (paste all of it into sellab)</summary>

```sel
bead = 0.75

rho(x) = 1.0 - bead * cos(2.0 * pi * x)
bubble(v) = \x. x * (1.0 - x) * v(x)
du(f) = \x. '[x] f(x)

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

-- xaxis: position along the string
picture[i: 0..240] = bubble(v1)(i / 240)
picture_x[i: 0..240] = i / 240

-- plotting code follows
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

**[Open it in the browser](https://tjamescouch.github.io/sellab/examples/viewer/?ex=bell)** -- solved in the tab where the browser build can, otherwise its exported tensors: re-window, re-slice and scrub them.

## the artifact walk

Every tensor this session produced, rendered the way `:step` shows it (`:artifacts` lists them; `:rotate` re-slices, `:slice` scrolls a volume, `:wl`/`:cmap` restyle).

**`m1.v1`** -- m1.v1  [solve m1]: 601 points

<img src="artifact-0-m1.v1.png" width="560">

**`m2.v2`** -- m2.v2  [solve m2]: 601 points

<img src="artifact-1-m2.v2.png" width="560">

**`m3.v3`** -- m3.v3  [solve m3]: 601 points

<img src="artifact-2-m3.v3.png" width="560">

